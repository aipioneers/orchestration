# AI Agent Orchestration Platform

A full-stack SaaS system for managing, orchestrating, and monitoring AI agent workflows at scale.

## Tech Stack

- **Frontend**: Next.js 16, React 19, TypeScript 5.7, Tailwind CSS 4
- **Backend**: FastAPI, Python 3.11+, SQLAlchemy 2.0, Pydantic v2
- **Database**: PostgreSQL 16 + pgvector
- **Cache/Queue**: Redis 7, Celery
- **Auth**: Keycloak (OIDC)
- **Deployment**: Docker, Docker Compose

## Project Structure

```
orchestration/
├── api/                    # FastAPI backend
│   ├── app/
│   │   ├── api/           # API routers
│   │   ├── core/          # Core configuration
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── workers/       # Celery workers
│   ├── alembic/           # Database migrations
│   └── tests/             # Backend tests
├── web/                    # Next.js frontend
│   ├── app/               # Next.js App Router
│   ├── components/        # React components
│   └── lib/               # Utilities
└── .github/
    └── workflows/         # CI/CD pipelines
```

## Quick Start

```bash
# Start all services
docker compose up -d

# Backend development
cd api
pip install -e ".[dev]"
uvicorn app.main:app --reload

# Frontend development
cd web
npm install
npm run dev
```

## Documentation

- [Architecture](../docs/plans/2026-06-27-agent-orchestration-platform-architecture.md)
- [Specification](../specs/007-agent-orchestration-platform-v2/)
- [Implementation Tasks](../specs/007-agent-orchestration-platform-v2/tasks.md)
