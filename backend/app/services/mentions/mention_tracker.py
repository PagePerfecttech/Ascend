"""
Mention tracking service for tracking off-site brand mentions.

This module provides services for tracking brand mentions across multiple platforms
and analyzing mention trends.
"""

import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.models.mention import Mention, MentionTrend
from app.models.entity import Entity
from app.schemas.mentions import MentionCreate


class MentionTracker:
    """
    Service for tracking off-site brand mentions.
    
    Provides methods for:
    - Tracking mentions across platforms
    - Analyzing mention sentiment
    - Calculating engagement metrics
    - Tracking mention trends
    """
    
    def __init__(self, db: Session):
        """Initialize mention tracker with database session."""
        self.db = db
    
    # Mention Management
    
    def add_mention(self, entity_id: str, mention_data: MentionCreate) -> Optional[Mention]:
        """
        Add a mention for an entity.
        
        Args:
            entity_id: Entity ID
            mention_data: Mention data
            
        Returns:
            Created mention or None if entity not found
        """
        entity = self.db.query(Entity).filter(Entity.id == entity_id).first()
        if not entity:
            return None
        
        mention = Mention(
            id=str(uuid.uuid4()),
            entity_id=entity_id,
            platform=mention_data.platform,
            mention_type=mention_data.mention_type,
            title=mention_data.title,
            content=mention_data.content,
            url=mention_data.url,
            author=mention_data.author,
            author_url=mention_data.author_url,
            author_authority=mention_data.author_authority or 0.5,
            is_verified=mention_data.is_verified or False,
            sentiment=mention_data.sentiment or 0.0,
            engagement=mention_data.engagement or {},
            extra_data=mention_data.metadata or {},
        )
        
        self.db.add(mention)
        
        # Update entity mention count
        entity.mention_count += 1
        entity.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(mention)
        
        # Update trends
        self._update_mention_trend(entity_id, mention_data.platform)
        
        return mention
    
    def get_mention(self, mention_id: str) -> Optional[Mention]:
        """
        Get mention by ID.
        
        Args:
            mention_id: Mention ID
            
        Returns:
            Mention or None if not found
        """
        return self.db.query(Mention).filter(Mention.id == mention_id).first()
    
    def get_mentions(self, entity_id: str, limit: int = 100, offset: int = 0) -> List[Mention]:
        """
        Get mentions for an entity.
        
        Args:
            entity_id: Entity ID
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of mentions
        """
        return (
            self.db.query(Mention)
            .filter(Mention.entity_id == entity_id)
            .order_by(desc(Mention.created_at))
            .limit(limit)
            .offset(offset)
            .all()
        )
    
    def get_mentions_by_platform(self, entity_id: str, platform: str, limit: int = 100) -> List[Mention]:
        """
        Get mentions for an entity from a specific platform.
        
        Args:
            entity_id: Entity ID
            platform: Platform name
            limit: Maximum number of results
            
        Returns:
            List of mentions
        """
        return (
            self.db.query(Mention)
            .filter(Mention.entity_id == entity_id, Mention.platform == platform)
            .order_by(desc(Mention.created_at))
            .limit(limit)
            .all()
        )
    
    def get_mentions_by_type(self, entity_id: str, mention_type: str) -> List[Mention]:
        """
        Get mentions for an entity by type.
        
        Args:
            entity_id: Entity ID
            mention_type: Mention type (direct, indirect, branded, unbranded)
            
        Returns:
            List of mentions
        """
        return (
            self.db.query(Mention)
            .filter(Mention.entity_id == entity_id, Mention.mention_type == mention_type)
            .order_by(desc(Mention.created_at))
            .all()
        )
    
    # Sentiment Analysis
    
    def get_sentiment_analysis(self, entity_id: str, days: int = 30) -> Dict[str, Any]:
        """
        Get sentiment analysis for an entity.
        
        Args:
            entity_id: Entity ID
            days: Number of days to analyze
            
        Returns:
            Sentiment analysis
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        mentions = (
            self.db.query(Mention)
            .filter(Mention.entity_id == entity_id, Mention.created_at >= cutoff_date)
            .all()
        )
        
        if not mentions:
            return {
                'entity_id': entity_id,
                'total_mentions': 0,
                'avg_sentiment': 0.0,
                'positive_count': 0,
                'neutral_count': 0,
                'negative_count': 0,
                'platform_sentiment': {},
            }
        
        # Calculate sentiment metrics
        total_sentiment = sum(m.sentiment for m in mentions)
        avg_sentiment = total_sentiment / len(mentions)
        
        positive_count = sum(1 for m in mentions if m.sentiment > 0.1)
        neutral_count = sum(1 for m in mentions if -0.1 <= m.sentiment <= 0.1)
        negative_count = sum(1 for m in mentions if m.sentiment < -0.1)
        
        # Platform breakdown
        platform_sentiment = {}
        for mention in mentions:
            if mention.platform not in platform_sentiment:
                platform_sentiment[mention.platform] = {'count': 0, 'avg_sentiment': 0.0}
            platform_sentiment[mention.platform]['count'] += 1
            platform_sentiment[mention.platform]['avg_sentiment'] += mention.sentiment
        
        for platform in platform_sentiment:
            count = platform_sentiment[platform]['count']
            platform_sentiment[platform]['avg_sentiment'] /= count
        
        return {
            'entity_id': entity_id,
            'total_mentions': len(mentions),
            'avg_sentiment': avg_sentiment,
            'positive_count': positive_count,
            'neutral_count': neutral_count,
            'negative_count': negative_count,
            'platform_sentiment': platform_sentiment,
        }
    
    # Engagement Analysis
    
    def get_engagement_analysis(self, entity_id: str, days: int = 30) -> Dict[str, Any]:
        """
        Get engagement analysis for an entity.
        
        Args:
            entity_id: Entity ID
            days: Number of days to analyze
            
        Returns:
            Engagement analysis
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        mentions = (
            self.db.query(Mention)
            .filter(Mention.entity_id == entity_id, Mention.created_at >= cutoff_date)
            .all()
        )
        
        if not mentions:
            return {
                'entity_id': entity_id,
                'total_mentions': 0,
                'avg_engagement': 0.0,
                'platform_engagement': {},
            }
        
        # Calculate engagement metrics
        total_engagement = 0.0
        platform_engagement = {}
        
        for mention in mentions:
            engagement = mention.engagement or {}
            mention_engagement = sum(engagement.values()) if engagement else 0
            total_engagement += mention_engagement
            
            if mention.platform not in platform_engagement:
                platform_engagement[mention.platform] = {'count': 0, 'total_engagement': 0}
            platform_engagement[mention.platform]['count'] += 1
            platform_engagement[mention.platform]['total_engagement'] += mention_engagement
        
        avg_engagement = total_engagement / len(mentions) if mentions else 0.0
        
        for platform in platform_engagement:
            count = platform_engagement[platform]['count']
            platform_engagement[platform]['avg_engagement'] = (
                platform_engagement[platform]['total_engagement'] / count
            )
        
        return {
            'entity_id': entity_id,
            'total_mentions': len(mentions),
            'avg_engagement': avg_engagement,
            'platform_engagement': platform_engagement,
        }
    
    # Trend Analysis
    
    def get_trends(self, entity_id: str, platform: Optional[str] = None, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get mention trends for an entity.
        
        Args:
            entity_id: Entity ID
            platform: Optional platform filter
            days: Number of days to analyze
            
        Returns:
            List of trend data
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        query = self.db.query(MentionTrend).filter(
            MentionTrend.entity_id == entity_id,
            MentionTrend.date >= cutoff_date,
        )
        
        if platform:
            query = query.filter(MentionTrend.platform == platform)
        
        trends = query.order_by(MentionTrend.date).all()
        
        return [
            {
                'date': trend.date.isoformat() if trend.date else None,
                'platform': trend.platform,
                'mention_count': trend.mention_count,
                'sentiment_avg': trend.sentiment_avg,
                'engagement_avg': trend.engagement_avg,
            }
            for trend in trends
        ]
    
    def _update_mention_trend(self, entity_id: str, platform: str) -> None:
        """
        Update mention trend for today.
        
        Args:
            entity_id: Entity ID
            platform: Platform name
        """
        today = datetime.utcnow().date()
        
        # Get or create trend for today
        trend = (
            self.db.query(MentionTrend)
            .filter(
                MentionTrend.entity_id == entity_id,
                MentionTrend.platform == platform,
                func.date(MentionTrend.date) == today,
            )
            .first()
        )
        
        if not trend:
            trend = MentionTrend(
                id=str(uuid.uuid4()),
                entity_id=entity_id,
                platform=platform,
                date=datetime.utcnow(),
            )
            self.db.add(trend)
        
        # Recalculate metrics for today
        today_mentions = (
            self.db.query(Mention)
            .filter(
                Mention.entity_id == entity_id,
                Mention.platform == platform,
                func.date(Mention.created_at) == today,
            )
            .all()
        )
        
        if today_mentions:
            trend.mention_count = len(today_mentions)
            trend.sentiment_avg = sum(m.sentiment for m in today_mentions) / len(today_mentions)
            
            total_engagement = sum(
                sum(m.engagement.values()) if m.engagement else 0
                for m in today_mentions
            )
            trend.engagement_avg = total_engagement / len(today_mentions)
        
        self.db.commit()
    
    # Platform Statistics
    
    def get_platform_stats(self, entity_id: str) -> Dict[str, Any]:
        """
        Get mention statistics by platform.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            Platform statistics
        """
        mentions = self.db.query(Mention).filter(Mention.entity_id == entity_id).all()
        
        platform_stats = {}
        for mention in mentions:
            if mention.platform not in platform_stats:
                platform_stats[mention.platform] = {
                    'count': 0,
                    'avg_sentiment': 0.0,
                    'avg_engagement': 0.0,
                    'verified_count': 0,
                }
            
            stats = platform_stats[mention.platform]
            stats['count'] += 1
            stats['avg_sentiment'] += mention.sentiment
            
            engagement = sum(mention.engagement.values()) if mention.engagement else 0
            stats['avg_engagement'] += engagement
            
            if mention.is_verified:
                stats['verified_count'] += 1
        
        # Normalize averages
        for platform in platform_stats:
            count = platform_stats[platform]['count']
            if count > 0:
                platform_stats[platform]['avg_sentiment'] /= count
                platform_stats[platform]['avg_engagement'] /= count
        
        return {
            'entity_id': entity_id,
            'total_mentions': len(mentions),
            'platform_stats': platform_stats,
        }
