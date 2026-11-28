"""Agent model and related database entities."""

from datetime import datetime
from typing import Optional, Dict, Any

from sqlalchemy import String, Boolean, DateTime, JSON, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base


class Agent(Base):
    """Agent model for AI agent definitions."""
    
    __tablename__ = "agents"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Agent configuration
    adapter_type: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., "opencode_local", "claude", "codex"
    adapter_config: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    
    # Agent state
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Metadata
    created_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f"<Agent(id={self.id}, name={self.name}, adapter={self.adapter_type})>"


class AgentRun(Base):
    """Agent run model for tracking agent executions."""
    
    __tablename__ = "agent_runs"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    agent_id: Mapped[str] = mapped_column(String(36), ForeignKey("agents.id"), nullable=False)
    
    # Run state
    status: Mapped[str] = mapped_column(String(50), nullable=False)  # pending, running, completed, failed
    status_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Run context
    issue_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    invocation_source: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    trigger_detail: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Metadata
    run_metadata: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    
    def __repr__(self) -> str:
        return f"<AgentRun(id={self.id}, agent_id={self.agent_id}, status={self.status})>"
