"""Tests for database models."""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.base import Base
from app.models import (
    User,
    SEOGoal,
    AIAgent,
    ExecutionLog,
    RankingRecord,
    Backlink,
    Content,
    Competitor,
    BrandMention,
    AnalyticsMetric,
)


class TestUserModel:
    """Tests for User model."""

    def test_create_user(self, db_session):
        """Test creating a user."""
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
            first_name="John",
            last_name="Doe",
            company_name="Test Corp",
            role="admin",
            subscription_tier="professional",
            is_active=True,
            preferences={"theme": "dark"},
        )
        db_session.add(user)
        db_session.commit()

        retrieved_user = db_session.query(User).filter_by(email="test@example.com").first()
        assert retrieved_user is not None
        assert retrieved_user.first_name == "John"
        assert retrieved_user.company_name == "Test Corp"

    def test_user_email_unique(self, db_session):
        """Test that user email is unique."""
        user1 = User(
            email="duplicate@example.com",
            password_hash="hash1",
        )
        user2 = User(
            email="duplicate@example.com",
            password_hash="hash2",
        )
        db_session.add(user1)
        db_session.commit()

        db_session.add(user2)
        with pytest.raises(Exception):  # IntegrityError
            db_session.commit()

    def test_user_defaults(self, db_session):
        """Test user default values."""
        user = User(
            email="defaults@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.commit()

        retrieved_user = db_session.query(User).filter_by(email="defaults@example.com").first()
        assert retrieved_user.role == "analyst"
        assert retrieved_user.subscription_tier == "starter"
        assert retrieved_user.is_active is True
        assert retrieved_user.preferences == {}


class TestSEOGoalModel:
    """Tests for SEOGoal model."""

    def test_create_seo_goal(self, db_session):
        """Test creating an SEO goal."""
        user = User(email="user@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()

        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
            description="Test description",
            target_keywords=["keyword1", "keyword2"],
            target_locations=["US", "UK"],
            desired_ranking_positions=["1", "2", "3"],
            optimization_dimensions=["GSO", "NLP"],
            status="active",
            target_website_url="https://example.com",
        )
        db_session.add(goal)
        db_session.commit()

        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Test Goal").first()
        assert retrieved_goal is not None
        assert retrieved_goal.user_id == user.id
        assert len(retrieved_goal.target_keywords) == 2

    def test_seo_goal_user_relationship(self, db_session):
        """Test SEOGoal to User relationship."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(user)
        db_session.add(goal)
        db_session.commit()

        retrieved_user = db_session.query(User).filter_by(email="user@example.com").first()
        assert len(retrieved_user.seo_goals) == 1
        assert retrieved_user.seo_goals[0].name == "Test Goal"


class TestAIAgentModel:
    """Tests for AIAgent model."""

    def test_create_ai_agent(self, db_session):
        """Test creating an AI agent."""
        agent = AIAgent(
            agent_type="GSO",
            status="idle",
            performance_metrics={"tasks_completed": 0},
            configuration={"model": "default"},
        )
        db_session.add(agent)
        db_session.commit()

        retrieved_agent = db_session.query(AIAgent).filter_by(agent_type="GSO").first()
        assert retrieved_agent is not None
        assert retrieved_agent.status == "idle"

    def test_create_all_agent_types(self, db_session):
        """Test creating agents for all optimization dimensions."""
        agent_types = ["GSO", "ASO", "NLP", "LLM", "AEO", "GEO", "SXO", "LEO", "AIO", "Quantum"]
        agents = [
            AIAgent(agent_type=agent_type, status="idle")
            for agent_type in agent_types
        ]
        db_session.add_all(agents)
        db_session.commit()

        all_agents = db_session.query(AIAgent).all()
        assert len(all_agents) == 10
        agent_types_in_db = {agent.agent_type for agent in all_agents}
        assert agent_types_in_db == set(agent_types)


class TestExecutionLogModel:
    """Tests for ExecutionLog model."""

    def test_create_execution_log(self, db_session):
        """Test creating an execution log."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")
        agent = AIAgent(agent_type="GSO", status="idle")

        db_session.add_all([user, goal, agent])
        db_session.flush()

        log = ExecutionLog(
            agent_id=agent.id,
            goal_id=goal.id,
            task_type="keyword_research",
            status="completed",
            start_time=datetime.utcnow() - timedelta(hours=1),
            end_time=datetime.utcnow(),
            actions_taken=["action1", "action2"],
            results={"keywords_found": 10},
        )
        db_session.add(log)
        db_session.commit()

        retrieved_log = db_session.query(ExecutionLog).filter_by(task_type="keyword_research").first()
        assert retrieved_log is not None
        assert retrieved_log.status == "completed"
        assert len(retrieved_log.actions_taken) == 2


class TestRankingRecordModel:
    """Tests for RankingRecord model."""

    def test_create_ranking_record(self, db_session):
        """Test creating a ranking record."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")

        db_session.add_all([user, goal])
        db_session.flush()

        ranking = RankingRecord(
            goal_id=goal.id,
            keyword="test keyword",
            location="US",
            search_engine="google",
            ranking_position=5,
            search_volume=1000,
            keyword_difficulty=45.5,
            recorded_at=datetime.utcnow(),
            url_ranking="https://example.com",
            traffic_estimate=100,
        )
        db_session.add(ranking)
        db_session.commit()

        retrieved_ranking = db_session.query(RankingRecord).filter_by(keyword="test keyword").first()
        assert retrieved_ranking is not None
        assert retrieved_ranking.ranking_position == 5
        assert retrieved_ranking.search_volume == 1000


class TestBacklinkModel:
    """Tests for Backlink model."""

    def test_create_backlink(self, db_session):
        """Test creating a backlink."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")

        db_session.add_all([user, goal])
        db_session.flush()

        backlink = Backlink(
            goal_id=goal.id,
            source_url="https://source.com",
            target_url="https://target.com",
            anchor_text="test link",
            domain_authority=65.0,
            page_authority=58.0,
            link_type="dofollow",
            status="active",
            discovered_at=datetime.utcnow(),
            quality_score=85.0,
        )
        db_session.add(backlink)
        db_session.commit()

        retrieved_backlink = db_session.query(Backlink).filter_by(source_url="https://source.com").first()
        assert retrieved_backlink is not None
        assert retrieved_backlink.status == "active"
        assert retrieved_backlink.quality_score == 85.0


class TestContentModel:
    """Tests for Content model."""

    def test_create_content(self, db_session):
        """Test creating content."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")

        db_session.add_all([user, goal])
        db_session.flush()

        content = Content(
            goal_id=goal.id,
            title="Test Article",
            content="<h1>Test</h1><p>Content</p>",
            content_type="blog_post",
            target_keywords=["keyword1", "keyword2"],
            status="published",
            seo_score=88.5,
            performance_metrics={"views": 1000},
            published_at=datetime.utcnow(),
        )
        db_session.add(content)
        db_session.commit()

        retrieved_content = db_session.query(Content).filter_by(title="Test Article").first()
        assert retrieved_content is not None
        assert retrieved_content.status == "published"
        assert retrieved_content.seo_score == 88.5


class TestCompetitorModel:
    """Tests for Competitor model."""

    def test_create_competitor(self, db_session):
        """Test creating a competitor."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")

        db_session.add_all([user, goal])
        db_session.flush()

        competitor = Competitor(
            goal_id=goal.id,
            domain="competitor.com",
            keywords_ranking=[{"keyword": "test", "position": 1}],
            backlink_count=100,
            estimated_traffic=5000,
            content_strategy={"blog_posts": 50},
            last_analyzed_at=datetime.utcnow(),
            analysis_frequency="daily",
        )
        db_session.add(competitor)
        db_session.commit()

        retrieved_competitor = db_session.query(Competitor).filter_by(domain="competitor.com").first()
        assert retrieved_competitor is not None
        assert retrieved_competitor.backlink_count == 100


class TestBrandMentionModel:
    """Tests for BrandMention model."""

    def test_create_brand_mention(self, db_session):
        """Test creating a brand mention."""
        user = User(email="user@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()

        mention = BrandMention(
            user_id=user.id,
            mention_text="Great company",
            source_url="https://blog.com/article",
            source_type="blog",
            sentiment="positive",
            has_link=True,
            discovered_at=datetime.utcnow(),
            status="new",
        )
        db_session.add(mention)
        db_session.commit()

        retrieved_mention = db_session.query(BrandMention).filter_by(sentiment="positive").first()
        assert retrieved_mention is not None
        assert retrieved_mention.has_link is True


class TestAnalyticsMetricModel:
    """Tests for AnalyticsMetric model."""

    def test_create_analytics_metric(self, db_session):
        """Test creating an analytics metric."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")

        db_session.add_all([user, goal])
        db_session.flush()

        metric = AnalyticsMetric(
            goal_id=goal.id,
            metric_type="organic_traffic",
            metric_value=1000.0,
            recorded_at=datetime.utcnow(),
            dimension="all",
            comparison_value=900.0,
        )
        db_session.add(metric)
        db_session.commit()

        retrieved_metric = db_session.query(AnalyticsMetric).filter_by(metric_type="organic_traffic").first()
        assert retrieved_metric is not None
        assert retrieved_metric.metric_value == 1000.0


class TestModelRelationships:
    """Tests for model relationships."""

    def test_cascade_delete_user(self, db_session):
        """Test that deleting a user cascades to related entities."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")
        mention = BrandMention(user_id=user.id, mention_text="Test", source_url="https://test.com")

        db_session.add_all([user, goal, mention])
        db_session.commit()

        user_id = user.id
        db_session.delete(user)
        db_session.commit()

        # Verify user is deleted
        deleted_user = db_session.query(User).filter_by(id=user_id).first()
        assert deleted_user is None

        # Verify related entities are deleted
        deleted_goal = db_session.query(SEOGoal).filter_by(user_id=user_id).first()
        assert deleted_goal is None

        deleted_mention = db_session.query(BrandMention).filter_by(user_id=user_id).first()
        assert deleted_mention is None

    def test_cascade_delete_goal(self, db_session):
        """Test that deleting a goal cascades to related entities."""
        user = User(email="user@example.com", password_hash="hash")
        goal = SEOGoal(user_id=user.id, name="Test Goal")
        ranking = RankingRecord(goal_id=goal.id, keyword="test", location="US")
        backlink = Backlink(goal_id=goal.id, source_url="https://source.com", target_url="https://target.com")

        db_session.add_all([user, goal, ranking, backlink])
        db_session.commit()

        goal_id = goal.id
        db_session.delete(goal)
        db_session.commit()

        # Verify goal is deleted
        deleted_goal = db_session.query(SEOGoal).filter_by(id=goal_id).first()
        assert deleted_goal is None

        # Verify related entities are deleted
        deleted_ranking = db_session.query(RankingRecord).filter_by(goal_id=goal_id).first()
        assert deleted_ranking is None

        deleted_backlink = db_session.query(Backlink).filter_by(goal_id=goal_id).first()
        assert deleted_backlink is None


class TestModelTimestamps:
    """Tests for model timestamps."""

    def test_created_at_timestamp(self, db_session):
        """Test that created_at is set automatically."""
        user = User(email="user@example.com", password_hash="hash")
        db_session.add(user)
        db_session.commit()

        assert user.created_at is not None
        assert isinstance(user.created_at, datetime)

    def test_updated_at_timestamp(self, db_session):
        """Test that updated_at is set automatically."""
        user = User(email="user@example.com", password_hash="hash")
        db_session.add(user)
        db_session.commit()

        original_updated_at = user.updated_at
        assert original_updated_at is not None

        # Update the user
        user.first_name = "Updated"
        db_session.commit()

        # updated_at should be updated (or at least not earlier)
        assert user.updated_at >= original_updated_at
