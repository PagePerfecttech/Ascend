"""
API routes for mention tracking.

This module provides REST API endpoints for tracking off-site brand mentions,
analyzing sentiment, and tracking mention trends.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.mentions.mention_tracker import MentionTracker
from app.schemas.mentions import (
    MentionCreate,
    MentionResponse,
    SentimentAnalysis,
    EngagementAnalysis,
    MentionTrendData,
    PlatformStatsResponse,
)

router = APIRouter(prefix="/api/v1/phase3/mentions", tags=["phase3-mentions"])


# Mention Management Endpoints

@router.post("/{entity_id}", response_model=MentionResponse)
def add_mention(entity_id: str, mention_data: MentionCreate, db: Session = Depends(get_db)):
    """
    Add a mention for an entity.
    
    Args:
        entity_id: Entity ID
        mention_data: Mention data
        db: Database session
        
    Returns:
        Created mention
    """
    tracker = MentionTracker(db)
    mention = tracker.add_mention(entity_id, mention_data)
    if not mention:
        raise HTTPException(status_code=404, detail="Entity not found")
    return mention.to_dict()


@router.get("/{entity_id}", response_model=List[MentionResponse])
def get_mentions(
    entity_id: str,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Get mentions for an entity.
    
    Args:
        entity_id: Entity ID
        limit: Maximum number of results
        offset: Offset for pagination
        db: Database session
        
    Returns:
        List of mentions
    """
    tracker = MentionTracker(db)
    mentions = tracker.get_mentions(entity_id, limit=limit, offset=offset)
    return [m.to_dict() for m in mentions]


@router.get("/{entity_id}/platform/{platform}", response_model=List[MentionResponse])
def get_mentions_by_platform(
    entity_id: str,
    platform: str,
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """
    Get mentions for an entity from a specific platform.
    
    Args:
        entity_id: Entity ID
        platform: Platform name
        limit: Maximum number of results
        db: Database session
        
    Returns:
        List of mentions
    """
    tracker = MentionTracker(db)
    mentions = tracker.get_mentions_by_platform(entity_id, platform, limit=limit)
    return [m.to_dict() for m in mentions]


@router.get("/{entity_id}/type/{mention_type}", response_model=List[MentionResponse])
def get_mentions_by_type(entity_id: str, mention_type: str, db: Session = Depends(get_db)):
    """
    Get mentions for an entity by type.
    
    Args:
        entity_id: Entity ID
        mention_type: Mention type (direct, indirect, branded, unbranded)
        db: Database session
        
    Returns:
        List of mentions
    """
    tracker = MentionTracker(db)
    mentions = tracker.get_mentions_by_type(entity_id, mention_type)
    return [m.to_dict() for m in mentions]


# Sentiment Analysis Endpoints

@router.get("/{entity_id}/sentiment", response_model=SentimentAnalysis)
def get_sentiment_analysis(
    entity_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """
    Get sentiment analysis for an entity.
    
    Args:
        entity_id: Entity ID
        days: Number of days to analyze
        db: Database session
        
    Returns:
        Sentiment analysis
    """
    tracker = MentionTracker(db)
    return tracker.get_sentiment_analysis(entity_id, days=days)


# Engagement Analysis Endpoints

@router.get("/{entity_id}/engagement", response_model=EngagementAnalysis)
def get_engagement_analysis(
    entity_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """
    Get engagement analysis for an entity.
    
    Args:
        entity_id: Entity ID
        days: Number of days to analyze
        db: Database session
        
    Returns:
        Engagement analysis
    """
    tracker = MentionTracker(db)
    return tracker.get_engagement_analysis(entity_id, days=days)


# Trend Analysis Endpoints

@router.get("/{entity_id}/trends", response_model=List[MentionTrendData])
def get_trends(
    entity_id: str,
    platform: Optional[str] = Query(None),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    """
    Get mention trends for an entity.
    
    Args:
        entity_id: Entity ID
        platform: Optional platform filter
        days: Number of days to analyze
        db: Database session
        
    Returns:
        List of trend data
    """
    tracker = MentionTracker(db)
    return tracker.get_trends(entity_id, platform=platform, days=days)


# Platform Statistics Endpoints

@router.get("/{entity_id}/platform-stats", response_model=PlatformStatsResponse)
def get_platform_stats(entity_id: str, db: Session = Depends(get_db)):
    """
    Get mention statistics by platform.
    
    Args:
        entity_id: Entity ID
        db: Database session
        
    Returns:
        Platform statistics
    """
    tracker = MentionTracker(db)
    return tracker.get_platform_stats(entity_id)
