"""Pydantic schemas for workflow operations."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime


class WorkflowNode(BaseModel):
    """Represents a node in the workflow graph."""
    id: str
    type: str = Field(..., description="Node type: agent, condition, parallel, sequence")
    agent_id: Optional[UUID] = Field(None, description="Agent ID if node type is 'agent'")
    config: Optional[Dict[str, Any]] = Field(default_factory=dict)


class WorkflowNodeLink(BaseModel):
    """Represents a link between nodes."""
    source: str
    target: str
    condition: Optional[str] = Field(None, description="Transition condition for conditional nodes")


class WorkflowBase(BaseModel):
    """Base workflow schema."""
    name: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    version: str = Field(default="1.0.0")
    nodes: List[WorkflowNode] = Field(..., min_length=1)
    links: List[WorkflowNodeLink] = Field(..., min_length=1)
    start_node: str = Field(..., description="ID of starting node")
    end_node: Optional[str] = Field(None, description="ID of ending node (optional for some patterns)")


class WorkflowCreate(WorkflowBase):
    """Schema for creating a new workflow."""
    is_active: bool = True


class WorkflowUpdate(BaseModel):
    """Schema for updating a workflow."""
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    description: Optional[str] = Field(None, max_length=1000)
    version: Optional[str] = Field(None)
    nodes: Optional[List[WorkflowNode]] = Field(None)
    links: Optional[List[WorkflowNodeLink]] = Field(None)
    start_node: Optional[str] = Field(None)
    end_node: Optional[str] = Field(None)
    is_active: Optional[bool] = None


class WorkflowResponse(WorkflowBase):
    """Schema for workflow response."""
    id: UUID
    user_id: UUID
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
