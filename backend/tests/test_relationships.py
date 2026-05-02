"""Tests for model relationships - validates relationship loading and cascading."""

import pytest
from datetime import datetime
from uuid import uuid4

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


class TestUserRelationships:
    """Tests for User model relationships."""

    def test_user_has_many_seo_goals(self, db_session):
        """Test that a user can have multiple SEO goals."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        goal1 = SEOGoal(user_id=user.id, name="Goal 1")
        goal2 = SEOGoal(user_id=user.id, name="Goal 2")
        goal3 = SEOGoal(user_id=user.id, name="Goal 3")
        
        db_session.add_all([goal1, goal2, goal3])
        db_session.commit()
        
        retrieved_user = db_session.query(User).filter_by(email="test@example.com").first()
        assert len(retrieved_user.seo_goals) == 3
        assert all(goal.user_id == user.id for goal in retrieved_user.seo_goals)

    def test_user_has_many_brand_mentions(self, db_session):
        """Test that a user can have multiple brand mentions."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        mention1 = BrandMention(
            user_id=user.id,
            mention_text="Mention 1",
            source_url="https://source1.com",
        )
        mention2 = BrandMention(
            user_id=user.id,
            mention_text="Mention 2",
            source_url="https://source2.com",
        )
        
        db_session.add_all([mention1, mention2])
        db_session.commit()
        
        retrieved_user = db_session.query(User).filter_by(email="test@example.com").first()
        assert len(retrieved_user.brand_mentions) == 2
        assert all(mention.user_id == user.id for mention in retrieved_user.brand_mentions)

    def test_user_cascade_delete_deletes_goals(self, db_session):
        """Test that deleting a user cascades to delete their goals."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.commit()
        
        goal_id = goal.id
        
        db_session.delete(user)
        db_session.commit()
        
        deleted_goal = db_session.query(SEOGoal).filter_by(id=goal_id).first()
        assert deleted_goal is None

    def test_user_cascade_delete_deletes_mentions(self, db_session):
        """Test that deleting a user cascades to delete their brand mentions."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        mention = BrandMention(
            user_id=user.id,
            mention_text="Mention",
            source_url="https://source.com",
        )
        db_session.add(mention)
        db_session.commit()
        
        mention_id = mention.id
        
        db_session.delete(user)
        db_session.commit()
        
        deleted_mention = db_session.query(BrandMention).filter_by(id=mention_id).first()
        assert deleted_mention is None


class TestSEOGoalRelationships:
    """Tests for SEOGoal model relationships."""

    def test_seo_goal_has_many_ranking_records(self, db_session):
        """Test that a goal can have multiple ranking records."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        ranking1 = RankingRecord(goal_id=goal.id, keyword="keyword1", location="US")
        ranking2 = RankingRecord(goal_id=goal.id, keyword="keyword2", location="UK")
        ranking3 = RankingRecord(goal_id=goal.id, keyword="keyword3", location="CA")
        
        db_session.add_all([ranking1, ranking2, ranking3])
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Goal 1").first()
        assert len(retrieved_goal.ranking_records) == 3

    def test_seo_goal_has_many_backlinks(self, db_session):
        """Test that a goal can have multiple backlinks."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        backlink1 = Backlink(
            goal_id=goal.id,
            source_url="https://source1.com",
            target_url="https://target.com",
        )
        backlink2 = Backlink(
            goal_id=goal.id,
            source_url="https://source2.com",
            target_url="https://target.com",
        )
        
        db_session.add_all([backlink1, backlink2])
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Goal 1").first()
        assert len(retrieved_goal.backlinks) == 2

    def test_seo_goal_has_many_content(self, db_session):
        """Test that a goal can have multiple content pieces."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        content1 = Content(goal_id=goal.id, title="Article 1", content="Content 1")
        content2 = Content(goal_id=goal.id, title="Article 2", content="Content 2")
        
        db_session.add_all([content1, content2])
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Goal 1").first()
        assert len(retrieved_goal.content) == 2

    def test_seo_goal_has_many_competitors(self, db_session):
        """Test that a goal can have multiple competitors."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        competitor1 = Competitor(goal_id=goal.id, domain="competitor1.com")
        competitor2 = Competitor(goal_id=goal.id, domain="competitor2.com")
        
        db_session.add_all([competitor1, competitor2])
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Goal 1").first()
        assert len(retrieved_goal.competitors) == 2

    def test_seo_goal_has_many_analytics_metrics(self, db_session):
        """Test that a goal can have multiple analytics metrics."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        metric1 = AnalyticsMetric(
            goal_id=goal.id,
            metric_type="organic_traffic",
            metric_value=100.0,
        )
        metric2 = AnalyticsMetric(
            goal_id=goal.id,
            metric_type="avg_ranking",
            metric_value=5.0,
        )
        
        db_session.add_all([metric1, metric2])
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Goal 1").first()
        assert len(retrieved_goal.analytics_metrics) == 2

    def test_seo_goal_has_many_execution_logs(self, db_session):
        """Test that a goal can have multiple execution logs."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        agent = AIAgent(agent_type="GSO", status="idle")
        db_session.add(agent)
        db_session.flush()
        
        log1 = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task1")
        log2 = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task2")
        
        db_session.add_all([log1, log2])
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Goal 1").first()
        assert len(retrieved_goal.execution_logs) == 2

    def test_seo_goal_cascade_delete_deletes_all_related_data(self, db_session):
        """Test that deleting a goal cascades to delete all related data."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        ranking = RankingRecord(goal_id=goal.id, keyword="keyword", location="US")
        backlink = Backlink(
            goal_id=goal.id,
            source_url="https://source.com",
            target_url="https://target.com",
        )
        content = Content(goal_id=goal.id, title="Article", content="Content")
        competitor = Competitor(goal_id=goal.id, domain="competitor.com")
        metric = AnalyticsMetric(
            goal_id=goal.id,
            metric_type="organic_traffic",
            metric_value=100.0,
        )
        
        db_session.add_all([ranking, backlink, content, competitor, metric])
        db_session.commit()
        
        goal_id = goal.id
        ranking_id = ranking.id
        backlink_id = backlink.id
        content_id = content.id
        competitor_id = competitor.id
        metric_id = metric.id
        
        db_session.delete(goal)
        db_session.commit()
        
        assert db_session.query(SEOGoal).filter_by(id=goal_id).first() is None
        assert db_session.query(RankingRecord).filter_by(id=ranking_id).first() is None
        assert db_session.query(Backlink).filter_by(id=backlink_id).first() is None
        assert db_session.query(Content).filter_by(id=content_id).first() is None
        assert db_session.query(Competitor).filter_by(id=competitor_id).first() is None
        assert db_session.query(AnalyticsMetric).filter_by(id=metric_id).first() is None


class TestAIAgentRelationships:
    """Tests for AIAgent model relationships."""

    def test_ai_agent_has_many_execution_logs(self, db_session):
        """Test that an agent can have multiple execution logs."""
        agent = AIAgent(agent_type="GSO", status="idle")
        db_session.add(agent)
        db_session.flush()
        
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        log1 = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task1")
        log2 = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task2")
        log3 = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task3")
        
        db_session.add_all([log1, log2, log3])
        db_session.commit()
        
        retrieved_agent = db_session.query(AIAgent).filter_by(agent_type="GSO").first()
        assert len(retrieved_agent.execution_logs) == 3

    def test_ai_agent_cascade_delete_deletes_execution_logs(self, db_session):
        """Test that deleting an agent cascades to delete its execution logs."""
        agent = AIAgent(agent_type="GSO", status="idle")
        db_session.add(agent)
        db_session.flush()
        
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        log = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task1")
        db_session.add(log)
        db_session.commit()
        
        log_id = log.id
        
        db_session.delete(agent)
        db_session.commit()
        
        deleted_log = db_session.query(ExecutionLog).filter_by(id=log_id).first()
        assert deleted_log is None


class TestExecutionLogRelationships:
    """Tests for ExecutionLog model relationships."""

    def test_execution_log_references_agent(self, db_session):
        """Test that execution log can reference an agent."""
        agent = AIAgent(agent_type="GSO", status="idle")
        db_session.add(agent)
        db_session.flush()
        
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        log = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task1")
        db_session.add(log)
        db_session.commit()
        
        retrieved_log = db_session.query(ExecutionLog).first()
        assert retrieved_log.agent_id == agent.id
        assert retrieved_log.agent.agent_type == "GSO"

    def test_execution_log_references_goal(self, db_session):
        """Test that execution log can reference a goal."""
        agent = AIAgent(agent_type="GSO", status="idle")
        db_session.add(agent)
        db_session.flush()
        
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        log = ExecutionLog(agent_id=agent.id, goal_id=goal.id, task_type="task1")
        db_session.add(log)
        db_session.commit()
        
        retrieved_log = db_session.query(ExecutionLog).first()
        assert retrieved_log.goal_id == goal.id
        assert retrieved_log.seo_goal.name == "Goal 1"


class TestRankingRecordRelationships:
    """Tests for RankingRecord model relationships."""

    def test_ranking_record_references_goal(self, db_session):
        """Test that ranking record references a goal."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        ranking = RankingRecord(goal_id=goal.id, keyword="keyword", location="US")
        db_session.add(ranking)
        db_session.commit()
        
        retrieved_ranking = db_session.query(RankingRecord).first()
        assert retrieved_ranking.goal_id == goal.id
        assert retrieved_ranking.seo_goal.name == "Goal 1"


class TestBacklinkRelationships:
    """Tests for Backlink model relationships."""

    def test_backlink_references_goal(self, db_session):
        """Test that backlink references a goal."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        backlink = Backlink(
            goal_id=goal.id,
            source_url="https://source.com",
            target_url="https://target.com",
        )
        db_session.add(backlink)
        db_session.commit()
        
        retrieved_backlink = db_session.query(Backlink).first()
        assert retrieved_backlink.goal_id == goal.id
        assert retrieved_backlink.seo_goal.name == "Goal 1"


class TestContentRelationships:
    """Tests for Content model relationships."""

    def test_content_references_goal(self, db_session):
        """Test that content references a goal."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        content = Content(goal_id=goal.id, title="Article", content="Content")
        db_session.add(content)
        db_session.commit()
        
        retrieved_content = db_session.query(Content).first()
        assert retrieved_content.goal_id == goal.id
        assert retrieved_content.seo_goal.name == "Goal 1"


class TestCompetitorRelationships:
    """Tests for Competitor model relationships."""

    def test_competitor_references_goal(self, db_session):
        """Test that competitor references a goal."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        competitor = Competitor(goal_id=goal.id, domain="competitor.com")
        db_session.add(competitor)
        db_session.commit()
        
        retrieved_competitor = db_session.query(Competitor).first()
        assert retrieved_competitor.goal_id == goal.id
        assert retrieved_competitor.seo_goal.name == "Goal 1"


class TestBrandMentionRelationships:
    """Tests for BrandMention model relationships."""

    def test_brand_mention_references_user(self, db_session):
        """Test that brand mention references a user."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        mention = BrandMention(
            user_id=user.id,
            mention_text="Mention",
            source_url="https://source.com",
        )
        db_session.add(mention)
        db_session.commit()
        
        retrieved_mention = db_session.query(BrandMention).first()
        assert retrieved_mention.user_id == user.id
        assert retrieved_mention.user.email == "test@example.com"


class TestAnalyticsMetricRelationships:
    """Tests for AnalyticsMetric model relationships."""

    def test_analytics_metric_references_goal(self, db_session):
        """Test that analytics metric references a goal."""
        user = User(email="test@example.com", password_hash="hash")
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(user_id=user.id, name="Goal 1")
        db_session.add(goal)
        db_session.flush()
        
        metric = AnalyticsMetric(
            goal_id=goal.id,
            metric_type="organic_traffic",
            metric_value=100.0,
        )
        db_session.add(metric)
        db_session.commit()
        
        retrieved_metric = db_session.query(AnalyticsMetric).first()
        assert retrieved_metric.goal_id == goal.id
        assert retrieved_metric.seo_goal.name == "Goal 1"
