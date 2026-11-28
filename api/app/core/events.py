"""Application lifecycle event handlers."""

import asyncio
import logging

from app.core.config import settings
from app.database import get_db, engine
from app.utils.logging import get_logger

logger = get_logger(__name__)


async def startup_event() -> None:
    """Handle application startup events."""
    logger.info("Starting up AI Agent Orchestration Platform API")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Test database connection
    try:
        async with engine.connect() as conn:
            await conn.execute("SELECT 1")
        logger.info("Database connection verified")
    except Exception as e:
        logger.warning(f"Database connection test failed: {e}")
    
    # Test Redis connection
    try:
        from app.core.security import keycloak_service
        import redis.asyncio as redis
        r = redis.from_url(settings.redis_url, decode_responses=True)
        await r.ping()
        await r.close()
        logger.info("Redis connection verified")
    except Exception as e:
        logger.warning(f"Redis connection test failed: {e}")


async def shutdown_event() -> None:
    """Handle application shutdown events."""
    logger.info("Shutting down AI Agent Orchestration Platform API")
    await engine.dispose()
