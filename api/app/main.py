"""FastAPI application factory and entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routers import agents, workflows, auth, monitoring, billing
from app.core.config import settings
from app.core.events import startup_event, shutdown_event
from app.core.middleware import RequestIDMiddleware
from app.utils.logging import configure_logging


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    configure_logging()
    
    app = FastAPI(
        title="AI Agent Orchestration Platform API",
        description="Full-stack SaaS for managing AI agent workflows",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # Request ID middleware (must be first)
    app.add_middleware(RequestIDMiddleware)
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Lifecycle events
    app.add_event_handler("startup", startup_event)
    app.add_event_handler("shutdown", shutdown_event)
    
    # Register routers
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
    app.include_router(agents.router, prefix="/api/v1/agents", tags=["agents"])
    app.include_router(workflows.router, prefix="/api/v1/workflows", tags=["workflows"])
    app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["monitoring"])
    app.include_router(billing.router, prefix="/api/v1/billing", tags=["billing"])
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "ok", "version": "0.1.0"}
    
    return app


app = create_app()
