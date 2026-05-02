"""
Mention model for tracking off-site brand mentions.

This module defines the Mention model for tracking brand mentions
across multiple platforms (LinkedIn, Reddit, YouTube, Wikipedia, etc.).
"""

from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from app.models.base import Base


class Mention(Base):
    """
    Mention model for tracking off-site brand mentions.
    
    Attributes:
        id: Unique identifier
        entity_id: Reference to Entity
        platform: Platform where mention was found (LinkedIn, Reddit, YouTube, Wikipedia, etc.)
        mention_type: Type of mention (direct, indirect, branded, unbranded)
        title: Title or headline of the mention
        content: Full content of the mention
        url: URL to the mention
        author: Author of the mention
        author_url: URL to author profile
        author_authority: Authority score of author (0-100)
        sentiment: Sentiment score (-1 to 1)
        engagement: Engagement metrics (likes, comments, shares, etc.)
        is_verified: Whether mention is from verified source
        created_at: When mention was created
        detected_at: When mention was detected by our system
        metadata: Additional metadata
    """
    
    __tablename__ = 'mention'
    
    id = Column(String(36), primary_key=True)
    entity_id = Column(String(36), ForeignKey('entity.id'), nullable=False, index=True)
    
    # Platform and mention details
    platform = Column(String(50), nullable=False, index=True)  # LinkedIn, Reddit, YouTube, Wikipedia, Quora, Medium
    mention_type = Column(String(50), nullable=False)  # direct, indirect, branded, unbranded
    
    # Content
    title = Column(String(500))
    content = Column(Text)
    url = Column(String(500), nullable=False, index=True)
    
    # Author information
    author = Column(String(255))
    author_url = Column(String(500))
    author_authority = Column(Float, default=0.5)  # 0-1
    is_verified = Column(Boolean, default=False)
    
    # Sentiment and engagement
    sentiment = Column(Float, default=0.0)  # -1 to 1
    engagement = Column(JSON, default={})  # likes, comments, shares, views, etc.
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    detected_at = Column(DateTime, default=datetime.utcnow)
    
    # Additional data
    extra_data = Column(JSON, default={})
    
    def __repr__(self):
        return f'<Mention {self.platform}: {self.title}>'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert mention to dictionary."""
        return {
            'id': self.id,
            'entity_id': self.entity_id,
            'platform': self.platform,
            'mention_type': self.mention_type,
            'title': self.title,
            'content': self.content,
            'url': self.url,
            'author': self.author,
            'author_url': self.author_url,
            'author_authority': self.author_authority,
            'is_verified': self.is_verified,
            'sentiment': self.sentiment,
            'engagement': self.engagement,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'extra_data': self.extra_data,
        }


class MentionTrend(Base):
    """
    Mention trend model for tracking mention trends over time.
    
    Attributes:
        id: Unique identifier
        entity_id: Reference to Entity
        platform: Platform
        date: Date of the trend data
        mention_count: Number of mentions on this date
        sentiment_avg: Average sentiment on this date
        engagement_avg: Average engagement on this date
        metadata: Additional metadata
    """
    
    __tablename__ = 'mention_trend'
    
    id = Column(String(36), primary_key=True)
    entity_id = Column(String(36), ForeignKey('entity.id'), nullable=False, index=True)
    
    # Trend details
    platform = Column(String(50), nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    
    # Metrics
    mention_count = Column(Integer, default=0)
    sentiment_avg = Column(Float, default=0.0)
    engagement_avg = Column(Float, default=0.0)
    
    # Metadata
    extra_data = Column(JSON, default={})
    
    def __repr__(self):
        return f'<MentionTrend {self.platform} on {self.date}>'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert trend to dictionary."""
        return {
            'id': self.id,
            'entity_id': self.entity_id,
            'platform': self.platform,
            'date': self.date.isoformat() if self.date else None,
            'mention_count': self.mention_count,
            'sentiment_avg': self.sentiment_avg,
            'engagement_avg': self.engagement_avg,
            'extra_data': self.extra_data,
        }
