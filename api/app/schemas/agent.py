"""Pydantic schemas for agent operations."""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime


class AgentBase(BaseModel):
    """Base agent schema."""
    name: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    role: str = Field(..., max_length=200)
    model_provider: str = Field(..., description="LLM provider (e.g., 'openai', 'anthropic', 'ollama')")
    model_name: str = Field(..., description="Specific model name")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1, le=128000)
    tools: Optional[list] = Field(default_factory=list)
    system_prompt: Optional[str] = Field(None, max_length=10000)


class AgentCreate(AgentBase):
    """Schema for creating a new agent."""
    pass


class AgentUpdate(BaseModel):
    """Schema for updating an agent."""
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    role: Optional[str] = Field(None, max_length=200)
    model_provider: Optional[str] = Field(None)
    model_name: Optional[str] = Field(None)
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(None, ge=1, le=128000)
    tools: Optional[list] = Field(None)
    system_prompt: Optional[str] = Field(None, max_length=10000)
    is_active: Optional[bool] = None


class AgentResponse(AgentBase):
    """Schema for agent response."""
    id: UUID
    user_id: UUID
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
