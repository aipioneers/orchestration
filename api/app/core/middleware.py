"""Middleware for request processing and authentication."""

import logging
import uuid
from typing import Annotated, Optional

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.security import KeycloakTokenPayload, keycloak_service

logger = logging.getLogger(__name__)

# Security scheme for Bearer token authentication
security = HTTPBearer(auto_error=False)


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware to add unique request ID to all requests."""
    
    async def dispatch(self, request: Request, call_next):
        # Generate or reuse request ID
        request_id = request.headers.get("X-Request-ID")
        if not request_id:
            request_id = str(uuid.uuid4())
        
        # Add to request state
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response


async def get_request_id(request: Request) -> str:
    """Get request ID from request state."""
    return getattr(request.state, "request_id", "unknown")


RequestID = Annotated[str, Depends(get_request_id)]


async def verify_keycloak_token(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)],
) -> KeycloakTokenPayload:
    """Verify Keycloak JWT token and return payload."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        token_payload = keycloak_service.verify_token(credentials.credentials)
        
        # Check token expiration
        if keycloak_service.is_token_expired(credentials.credentials):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired",
            )
        
        return token_payload
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


TokenPayload = Annotated[KeycloakTokenPayload, Depends(verify_keycloak_token)]


async def optional_keycloak_token(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)],
) -> Optional[KeycloakTokenPayload]:
    """Optionally verify Keycloak JWT token (for endpoints that support both authed and public access)."""
    if credentials is None:
        return None
    
    try:
        token_payload = keycloak_service.verify_token(credentials.credentials)
        
        # Check token expiration
        if keycloak_service.is_token_expired(credentials.credentials):
            return None
        
        return token_payload
        
    except (ValueError, HTTPException):
        return None


OptionalTokenPayload = Annotated[Optional[KeycloakTokenPayload], Depends(optional_keycloak_token)]
