"""Link opportunity model for tracking potential backlink sources."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Index, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class LinkOpportunity(BaseModel):
    """Link opportunity model for tracking potential backlink sources.
    
    Stores information about potential websites where we could get backlinks,
    including domain metrics, relevance, and outreach status.
    
    Attributes:
        id: Unique identifier (UUID)
        goal_id: Foreign key to SEOGoal
        website_url: URL of the potential linking website
        domain_authority: Domain authority (0-100)
        page_authority: Page authority (0-100)
        spam_score: Spam score (0-100)
        relevance_score: Relevance to our niche (0-100)
        traffic_estimate: Estimated monthly traffic
        contact_email: Contact email for outreach
        contact_name: Contact person name
        outreach_status: Status of outreach (not_contacted, contacted, interested, rejected)
        outreach_attempts: Number of outreach attempts
        last_outreach_date: Date of last outreach
        notes: Additional notes about the opportunity
        metadata: Additional metadata (JSON)
        created_at: Timestamp when record was created
        updated_at: Timestamp when record was last updated
    """

    __tablename__ = "link_opportunities"

    goal_id = Column(
        UUID(as_uuid=True),
        ForeignKey("seo_goals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    website_url = Column(String(500), nullable=False, index=True)
    domain_authority = Column(Float, nullable=True)
    page_authority = Column(Float, nullable=True)
    spam_score = Column(Float, nullable=True)
    relevance_score = Column(Float, nullable=True)
    traffic_estimate = Column(Integer, nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_name = Column(String(255), nullable=True)
    outreach_status = Column(
        String(50),
        default="not_contacted",
        nullable=False,
        index=True,
    )
    outreach_attempts = Column(Integer, default=0, nullable=False)
    last_outreach_date = Column(DateTime, nullable=True)
    notes = Column(String(1000), nullable=True)
    metadata = Column(JSON, nullable=True)

    # Relationships
    seo_goal = relationship("SEOGoal", back_populates="link_opportunities")

    # Indexes
    __table_args__ = (
        Index("idx_link_opp_goal_id_status", "goal_id", "outreach_status"),
        Index("idx_link_opp_website_url", "website_url"),
        Index("idx_link_opp_relevance", "relevance_score"),
        Index("idx_link_opp_domain_authority", "domain_authority"),
    )

    def __repr__(self) -> str:
        """String representation of LinkOpportunity."""
        return f"<LinkOpportunity(id={self.id}, website={self.website_url}, status={self.outreach_status})>"
