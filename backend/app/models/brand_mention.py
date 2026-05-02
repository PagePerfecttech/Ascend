"""Brand Mention model for tracking brand mentions and reputation."""

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class BrandMention(BaseModel):
    """Brand Mention model for tracking brand mentions and reputation.
    
    Stores information about brand mentions across websites, blogs, news sites,
    and social media, including sentiment analysis and link status.
    
    Attributes:
        id: Unique identifier (UUID)
        user_id: Foreign key to User
        mention_text: The text of the mention
        source_url: URL where the mention was found
        source_type: Type of source (website, blog, news, social_media)
        sentiment: Sentiment of the mention (positive, neutral, negative)
        has_link: Whether the mention includes a link
        discovered_at: When the mention was discovered
        status: Status of the mention (new, contacted, converted, ignored)
        created_at: Timestamp when record was created
        updated_at: Timestamp when record was last updated
    """

    __tablename__ = "brand_mentions"

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    mention_text = Column(String(1000), nullable=False)
    source_url = Column(String(500), nullable=False, index=True)
    source_type = Column(
        String(50),
        default="website",
        nullable=False,
        index=True,
    )
    sentiment = Column(
        String(50),
        default="neutral",
        nullable=False,
        index=True,
    )
    has_link = Column(Boolean, default=False, nullable=False, index=True)
    discovered_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    status = Column(
        String(50),
        default="new",
        nullable=False,
        index=True,
    )

    # Relationships
    user = relationship("User", back_populates="brand_mentions")

    # Indexes
    __table_args__ = (
        Index("idx_brand_mention_user_id_status", "user_id", "status"),
        Index("idx_brand_mention_user_id_has_link", "user_id", "has_link"),
        Index("idx_brand_mention_sentiment", "sentiment"),
        Index("idx_brand_mention_discovered_at", "discovered_at"),
    )

    def __repr__(self) -> str:
        """String representation of BrandMention."""
        return f"<BrandMention(id={self.id}, source={self.source_url}, sentiment={self.sentiment})>"
