"""AI Agent model for storing agent information and status."""

from typing import Optional

from sqlalchemy import Column, String, Index
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class AIAgent(BaseModel):
    """AI Agent model for storing agent information and status.
    
    Stores information about specialized AI agents that execute SEO strategies.
    Each agent is specialized for a specific optimization dimension (GSO, ASO, NLP, etc.).
    
    Attributes:
        id: Unique identifier (UUID)
        agent_type: Type of agent (GSO, ASO, NLP, LLM, AEO, GEO, SXO, LEO, AIO, Quantum)
        status: Agent status (idle, executing, paused, error)
        assigned_goals: Array of assigned goal IDs
        current_task: JSON object with current task information
        performance_metrics: JSON object with performance metrics
        configuration: JSON object with agent configuration
        created_at: Timestamp when agent was created
        updated_at: Timestamp when agent was last updated
    """

    __tablename__ = "ai_agents"

    agent_type = Column(
        String(50),
        nullable=False,
        index=True,
    )
    status = Column(
        String(50),
        default="idle",
        nullable=False,
        index=True,
    )
    assigned_goals = Column(ARRAY(UUID(as_uuid=True)), default=[], nullable=False)
    current_task = Column(JSON, default={}, nullable=False)
    performance_metrics = Column(JSON, default={}, nullable=False)
    configuration = Column(JSON, default={}, nullable=False)

    # Relationships
    execution_logs = relationship(
        "ExecutionLog",
        back_populates="agent",
        cascade="all, delete-orphan",
        lazy="select",
    )

    # Indexes
    __table_args__ = (
        Index("idx_ai_agent_type_status", "agent_type", "status"),
        Index("idx_ai_agent_status", "status"),
        Index("idx_ai_agent_type", "agent_type"),
    )

    def __repr__(self) -> str:
        """String representation of AIAgent."""
        return f"<AIAgent(id={self.id}, type={self.agent_type}, status={self.status})>"
