"""JWT token validation and security utilities for Keycloak OIDC integration."""

import logging
import time
from typing import Optional
from urllib.parse import urljoin

import httpx
import jwt
from jwt import PyJWKClient, PyJWSError
from pydantic import BaseModel, Field

from app.core.config import settings

logger = logging.getLogger(__name__)


class KeycloakTokenPayload(BaseModel):
    """Parsed Keycloak JWT token payload."""
    sub: str = Field(..., description="Subject (user ID)")
    email: str = Field(..., description="User email")
    email_verified: bool = Field(default=False, description="Email verification status")
    name: Optional[str] = Field(default=None, description="Full name")
    given_name: Optional[str] = Field(default=None, description="Given name")
    family_name: Optional[str] = Field(default=None, description="Family name")
    preferred_username: Optional[str] = Field(default=None, description="Username")
    realm_access: dict = Field(default_factory=dict, description="Realm roles")
    resource_access: dict = Field(default_factory=dict, description="Resource roles")
    roles: list[str] = Field(default_factory=list, description="Combined roles")
    exp: int = Field(..., description="Expiration time")
    iat: int = Field(..., description="Issued at time")
    auth_time: Optional[int] = Field(default=None, description="Authentication time")
    session_state: Optional[str] = Field(default=None, description="Session state")
    azp: Optional[str] = Field(default=None, description="Authorized party")
    sid: Optional[str] = Field(default=None, description="Session ID")


class KeycloakService:
    """Service for Keycloak OIDC integration."""
    
    def __init__(self):
        self.keycloak_url = settings.keycloak_url.rstrip("/")
        self.realm = settings.keycloak_realm
        self.client_id = settings.keycloak_client_id
        self.jwks_url = f"{self.keycloak_url}/realms/{self.realm}/protocol/openid-connect/certs"
        self.token_endpoint = f"{self.keycloak_url}/realms/{self.realm}/protocol/openid-connect/token"
        self.userinfo_endpoint = f"{self.keycloak_url}/realms/{self.realm}/protocol/openid-connect/userinfo"
        self.logout_endpoint = f"{self.keycloak_url}/realms/{self.realm}/protocol/openid-connect/logout"
        self.auth_endpoint = f"{self.keycloak_url}/realms/{self.realm}/protocol/openid-connect/auth"
        
        self._jwks_client: Optional[PyJWKClient] = None
    
    @property
    def jwks_client(self) -> PyJWKClient:
        """Lazy initialization of JWKS client."""
        if self._jwks_client is None:
            self._jwks_client = PyJWKClient(self.jwks_url)
        return self._jwks_client
    
    def get_login_url(
        self,
        redirect_uri: str,
        state: str,
        code_challenge: Optional[str] = None,
        code_challenge_method: Optional[str] = None,
    ) -> str:
        """Generate Keycloak login URL with PKCE support."""
        params = {
            "client_id": self.client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
        }
        
        if code_challenge:
            params["code_challenge"] = code_challenge
            params["code_challenge_method"] = code_challenge_method or "S256"
        
        query = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.auth_endpoint}?{query}"
    
    async def exchange_code_for_tokens(
        self,
        code: str,
        redirect_uri: str,
        code_verifier: Optional[str] = None,
    ) -> dict:
        """Exchange authorization code for tokens."""
        data = {
            "client_id": self.client_id,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "code": code,
        }
        
        if code_verifier:
            data["code_verifier"] = code_verifier
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.token_endpoint, data=data)
            
            if response.status_code != 200:
                logger.error(f"Token exchange failed: {response.status_code} - {response.text}")
                raise ValueError(f"Token exchange failed: {response.status_code}")
            
            return response.json()
    
    async def refresh_token(self, refresh_token: str) -> dict:
        """Refresh access token using refresh token."""
        data = {
            "client_id": self.client_id,
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.token_endpoint, data=data)
            
            if response.status_code != 200:
                logger.error(f"Token refresh failed: {response.status_code} - {response.text}")
                raise ValueError(f"Token refresh failed: {response.status_code}")
            
            return response.json()
    
    async def logout_user(
        self,
        access_token: str,
        refresh_token: Optional[str] = None,
    ) -> bool:
        """Logout user from Keycloak."""
        data = {
            "client_id": self.client_id,
            "token": access_token,
        }
        
        if refresh_token:
            data["refresh_token"] = refresh_token
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(self.logout_endpoint, data=data)
            return response.status_code == 204 or response.status_code == 200
    
    async def get_userinfo(self, access_token: str) -> dict:
        """Get user info from Keycloak."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                self.userinfo_endpoint,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            
            if response.status_code != 200:
                raise ValueError(f"Userinfo fetch failed: {response.status_code}")
            
            return response.json()
    
    def verify_token(self, token: str) -> KeycloakTokenPayload:
        """Verify JWT token and extract payload."""
        try:
            # Get signing key from JWKS
            signing_key = self.jwks_client.get_signing_key_from_jwt(token)
            
            # Decode and verify token
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=self.client_id,
                issuer=f"{self.keycloak_url}/realms/{self.realm}",
            )
            
            # Extract roles from token
            roles = []
            if "realm_access" in payload:
                roles.extend(payload["realm_access"].get("roles", []))
            if "resource_access" in payload:
                for resource in payload["resource_access"].values():
                    roles.extend(resource.get("roles", []))
            
            payload["roles"] = roles
            
            return KeycloakTokenPayload(**payload)
            
        except PyJWSError as e:
            logger.error(f"Token verification failed: {e}")
            raise ValueError(f"Invalid token signature: {e}")
        except Exception as e:
            logger.error(f"Token verification error: {e}")
            raise ValueError(f"Token verification failed: {e}")
    
    def is_token_expired(self, token: str) -> bool:
        """Check if token is expired without full verification."""
        try:
            # Decode without verification to get exp claim
            payload = jwt.decode(token, options={"verify_signature": False})
            exp = payload.get("exp", 0)
            return time.time() > exp
        except Exception:
            return True


class SecurityService:
    """Security service for user management and session handling."""
    
    def __init__(self, keycloak_service: KeycloakService):
        self.keycloak = keycloak_service
    
    async def get_or_create_user(self, token_payload: KeycloakTokenPayload) -> dict:
        """Get or create user from Keycloak token payload."""
        # TODO: Integrate with database
        user_data = {
            "keycloak_id": token_payload.sub,
            "email": token_payload.email,
            "email_verified": token_payload.email_verified,
            "name": token_payload.name,
            "given_name": token_payload.given_name,
            "family_name": token_payload.family_name,
            "username": token_payload.preferred_username,
            "roles": token_payload.roles,
        }
        
        logger.info(f"User authenticated: {user_data['email']}")
        return user_data


# Singleton instances
keycloak_service = KeycloakService()
security_service = SecurityService(keycloak_service)
