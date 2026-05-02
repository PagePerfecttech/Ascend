"""Analytics Metric model for storing SEO metrics and analytics data."""

from datetime import datetime

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class AnalyticsMetric(BaseModel):
    """Analytics Metric model for storing SEO metrics and analytics data.
    
    Stores time-series metrics for organic traffic, rankings, backlinks,
    visibility scores, and other SEO performance indicators.
    
    Attributes:
        id: Unique identifier (UUID)
        goal_id: Foreign key to SEOGoal
        metric_type: Type of metric (organic_traffic, rankings, backlinks, visibility, etc.)
        metric_value: The metric value
        recorded_at: When the metric was recorded
        dimension: Dimension of the metric (e.g., keyword, location, device)
        comparison_value: Value from previous period for comparison
        created_at: Timestamp when record was created
        updated_at: Timestamp when record was last updated
    """

    __tablename__ = "analytics_metrics"

    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    metric_type = Column(
        String(100),
        nullable=False,
        index=True,
    )
    metric_value = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    dimension = Column(String(255), nullable=True, index=True)
    comparison_value = Column(Float, nullable=True)

    # Relationships
    seo_goal = relationship("SEOGoal", back_populates="analytics_metrics")

    # Indexes
    __table_args__ = (
        Index("idx_analytics_metric_goal_id_metric_type", "goal_id", "metric_type"),
        Index("idx_analytics_metric_goal_id_recorded_at", "goal_id", "recorded_at"),
        Index("idx_analytics_metric_metric_type_recorded_at", "metric_type", "recorded_at"),
        Index("idx_analytics_metric_recorded_at", "recorded_at"),
    )

    def __repr__(self) -> str:
        """String representation of AnalyticsMetric."""
        return f"<AnalyticsMetric(id={self.id}, type={self.metric_type}, value={self.metric_value})>"
