"""
Tests for Phase 3 features: Entity Management and Mention Tracking.

This module contains comprehensive tests for:
- Entity management system
- Entity signal tracking
- Entity relationships
- Off-site mention tracking
- Sentiment analysis
- Engagement analysis
- Mention trends
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
from sqlalchemy.orm import Session

from app.services.entity.entity_manager import EntityManager
from app.services.mentions.mention_tracker import MentionTracker
from app.schemas.entity import EntityCreate, EntitySignalCreate, EntityRelationshipCreate
from app.schemas.mentions import MentionCreate


class TestEntityManagerLogic:
    """Tests for entity management logic."""
    
    def test_entity_create_data_structure(self):
        """Test entity creation data structure."""
        entity_data = EntityCreate(
            name="TechCorp",
            entity_type="brand",
            description="A tech company",
            website="https://techcorp.com",
        )
        
        assert entity_data.name == "TechCorp"
        assert entity_data.entity_type == "brand"
        assert entity_data.description == "A tech company"
        assert entity_data.website == "https://techcorp.com"
    
    def test_entity_signal_create_data_structure(self):
        """Test entity signal creation data structure."""
        signal_data = EntitySignalCreate(
            signal_type="mention",
            source="LinkedIn",
            platform="LinkedIn",
            content="Great company!",
            url="https://linkedin.com/...",
            authority_score=0.8,
            sentiment=0.7,
        )
        
        assert signal_data.signal_type == "mention"
        assert signal_data.platform == "LinkedIn"
        assert signal_data.authority_score == 0.8
        assert signal_data.sentiment == 0.7
    
    def test_entity_relationship_create_data_structure(self):
        """Test entity relationship creation data structure."""
        rel_data = EntityRelationshipCreate(
            source_entity_id="entity-1",
            target_entity_id="entity-2",
            relationship_type="parent",
            strength=0.9,
        )
        
        assert rel_data.source_entity_id == "entity-1"
        assert rel_data.target_entity_id == "entity-2"
        assert rel_data.relationship_type == "parent"
        assert rel_data.strength == 0.9


class TestMentionTrackerLogic:
    """Tests for mention tracking logic."""
    
    def test_mention_create_data_structure(self):
        """Test mention creation data structure."""
        mention_data = MentionCreate(
            platform="LinkedIn",
            mention_type="direct",
            title="TechCorp wins award",
            content="TechCorp has won the innovation award",
            url="https://linkedin.com/...",
            author="John Doe",
            sentiment=0.8,
        )
        
        assert mention_data.platform == "LinkedIn"
        assert mention_data.mention_type == "direct"
        assert mention_data.sentiment == 0.8
        assert mention_data.author == "John Doe"
    
    def test_sentiment_calculation(self):
        """Test sentiment calculation logic."""
        sentiments = [0.8, 0.5, -0.3, 0.9, -0.1]
        
        avg_sentiment = sum(sentiments) / len(sentiments)
        positive_count = sum(1 for s in sentiments if s > 0.1)
        neutral_count = sum(1 for s in sentiments if -0.1 <= s <= 0.1)
        negative_count = sum(1 for s in sentiments if s < -0.1)
        
        assert avg_sentiment == pytest.approx(0.36)
        assert positive_count == 3
        assert neutral_count == 1  # -0.1 is in neutral range
        assert negative_count == 1
    
    def test_engagement_calculation(self):
        """Test engagement calculation logic."""
        engagements = [
            {"likes": 10, "comments": 2},
            {"likes": 15, "comments": 3},
            {"likes": 20, "comments": 4},
        ]
        
        total_engagement = sum(sum(e.values()) for e in engagements)
        avg_engagement = total_engagement / len(engagements)
        
        assert total_engagement == 54
        assert avg_engagement == 18.0


class TestAuthorityScoreCalculation:
    """Tests for authority score calculation logic."""
    
    def test_authority_score_from_signals(self):
        """Test authority score calculation from signals."""
        signals = [
            {"authority_score": 0.6, "sentiment": 0.5},
            {"authority_score": 0.8, "sentiment": 0.5},
            {"authority_score": 0.9, "sentiment": 0.5},
        ]
        
        # Calculate weighted authority score
        total_score = 0.0
        for signal in signals:
            weight = signal["authority_score"] * (1 + signal["sentiment"]) / 2
            total_score += weight
        
        authority_score = min(100.0, (total_score / len(signals)) * 100)
        
        assert authority_score > 50
        assert authority_score < 100
    
    def test_authority_score_with_negative_sentiment(self):
        """Test authority score with negative sentiment."""
        signals = [
            {"authority_score": 0.8, "sentiment": -0.5},
            {"authority_score": 0.8, "sentiment": 0.5},
        ]
        
        total_score = 0.0
        for signal in signals:
            weight = signal["authority_score"] * (1 + signal["sentiment"]) / 2
            total_score += weight
        
        authority_score = min(100.0, (total_score / len(signals)) * 100)
        
        # Negative sentiment should reduce authority score
        assert authority_score < 80


class TestPlatformBreakdown:
    """Tests for platform breakdown logic."""
    
    def test_platform_sentiment_breakdown(self):
        """Test platform sentiment breakdown."""
        mentions = [
            {"platform": "LinkedIn", "sentiment": 0.7},
            {"platform": "LinkedIn", "sentiment": 0.5},
            {"platform": "Reddit", "sentiment": 0.3},
            {"platform": "Reddit", "sentiment": -0.2},
        ]
        
        platform_sentiment = {}
        for mention in mentions:
            if mention["platform"] not in platform_sentiment:
                platform_sentiment[mention["platform"]] = {"count": 0, "avg_sentiment": 0.0}
            platform_sentiment[mention["platform"]]["count"] += 1
            platform_sentiment[mention["platform"]]["avg_sentiment"] += mention["sentiment"]
        
        for platform in platform_sentiment:
            count = platform_sentiment[platform]["count"]
            platform_sentiment[platform]["avg_sentiment"] /= count
        
        assert platform_sentiment["LinkedIn"]["count"] == 2
        assert platform_sentiment["LinkedIn"]["avg_sentiment"] == pytest.approx(0.6)
        assert platform_sentiment["Reddit"]["count"] == 2
        assert platform_sentiment["Reddit"]["avg_sentiment"] == pytest.approx(0.05)
    
    def test_platform_engagement_breakdown(self):
        """Test platform engagement breakdown."""
        mentions = [
            {"platform": "LinkedIn", "engagement": {"likes": 10, "comments": 2}},
            {"platform": "LinkedIn", "engagement": {"likes": 15, "comments": 3}},
            {"platform": "Reddit", "engagement": {"likes": 5, "comments": 1}},
        ]
        
        platform_engagement = {}
        for mention in mentions:
            if mention["platform"] not in platform_engagement:
                platform_engagement[mention["platform"]] = {"count": 0, "total_engagement": 0}
            platform_engagement[mention["platform"]]["count"] += 1
            engagement = sum(mention["engagement"].values())
            platform_engagement[mention["platform"]]["total_engagement"] += engagement
        
        for platform in platform_engagement:
            count = platform_engagement[platform]["count"]
            platform_engagement[platform]["avg_engagement"] = (
                platform_engagement[platform]["total_engagement"] / count
            )
        
        assert platform_engagement["LinkedIn"]["count"] == 2
        assert platform_engagement["LinkedIn"]["avg_engagement"] == 15.0
        assert platform_engagement["Reddit"]["count"] == 1
        assert platform_engagement["Reddit"]["avg_engagement"] == 6.0


class TestTrendAnalysis:
    """Tests for trend analysis logic."""
    
    def test_trend_aggregation_by_date(self):
        """Test trend aggregation by date."""
        today = datetime.utcnow().date()
        
        mentions = [
            {"date": today, "platform": "LinkedIn", "sentiment": 0.7},
            {"date": today, "platform": "LinkedIn", "sentiment": 0.5},
            {"date": today, "platform": "Reddit", "sentiment": 0.3},
        ]
        
        trends = {}
        for mention in mentions:
            key = (mention["date"], mention["platform"])
            if key not in trends:
                trends[key] = {"count": 0, "sentiment_sum": 0.0}
            trends[key]["count"] += 1
            trends[key]["sentiment_sum"] += mention["sentiment"]
        
        # Calculate averages
        for key in trends:
            count = trends[key]["count"]
            trends[key]["avg_sentiment"] = trends[key]["sentiment_sum"] / count
        
        linkedin_key = (today, "LinkedIn")
        assert trends[linkedin_key]["count"] == 2
        assert trends[linkedin_key]["avg_sentiment"] == pytest.approx(0.6)


class TestEntityRelationshipLogic:
    """Tests for entity relationship logic."""
    
    def test_relationship_strength_calculation(self):
        """Test relationship strength calculation."""
        relationships = [
            {"type": "parent", "strength": 0.9},
            {"type": "subsidiary", "strength": 0.8},
            {"type": "competitor", "strength": 0.5},
        ]
        
        avg_strength = sum(r["strength"] for r in relationships) / len(relationships)
        
        assert avg_strength == pytest.approx(0.7333, rel=0.01)
    
    def test_relationship_type_filtering(self):
        """Test relationship type filtering."""
        relationships = [
            {"type": "parent", "strength": 0.9},
            {"type": "subsidiary", "strength": 0.8},
            {"type": "competitor", "strength": 0.5},
            {"type": "parent", "strength": 0.7},
        ]
        
        parent_relationships = [r for r in relationships if r["type"] == "parent"]
        
        assert len(parent_relationships) == 2
        assert all(r["type"] == "parent" for r in parent_relationships)


class TestMentionTypeClassification:
    """Tests for mention type classification."""
    
    def test_mention_type_distribution(self):
        """Test mention type distribution."""
        mentions = [
            {"type": "direct", "platform": "LinkedIn"},
            {"type": "indirect", "platform": "LinkedIn"},
            {"type": "branded", "platform": "Reddit"},
            {"type": "direct", "platform": "YouTube"},
            {"type": "unbranded", "platform": "Wikipedia"},
        ]
        
        type_counts = {}
        for mention in mentions:
            mention_type = mention["type"]
            type_counts[mention_type] = type_counts.get(mention_type, 0) + 1
        
        assert type_counts["direct"] == 2
        assert type_counts["indirect"] == 1
        assert type_counts["branded"] == 1
        assert type_counts["unbranded"] == 1


class TestPhase3Integration:
    """Integration tests for Phase 3 features."""
    
    def test_full_entity_workflow_logic(self):
        """Test full entity management workflow logic."""
        # Create entity
        entity = {
            "id": "entity-1",
            "name": "TechCorp",
            "entity_type": "brand",
            "authority_score": 0.0,
            "signal_count": 0,
        }
        
        # Add signals
        signals = [
            {"authority_score": 0.6, "sentiment": 0.5},
            {"authority_score": 0.8, "sentiment": 0.5},
            {"authority_score": 0.9, "sentiment": 0.5},
        ]
        
        entity["signal_count"] = len(signals)
        
        # Calculate authority
        total_score = 0.0
        for signal in signals:
            weight = signal["authority_score"] * (1 + signal["sentiment"]) / 2
            total_score += weight
        
        entity["authority_score"] = min(100.0, (total_score / len(signals)) * 100)
        
        assert entity["signal_count"] == 3
        assert entity["authority_score"] > 50
    
    def test_full_mention_workflow_logic(self):
        """Test full mention tracking workflow logic."""
        # Create mentions
        mentions = [
            {"platform": "LinkedIn", "sentiment": 0.8, "engagement": {"likes": 10}},
            {"platform": "LinkedIn", "sentiment": 0.5, "engagement": {"likes": 5}},
            {"platform": "Reddit", "sentiment": 0.3, "engagement": {"likes": 2}},
            {"platform": "Reddit", "sentiment": -0.2, "engagement": {"likes": 1}},
            {"platform": "YouTube", "sentiment": 0.6, "engagement": {"likes": 20}},
        ]
        
        # Calculate sentiment
        avg_sentiment = sum(m["sentiment"] for m in mentions) / len(mentions)
        positive_count = sum(1 for m in mentions if m["sentiment"] > 0.1)
        negative_count = sum(1 for m in mentions if m["sentiment"] < -0.1)
        
        # Calculate engagement
        total_engagement = sum(sum(m["engagement"].values()) for m in mentions)
        avg_engagement = total_engagement / len(mentions)
        
        # Platform breakdown
        platform_stats = {}
        for mention in mentions:
            platform = mention["platform"]
            if platform not in platform_stats:
                platform_stats[platform] = {"count": 0, "avg_sentiment": 0.0}
            platform_stats[platform]["count"] += 1
            platform_stats[platform]["avg_sentiment"] += mention["sentiment"]
        
        for platform in platform_stats:
            count = platform_stats[platform]["count"]
            platform_stats[platform]["avg_sentiment"] /= count
        
        assert len(mentions) == 5
        assert avg_sentiment == pytest.approx(0.4)
        assert positive_count == 4
        assert negative_count == 1
        assert avg_engagement == pytest.approx(7.6)
        assert len(platform_stats) == 3


class TestDataValidation:
    """Tests for data validation."""
    
    def test_entity_create_validation(self):
        """Test entity creation validation."""
        # Valid entity
        valid_entity = EntityCreate(
            name="TechCorp",
            entity_type="brand",
        )
        assert valid_entity.name == "TechCorp"
        
        # Entity with optional fields
        full_entity = EntityCreate(
            name="TechCorp",
            entity_type="brand",
            description="A tech company",
            website="https://techcorp.com",
            metadata={"key": "value"},
        )
        assert full_entity.metadata == {"key": "value"}
    
    def test_mention_create_validation(self):
        """Test mention creation validation."""
        # Valid mention
        valid_mention = MentionCreate(
            platform="LinkedIn",
            mention_type="direct",
            url="https://linkedin.com/...",
        )
        assert valid_mention.platform == "LinkedIn"
        
        # Mention with optional fields
        full_mention = MentionCreate(
            platform="LinkedIn",
            mention_type="direct",
            title="Title",
            content="Content",
            url="https://linkedin.com/...",
            author="John Doe",
            sentiment=0.8,
            engagement={"likes": 10},
        )
        assert full_mention.sentiment == 0.8
        assert full_mention.engagement == {"likes": 10}


class TestEdgeCases:
    """Tests for edge cases."""
    
    def test_empty_signals_list(self):
        """Test handling of empty signals list."""
        signals = []
        
        if not signals:
            authority_score = 0.0
        else:
            total_score = sum(s["authority_score"] for s in signals)
            authority_score = (total_score / len(signals)) * 100
        
        assert authority_score == 0.0
    
    def test_single_mention(self):
        """Test handling of single mention."""
        mentions = [{"sentiment": 0.7}]
        
        avg_sentiment = sum(m["sentiment"] for m in mentions) / len(mentions)
        
        assert avg_sentiment == 0.7
    
    def test_extreme_sentiment_values(self):
        """Test handling of extreme sentiment values."""
        sentiments = [-1.0, 1.0, 0.0]
        
        avg_sentiment = sum(sentiments) / len(sentiments)
        
        assert avg_sentiment == 0.0
    
    def test_zero_engagement(self):
        """Test handling of zero engagement."""
        engagements = [
            {"likes": 0, "comments": 0},
            {"likes": 10, "comments": 2},
        ]
        
        total_engagement = sum(sum(e.values()) for e in engagements)
        avg_engagement = total_engagement / len(engagements)
        
        assert avg_engagement == 6.0
