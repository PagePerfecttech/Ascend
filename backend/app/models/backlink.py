"""Backlink model for tracking backlinks and link building."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class Backlink(BaseModel):
    """Backlink model for tracking backlinks and link building.
    
    Stores information about backlinks pointing to the user's website,
    including source URL, anchor text, domain authority, and link status.
    
    Attributes:
        id: Unique identifier (UUID)
        goal_id: Foreign key to SEOGoal
        source_url: URL of the page linking to us
        target_url: URL being linked to
        anchor_text: Anchor text of the link
        domain_authority: Domain authority of source (0-100)
        page_authority: Page authority of source (0-100)
        link_type: Link type (dofollow, nofollow)
        status: Link status (active, lost, pending)
        discovered_at: When the link was discovered
        lost_at: When the link was lost (if applicable)
        quality_score: Quality score of the link (0-100)
        created_at: Timestamp when record was created
        updated_at: Timestamp when record was last updated
    """

    __tablename__ = "backlinks"

    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_url = Column(String(500), nullable=False, index=True)
    target_url = Column(String(500), nullable=False)
    anchor_text = Column(String(500), nullable=True)
    domain_authority = Column(Float, nullable=True)
    page_authority = Column(Float, nullable=True)
    link_type = Column(
        String(50),
        default="dofollow",
        nullable=False,
        index=True,
    )
    status = Column(
        String(50),
        default="active",
        nullable=False,
        index=True,
    )
    discovered_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    lost_at = Column(DateTime, nullable=True)
    quality_score = Column(Float, nullable=True)

    # Relationships
    seo_goal = relationship("SEOGoal", back_populates="backlinks")

    # Indexes
    __table_args__ = (
        Index("idx_backlink_goal_id_status", "goal_id", "status"),
        Index("idx_backlink_source_url", "source_url"),
        Index("idx_backlink_status", "status"),
        Index("idx_backlink_discovered_at", "discovered_at"),
    )

    def __repr__(self) -> str:
        """String representation of Backlink."""
        return f"<Backlink(id={self.id}, source={self.source_url}, status={self.status})>"
