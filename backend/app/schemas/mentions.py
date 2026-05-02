"""
Pydantic schemas for mention tracking.

This module defines request/response schemas for mention-related API endpoints.
"""

from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


# Mention Schemas

class MentionCreate(BaseModel):
    """Schema for creating a mention."""
    platform: str = Field(..., description="Platform (LinkedIn, Reddit, YouTube, Wikipedia, etc.)")
    mention_type: str = Field(..., description="Mention type (direct, indirect, branded, unbranded)")
    title: Optional[str] = Field(None, description="Title or headline")
    content: Optional[str] = Field(None, description="Full content")
    url: str = Field(..., description="URL to mention")
    author: Optional[str] = Field(None, description="Author name")
    author_url: Optional[str] = Field(None, description="Author URL")
    author_authority: Optional[float] = Field(0.5, description="Author authority (0-1)")
    is_verified: Optional[bool] = Field(False, description="Is from verified source")
    sentiment: Optional[float] = Field(0.0, description="Sentiment score (-1 to 1)")
    engagement: Optional[Dict[str, Any]] = Field(None, description="Engagement metrics")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class MentionResponse(BaseModel):
    """Schema for mention response."""
    id: str
    entity_id: str
    platform: str
    mention_type: str
    title: Optional[str]
    content: Optional[str]
    url: str
    author: Optional[str]
    author_url: Optional[str]
    author_authority: float
    is_verified: bool
    sentiment: float
    engagement: Dict[str, Any]
    created_at: Optional[str]
    detected_at: Optional[str]
    metadata: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Sentiment Analysis Schemas

class PlatformSentiment(BaseModel):
    """Schema for platform sentiment."""
    count: int
    avg_sentiment: float


class SentimentAnalysis(BaseModel):
    """Schema for sentiment analysis."""
    entity_id: str
    total_mentions: int
    avg_sentiment: float
    positive_count: int
    neutral_count: int
    negative_count: int
    platform_sentiment: Dict[str, PlatformSentiment]


# Engagement Analysis Schemas

class PlatformEngagement(BaseModel):
    """Schema for platform engagement."""
    count: int
    total_engagement: float
    avg_engagement: float


class EngagementAnalysis(BaseModel):
    """Schema for engagement analysis."""
    entity_id: str
    total_mentions: int
    avg_engagement: float
    platform_engagement: Dict[str, PlatformEngagement]


# Trend Schemas

class MentionTrendData(BaseModel):
    """Schema for mention trend data."""
    date: Optional[str]
    platform: str
    mention_count: int
    sentiment_avg: float
    engagement_avg: float


# Platform Statistics Schemas

class PlatformStats(BaseModel):
    """Schema for platform statistics."""
    count: int
    avg_sentiment: float
    avg_engagement: float
    verified_count: int


class PlatformStatsResponse(BaseModel):
    """Schema for platform statistics response."""
    entity_id: str
    total_mentions: int
    platform_stats: Dict[str, PlatformStats]
