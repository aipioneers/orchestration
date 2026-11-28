"""OIDC session management service."""

import logging
import secrets
from dataclasses import dataclass
from typing import Optional

import redis.asyncio as redis

from app.core.config import settings
from app.core.security import KeycloakService, KeycloakTokenPayload, keycloak_service

logger = logging.getLogger(__name__)


@dataclass
class AuthSession:
    """Authentication session data."""
    session_id: str
    state: str
    code_verifier: Optional[str]
    redirect_uri: str
    created_at: float


class OIDCSessionService:
    """Service for managing OIDC authentication sessions."""
    
    def __init__(self, keycloak: KeycloakService):
        self.keycloak = keycloak
        self.redis_url = settings.redis_url
        self._redis: Optional[redis.Redis] = None
        self.session_ttl = 600  # 10 minutes for auth flow
    
    @property
    async def redis_client(self) -> redis.Redis:
        """Lazy initialization of Redis client."""
        if self._redis is None:
            self._redis = redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
        return self._redis
    
    async def create_session(
        self,
        state: str,
        code_verifier: str,
        redirect_uri: str,
    ) -> AuthSession:
        """Create a new authentication session."""
        session_id = secrets.token_urlsafe(32)
        
        session = AuthSession(
            session_id=session_id,
            state=state,
            code_verifier=code_verifier,
            redirect_uri=redirect_uri,
            created_at=settings.current_timestamp(),
        )
        
        # Store session in Redis
        r = await self.redis_client
        await r.hset(
            f"oidc:session:{session_id}",
            mapping={
                "state": state,
                "code_verifier": code_verifier,
                "redirect_uri": redirect_uri,
                "created_at": str(session.created_at),
            },
        )
        await r.expire(f"oidc:session:{session_id}", self.session_ttl)
        
        logger.info(f"Created OIDC session: {session_id}")
        return session
    
    async def get_session(self, session_id: str) -> Optional[AuthSession]:
        """Get authentication session by ID."""
        r = await self.redis_client
        data = await r.hgetall(f"oidc:session:{session_id}")
        
        if not data:
            return None
        
        return AuthSession(
            session_id=session_id,
            state=data["state"],
            code_verifier=data.get("code_verifier"),
            redirect_uri=data["redirect_uri"],
            created_at=float(data["created_at"]),
        )
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete authentication session."""
        r = await self.redis_client
        result = await r.delete(f"oidc:session:{session_id}")
        return result > 0
    
    async def validate_callback(
        self,
        session_id: str,
        state: str,
        code: str,
    ) -> tuple[AuthSession, str]:
        """Validate OIDC callback and return code verifier."""
        session = await self.get_session(session_id)
        
        if not session:
            raise ValueError("Invalid or expired session")
        
        if session.state != state:
            raise ValueError("State mismatch - possible CSRF attack")
        
        if not session.code_verifier:
            raise ValueError("Missing code verifier")
        
        return session, session.code_verifier


oidc_service = OIDCSessionService(keycloak_service)
