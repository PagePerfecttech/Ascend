"""Content model for managing generated and published content."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Text, Float, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSON, ARRAY
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class Content(BaseModel):
    """Content model for managing generated and published content.
    
    Stores blog posts, landing pages, guides, and other content generated
    by AI agents, including SEO metrics and performance tracking.
    
    Attributes:
        id: Unique identifier (UUID)
        goal_id: Foreign key to SEOGoal
        title: Content title
        content: Content body (HTML or Markdown)
        content_type: Type of content (blog_post, landing_page, guide, etc.)
        target_keywords: Array of target keywords
        status: Content status (draft, published, archived)
        seo_score: SEO score (0-100)
        performance_metrics: JSON object with performance data
        created_at: Timestamp when content was created
        published_at: Timestamp when content was published
        updated_at: Timestamp when content was last updated
        variations: Array of content variations for A/B testing
    """

    __tablename__ = "content"

    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title = Column(String(500), nullable=False, index=True)
    content = Column(Text, nullable=False)
    content_type = Column(
        String(100),
        default="blog_post",
        nullable=False,
        index=True,
    )
    target_keywords = Column(ARRAY(String), default=[], nullable=False)
    status = Column(
        String(50),
        default="draft",
        nullable=False,
        index=True,
    )
    seo_score = Column(Float, nullable=True)
    performance_metrics = Column(JSON, default={}, nullable=False)
    published_at = Column(DateTime, nullable=True)
    variations = Column(JSON, default=[], nullable=False)

    # Relationships
    seo_goal = relationship("SEOGoal", back_populates="content")

    # Indexes
    __table_args__ = (
        Index("idx_content_goal_id_status", "goal_id", "status"),
        Index("idx_content_status", "status"),
        Index("idx_content_content_type", "content_type"),
        Index("idx_content_published_at", "published_at"),
    )

    def __repr__(self) -> str:
        """String representation of Content."""
        return f"<Content(id={self.id}, title={self.title}, status={self.status})>"
