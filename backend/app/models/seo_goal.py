"""SEO Goal model for storing user's SEO optimization targets."""

from typing import Optional

from sqlalchemy import Column, String, Text, ForeignKey, Index, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import Base, BaseModel


class SEOGoal(BaseModel):
    """SEO Goal model for storing user's SEO optimization targets.
    
    Stores SEO goals with target keywords, locations, desired ranking positions,
    and optimization dimensions. Supports multi-keyword and multi-location goals.
    
    Attributes:
        id: Unique identifier (UUID)
        user_id: Foreign key to User
        name: Goal name
        description: Goal description
        target_keywords: Array of target keywords
        target_locations: Array of target locations
        desired_ranking_positions: Array of desired ranking positions
        optimization_dimensions: Array of optimization dimensions (GSO, ASO, NLP, etc.)
        status: Goal status (active, paused, completed, archived)
        target_website_url: Website URL being optimized
        baseline_metrics: JSON object with baseline metrics
        current_metrics: JSON object with current metrics
        assigned_agents: Array of assigned agent IDs
        created_at: Timestamp when goal was created
        updated_at: Timestamp when goal was last updated
    """

    __tablename__ = "seo_goals"

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_keywords = Column(ARRAY(String), default=[], nullable=False)
    target_locations = Column(ARRAY(String), default=[], nullable=False)
    desired_ranking_positions = Column(ARRAY(String), default=[], nullable=False)
    optimization_dimensions = Column(ARRAY(String), default=[], nullable=False)
    status = Column(
        String(50),
        default="active",
        nullable=False,
        index=True,
    )
    target_website_url = Column(String(500), nullable=True)
    baseline_metrics = Column(JSON, default={}, nullable=False)
    current_metrics = Column(JSON, default={}, nullable=False)
    assigned_agents = Column(ARRAY(UUID(as_uuid=True)), default=[], nullable=False)
    
    # Composite scoring fields (Phase 1)
    composite_score = Column(Integer, nullable=True, index=True)
    grade = Column(String(1), nullable=True)  # A-F
    grade_description = Column(String(255), nullable=True)
    grade_color = Column(String(7), nullable=True)  # Hex color code
    component_scores = Column(JSON, default={}, nullable=False)  # Individual scores
    weighted_scores = Column(JSON, default={}, nullable=False)  # Weighted scores
    last_score_update = Column(DateTime, nullable=True)
    
    # Individual component scores (Phase 1)
    technical_score = Column(Integer, nullable=True)
    on_page_score = Column(Integer, nullable=True)
    keyword_score = Column(Integer, nullable=True)
    content_score = Column(Integer, nullable=True)
    backlink_score = Column(Integer, nullable=True)
    competitor_score = Column(Integer, nullable=True)
    
    # Report and analysis fields (Phase 1)
    findings = Column(JSON, default=[], nullable=False)  # Analysis findings
    recommendations = Column(JSON, default=[], nullable=False)  # Recommendations
    metrics = Column(JSON, default={}, nullable=False)  # Analysis metrics
    executive_summary = Column(Text, nullable=True)  # Executive summary
    client_name = Column(String(255), nullable=True)  # Client name for reports
    organic_traffic_potential = Column(Integer, nullable=True)
    keyword_count = Column(Integer, nullable=True)
    competitor_gap = Column(Integer, nullable=True)

    # Relationships
    user = relationship("User", back_populates="seo_goals")
    ranking_records = relationship(
        "RankingRecord",
        back_populates="seo_goal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    backlinks = relationship(
        "Backlink",
        back_populates="seo_goal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    content = relationship(
        "Content",
        back_populates="seo_goal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    competitors = relationship(
        "Competitor",
        back_populates="seo_goal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    analytics_metrics = relationship(
        "AnalyticsMetric",
        back_populates="seo_goal",
        cascade="all, delete-orphan",
        lazy="select",
    )
    execution_logs = relationship(
        "ExecutionLog",
        back_populates="seo_goal",
        cascade="all, delete-orphan",
        lazy="select",
    )

    # Indexes
    __table_args__ = (
        Index("idx_seo_goal_user_id_status", "user_id", "status"),
        Index("idx_seo_goal_status", "status"),
        Index("idx_seo_goal_user_id", "user_id"),
    )

    def __repr__(self) -> str:
        """String representation of SEOGoal."""
        return f"<SEOGoal(id={self.id}, name={self.name}, status={self.status})>"
