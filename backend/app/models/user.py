"""User model for authentication and account management."""

from typing import Optional

from sqlalchemy import Boolean, Column, String, Text, Index
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import relationship

from .base import Base, BaseModel


class User(BaseModel):
    """User model for storing user account information.
    
    Stores user authentication credentials, profile information, subscription details,
    and preferences. Each user can have multiple SEO goals and brand mentions.
    
    Attributes:
        id: Unique identifier (UUID)
        email: User's email address (unique)
        password_hash: Hashed password for authentication
        first_name: User's first name
        last_name: User's last name
        company_name: User's company name
        role: User's role (admin, manager, analyst, viewer)
        subscription_tier: Subscription level (starter, professional, enterprise)
        is_active: Whether the user account is active
        preferences: JSON object storing user preferences
        created_at: Timestamp when user was created
        updated_at: Timestamp when user was last updated
    """

    __tablename__ = "users"

    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    company_name = Column(String(255), nullable=True)
    role = Column(
        String(50),
        default="analyst",
        nullable=False,
        index=True,
    )
    subscription_tier = Column(
        String(50),
        default="starter",
        nullable=False,
        index=True,
    )
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    preferences = Column(JSON, default={}, nullable=False)

    # Relationships
    seo_goals = relationship(
        "SEOGoal",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
    )
    brand_mentions = relationship(
        "BrandMention",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
    )

    # Indexes
    __table_args__ = (
        Index("idx_user_email_active", "email", "is_active"),
        Index("idx_user_subscription_tier", "subscription_tier"),
        Index("idx_user_role", "role"),
    )

    def __repr__(self) -> str:
        """String representation of User."""
        return f"<User(id={self.id}, email={self.email}, company={self.company_name})>"
