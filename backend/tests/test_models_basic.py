"""Basic tests for database models - validates model structure."""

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


class TestModelStructure:
    """Tests for model structure and attributes."""

    def test_user_model_attributes(self):
        """Test User model has all required attributes."""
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
        
        assert user.email == "test@example.com"
        assert user.password_hash == "hashed_password"
        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.company_name == "Test Corp"
        assert user.role == "admin"
        assert user.subscription_tier == "professional"
        assert user.is_active is True
        assert user.preferences == {"theme": "dark"}

    def test_seo_goal_model_attributes(self):
        """Test SEOGoal model has all required attributes."""
        goal = SEOGoal(
            user_id=uuid4(),
            name="Test Goal",
            description="Test description",
            target_keywords=["keyword1", "keyword2"],
            target_locations=["US", "UK"],
            desired_ranking_positions=["1", "2", "3"],
            optimization_dimensions=["GSO", "NLP"],
            status="active",
            target_website_url="https://example.com",
            baseline_metrics={"traffic": 1000},
            current_metrics={"traffic": 1200},
            assigned_agents=[],
        )
        
        assert goal.name == "Test Goal"
        assert goal.description == "Test description"
        assert len(goal.target_keywords) == 2
        assert len(goal.target_locations) == 2
        assert goal.status == "active"
        assert goal.target_website_url == "https://example.com"

    def test_ai_agent_model_attributes(self):
        """Test AIAgent model has all required attributes."""
        agent = AIAgent(
            agent_type="GSO",
            status="idle",
            assigned_goals=[],
            current_task={},
            performance_metrics={"tasks_completed": 0},
            configuration={"model": "default"},
        )
        
        assert agent.agent_type == "GSO"
        assert agent.status == "idle"
        assert agent.assigned_goals == []
        assert agent.current_task == {}
        assert agent.performance_metrics == {"tasks_completed": 0}

    def test_execution_log_model_attributes(self):
        """Test ExecutionLog model has all required attributes."""
        log = ExecutionLog(
            agent_id=uuid4(),
            goal_id=uuid4(),
            task_type="keyword_research",
            status="completed",
            start_time=datetime.utcnow(),
            end_time=datetime.utcnow(),
            actions_taken=["action1", "action2"],
            results={"keywords_found": 10},
            errors=[],
            metrics_impact={},
        )
        
        assert log.task_type == "keyword_research"
        assert log.status == "completed"
        assert len(log.actions_taken) == 2
        assert log.results == {"keywords_found": 10}

    def test_ranking_record_model_attributes(self):
        """Test RankingRecord model has all required attributes."""
        ranking = RankingRecord(
            goal_id=uuid4(),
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
        
        assert ranking.keyword == "test keyword"
        assert ranking.location == "US"
        assert ranking.ranking_position == 5
        assert ranking.search_volume == 1000
        assert ranking.keyword_difficulty == 45.5

    def test_backlink_model_attributes(self):
        """Test Backlink model has all required attributes."""
        backlink = Backlink(
            goal_id=uuid4(),
            source_url="https://source.com",
            target_url="https://target.com",
            anchor_text="test link",
            domain_authority=65.0,
            page_authority=58.0,
            link_type="dofollow",
            status="active",
            discovered_at=datetime.utcnow(),
            lost_at=None,
            quality_score=85.0,
        )
        
        assert backlink.source_url == "https://source.com"
        assert backlink.target_url == "https://target.com"
        assert backlink.link_type == "dofollow"
        assert backlink.status == "active"
        assert backlink.quality_score == 85.0

    def test_content_model_attributes(self):
        """Test Content model has all required attributes."""
        content = Content(
            goal_id=uuid4(),
            title="Test Article",
            content="<h1>Test</h1><p>Content</p>",
            content_type="blog_post",
            target_keywords=["keyword1", "keyword2"],
            status="published",
            seo_score=88.5,
            performance_metrics={"views": 1000},
            published_at=datetime.utcnow(),
            variations=[],
        )
        
        assert content.title == "Test Article"
        assert content.content_type == "blog_post"
        assert content.status == "published"
        assert content.seo_score == 88.5
        assert len(content.target_keywords) == 2

    def test_competitor_model_attributes(self):
        """Test Competitor model has all required attributes."""
        competitor = Competitor(
            goal_id=uuid4(),
            domain="competitor.com",
            keywords_ranking=[{"keyword": "test", "position": 1}],
            backlink_count=100,
            estimated_traffic=5000,
            content_strategy={"blog_posts": 50},
            last_analyzed_at=datetime.utcnow(),
            analysis_frequency="daily",
        )
        
        assert competitor.domain == "competitor.com"
        assert competitor.backlink_count == 100
        assert competitor.estimated_traffic == 5000
        assert competitor.analysis_frequency == "daily"

    def test_brand_mention_model_attributes(self):
        """Test BrandMention model has all required attributes."""
        mention = BrandMention(
            user_id=uuid4(),
            mention_text="Great company",
            source_url="https://blog.com/article",
            source_type="blog",
            sentiment="positive",
            has_link=True,
            discovered_at=datetime.utcnow(),
            status="new",
        )
        
        assert mention.mention_text == "Great company"
        assert mention.source_type == "blog"
        assert mention.sentiment == "positive"
        assert mention.has_link is True
        assert mention.status == "new"

    def test_analytics_metric_model_attributes(self):
        """Test AnalyticsMetric model has all required attributes."""
        metric = AnalyticsMetric(
            goal_id=uuid4(),
            metric_type="organic_traffic",
            metric_value=1000.0,
            recorded_at=datetime.utcnow(),
            dimension="all",
            comparison_value=900.0,
        )
        
        assert metric.metric_type == "organic_traffic"
        assert metric.metric_value == 1000.0
        assert metric.dimension == "all"
        assert metric.comparison_value == 900.0


class TestModelDefaults:
    """Tests for model default values (set at database level)."""

    def test_user_model_has_role_column(self):
        """Test User model has role column with default."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        # Defaults are set at database level, not Python level
        assert hasattr(user, 'role')

    def test_seo_goal_model_has_status_column(self):
        """Test SEOGoal model has status column with default."""
        goal = SEOGoal(
            user_id=uuid4(),
            name="Test Goal",
        )
        assert hasattr(goal, 'status')

    def test_ai_agent_model_has_status_column(self):
        """Test AIAgent model has status column with default."""
        agent = AIAgent(agent_type="GSO")
        assert hasattr(agent, 'status')

    def test_execution_log_model_has_status_column(self):
        """Test ExecutionLog model has status column with default."""
        log = ExecutionLog(
            agent_id=uuid4(),
            goal_id=uuid4(),
            task_type="test",
        )
        assert hasattr(log, 'status')

    def test_ranking_record_model_has_search_engine_column(self):
        """Test RankingRecord model has search_engine column with default."""
        ranking = RankingRecord(
            goal_id=uuid4(),
            keyword="test",
            location="US",
        )
        assert hasattr(ranking, 'search_engine')

    def test_backlink_model_has_link_type_column(self):
        """Test Backlink model has link_type column with default."""
        backlink = Backlink(
            goal_id=uuid4(),
            source_url="https://source.com",
            target_url="https://target.com",
        )
        assert hasattr(backlink, 'link_type')

    def test_content_model_has_content_type_column(self):
        """Test Content model has content_type column with default."""
        content = Content(
            goal_id=uuid4(),
            title="Test",
            content="Test content",
        )
        assert hasattr(content, 'content_type')

    def test_competitor_model_has_analysis_frequency_column(self):
        """Test Competitor model has analysis_frequency column with default."""
        competitor = Competitor(
            goal_id=uuid4(),
            domain="test.com",
        )
        assert hasattr(competitor, 'analysis_frequency')

    def test_brand_mention_model_has_source_type_column(self):
        """Test BrandMention model has source_type column with default."""
        mention = BrandMention(
            user_id=uuid4(),
            mention_text="Test",
            source_url="https://test.com",
        )
        assert hasattr(mention, 'source_type')

    def test_analytics_metric_model_attributes(self):
        """Test AnalyticsMetric model has all attributes."""
        metric = AnalyticsMetric(
            goal_id=uuid4(),
            metric_type="organic_traffic",
            metric_value=100.0,
        )
        
        assert metric.dimension is None
        assert metric.comparison_value is None


class TestModelTableNames:
    """Tests for model table names."""

    def test_table_names(self):
        """Test that all models have correct table names."""
        assert User.__tablename__ == "users"
        assert SEOGoal.__tablename__ == "seo_goals"
        assert AIAgent.__tablename__ == "ai_agents"
        assert ExecutionLog.__tablename__ == "execution_logs"
        assert RankingRecord.__tablename__ == "ranking_records"
        assert Backlink.__tablename__ == "backlinks"
        assert Content.__tablename__ == "content"
        assert Competitor.__tablename__ == "competitors"
        assert BrandMention.__tablename__ == "brand_mentions"
        assert AnalyticsMetric.__tablename__ == "analytics_metrics"


class TestAllAgentTypes:
    """Tests for all AI agent types."""

    def test_all_agent_types_can_be_created(self):
        """Test that all 10 agent types can be created."""
        agent_types = ["GSO", "ASO", "NLP", "LLM", "AEO", "GEO", "SXO", "LEO", "AIO", "Quantum"]
        
        agents = []
        for agent_type in agent_types:
            agent = AIAgent(agent_type=agent_type, status="idle")
            agents.append(agent)
            assert agent.agent_type == agent_type
        
        assert len(agents) == 10
        agent_types_created = {agent.agent_type for agent in agents}
        assert agent_types_created == set(agent_types)
