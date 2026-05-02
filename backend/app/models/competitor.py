"""Competitor model for tracking competitor analysis."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class Competitor(BaseModel):
    """Competitor model for tracking competitor analysis.
    
    Stores information about competitors including their keywords,
    backlink profiles, estimated traffic, and content strategies.
    
    Attributes:
        id: Unique identifier (UUID)
        goal_id: Foreign key to SEOGoal
        domain: Competitor domain
        keywords_ranking: JSON array of keywords they rank for
        backlink_count: Number of backlinks
        estimated_traffic: Estimated monthly traffic
        content_strategy: JSON object with content strategy analysis
        last_analyzed_at: When competitor was last analyzed
        analysis_frequency: How often to analyze (daily, weekly, monthly)
        created_at: Timestamp when record was created
        updated_at: Timestamp when record was last updated
    """

    __tablename__ = "competitors"

    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    domain = Column(String(255), nullable=False, index=True)
    keywords_ranking = Column(JSON, default=[], nullable=False)
    backlink_count = Column(Integer, nullable=True)
    estimated_traffic = Column(Integer, nullable=True)
    content_strategy = Column(JSON, default={}, nullable=False)
    last_analyzed_at = Column(DateTime, nullable=True)
    analysis_frequency = Column(
        String(50),
        default="weekly",
        nullable=False,
    )

    # Relationships
    seo_goal = relationship("SEOGoal", back_populates="competitors")

    # Indexes
    __table_args__ = (
        Index("idx_competitor_goal_id_domain", "goal_id", "domain"),
        Index("idx_competitor_domain", "domain"),
        Index("idx_competitor_last_analyzed_at", "last_analyzed_at"),
    )

    def __repr__(self) -> str:
        """String representation of Competitor."""
        return f"<Competitor(id={self.id}, domain={self.domain})>"
