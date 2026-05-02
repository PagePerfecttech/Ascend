"""Execution Log model for tracking AI agent task execution."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, DateTime, Text, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class ExecutionLog(BaseModel):
    """Execution Log model for tracking AI agent task execution.
    
    Stores detailed logs of AI agent task execution including status, timing,
    actions taken, results, and any errors encountered.
    
    Attributes:
        id: Unique identifier (UUID)
        agent_id: Foreign key to AIAgent
        goal_id: Foreign key to SEOGoal
        task_type: Type of task being executed
        status: Task status (pending, in_progress, completed, failed)
        start_time: When the task started
        end_time: When the task ended
        actions_taken: Array of actions taken during execution
        results: JSON object with execution results
        errors: Array of error messages if any
        metrics_impact: JSON object with impact on metrics
        created_at: Timestamp when log was created
        updated_at: Timestamp when log was last updated
    """

    __tablename__ = "execution_logs"

    agent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("ai_agents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    task_type = Column(String(100), nullable=False, index=True)
    status = Column(
        String(50),
        default="pending",
        nullable=False,
        index=True,
    )
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    actions_taken = Column(ARRAY(String), default=[], nullable=False)
    results = Column(JSON, default={}, nullable=False)
    errors = Column(ARRAY(String), default=[], nullable=False)
    metrics_impact = Column(JSON, default={}, nullable=False)

    # Relationships
    agent = relationship("AIAgent", back_populates="execution_logs")
    seo_goal = relationship("SEOGoal", back_populates="execution_logs")

    # Indexes
    __table_args__ = (
        Index("idx_execution_log_agent_id_status", "agent_id", "status"),
        Index("idx_execution_log_goal_id_status", "goal_id", "status"),
        Index("idx_execution_log_status", "status"),
        Index("idx_execution_log_task_type", "task_type"),
        Index("idx_execution_log_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        """String representation of ExecutionLog."""
        return f"<ExecutionLog(id={self.id}, task={self.task_type}, status={self.status})>"
