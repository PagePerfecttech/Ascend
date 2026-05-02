"""Tests for database migrations - validates migration functionality."""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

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


class TestMigrationStructure:
    """Tests for migration structure and table creation."""

    def test_all_tables_exist(self, db_engine):
        """Test that all 10 tables are created by migration."""
        inspector = inspect(db_engine)
        tables = inspector.get_table_names()
        
        expected_tables = [
            'users',
            'ai_agents',
            'seo_goals',
            'execution_logs',
            'ranking_records',
            'backlinks',
            'content',
            'competitors',
            'brand_mentions',
            'analytics_metrics',
        ]
        
        for table in expected_tables:
            assert table in tables, f"Table {table} not found in database"

    def test_users_table_structure(self, db_engine):
        """Test users table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('users')}
        
        required_columns = {
            'id', 'email', 'password_hash', 'first_name', 'last_name',
            'company_name', 'role', 'subscription_tier', 'is_active',
            'preferences', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in users table"

    def test_seo_goals_table_structure(self, db_engine):
        """Test seo_goals table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('seo_goals')}
        
        required_columns = {
            'id', 'user_id', 'name', 'description', 'target_keywords',
            'target_locations', 'desired_ranking_positions', 'optimization_dimensions',
            'status', 'target_website_url', 'baseline_metrics', 'current_metrics',
            'assigned_agents', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in seo_goals table"

    def test_ai_agents_table_structure(self, db_engine):
        """Test ai_agents table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('ai_agents')}
        
        required_columns = {
            'id', 'agent_type', 'status', 'assigned_goals', 'current_task',
            'performance_metrics', 'configuration', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in ai_agents table"

    def test_execution_logs_table_structure(self, db_engine):
        """Test execution_logs table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('execution_logs')}
        
        required_columns = {
            'id', 'agent_id', 'goal_id', 'task_type', 'status', 'start_time',
            'end_time', 'actions_taken', 'results', 'errors', 'metrics_impact',
            'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in execution_logs table"

    def test_ranking_records_table_structure(self, db_engine):
        """Test ranking_records table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('ranking_records')}
        
        required_columns = {
            'id', 'goal_id', 'keyword', 'location', 'search_engine',
            'ranking_position', 'search_volume', 'keyword_difficulty',
            'recorded_at', 'url_ranking', 'traffic_estimate', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in ranking_records table"

    def test_backlinks_table_structure(self, db_engine):
        """Test backlinks table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('backlinks')}
        
        required_columns = {
            'id', 'goal_id', 'source_url', 'target_url', 'anchor_text',
            'domain_authority', 'page_authority', 'link_type', 'status',
            'discovered_at', 'lost_at', 'quality_score', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in backlinks table"

    def test_content_table_structure(self, db_engine):
        """Test content table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('content')}
        
        required_columns = {
            'id', 'goal_id', 'title', 'content', 'content_type', 'target_keywords',
            'status', 'seo_score', 'performance_metrics', 'published_at', 'variations',
            'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in content table"

    def test_competitors_table_structure(self, db_engine):
        """Test competitors table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('competitors')}
        
        required_columns = {
            'id', 'goal_id', 'domain', 'keywords_ranking', 'backlink_count',
            'estimated_traffic', 'content_strategy', 'last_analyzed_at',
            'analysis_frequency', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in competitors table"

    def test_brand_mentions_table_structure(self, db_engine):
        """Test brand_mentions table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('brand_mentions')}
        
        required_columns = {
            'id', 'user_id', 'mention_text', 'source_url', 'source_type',
            'sentiment', 'has_link', 'discovered_at', 'status', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in brand_mentions table"

    def test_analytics_metrics_table_structure(self, db_engine):
        """Test analytics_metrics table has all required columns."""
        inspector = inspect(db_engine)
        columns = {col['name']: col for col in inspector.get_columns('analytics_metrics')}
        
        required_columns = {
            'id', 'goal_id', 'metric_type', 'metric_value', 'recorded_at',
            'dimension', 'comparison_value', 'created_at', 'updated_at'
        }
        
        for col in required_columns:
            assert col in columns, f"Column {col} not found in analytics_metrics table"


class TestMigrationIndexes:
    """Tests for database indexes created by migration."""

    def test_user_indexes_exist(self, db_engine):
        """Test that user table indexes are created."""
        inspector = inspect(db_engine)
        indexes = {idx['name'] for idx in inspector.get_indexes('users')}
        
        expected_indexes = {
            'idx_user_email_active',
            'idx_user_subscription_tier',
            'idx_user_role',
        }
        
        for idx in expected_indexes:
            assert idx in indexes, f"Index {idx} not found on users table"

    def test_seo_goal_indexes_exist(self, db_engine):
        """Test that seo_goals table indexes are created."""
        inspector = inspect(db_engine)
        indexes = {idx['name'] for idx in inspector.get_indexes('seo_goals')}
        
        expected_indexes = {
            'idx_seo_goal_user_id_status',
            'idx_seo_goal_status',
            'idx_seo_goal_user_id',
        }
        
        for idx in expected_indexes:
            assert idx in indexes, f"Index {idx} not found on seo_goals table"

    def test_ranking_record_indexes_exist(self, db_engine):
        """Test that ranking_records table indexes are created."""
        inspector = inspect(db_engine)
        indexes = {idx['name'] for idx in inspector.get_indexes('ranking_records')}
        
        expected_indexes = {
            'idx_ranking_record_goal_id_keyword_location',
            'idx_ranking_record_goal_id_recorded_at',
            'idx_ranking_record_keyword_location',
            'idx_ranking_record_recorded_at',
        }
        
        for idx in expected_indexes:
            assert idx in indexes, f"Index {idx} not found on ranking_records table"

    def test_execution_log_indexes_exist(self, db_engine):
        """Test that execution_logs table indexes are created."""
        inspector = inspect(db_engine)
        indexes = {idx['name'] for idx in inspector.get_indexes('execution_logs')}
        
        expected_indexes = {
            'idx_execution_log_agent_id_status',
            'idx_execution_log_goal_id_status',
            'idx_execution_log_status',
            'idx_execution_log_task_type',
            'idx_execution_log_created_at',
        }
        
        for idx in expected_indexes:
            assert idx in indexes, f"Index {idx} not found on execution_logs table"


class TestMigrationForeignKeys:
    """Tests for foreign key constraints created by migration."""

    def test_seo_goals_foreign_key_to_users(self, db_engine):
        """Test that seo_goals has foreign key to users."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('seo_goals')
        
        user_fk = next((fk for fk in fks if fk['constrained_columns'] == ['user_id']), None)
        assert user_fk is not None, "Foreign key from seo_goals to users not found"
        assert user_fk['referred_table'] == 'users'

    def test_execution_logs_foreign_keys(self, db_engine):
        """Test that execution_logs has foreign keys to agents and goals."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('execution_logs')
        
        agent_fk = next((fk for fk in fks if fk['constrained_columns'] == ['agent_id']), None)
        goal_fk = next((fk for fk in fks if fk['constrained_columns'] == ['goal_id']), None)
        
        assert agent_fk is not None, "Foreign key from execution_logs to ai_agents not found"
        assert goal_fk is not None, "Foreign key from execution_logs to seo_goals not found"

    def test_ranking_records_foreign_key_to_goals(self, db_engine):
        """Test that ranking_records has foreign key to seo_goals."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('ranking_records')
        
        goal_fk = next((fk for fk in fks if fk['constrained_columns'] == ['goal_id']), None)
        assert goal_fk is not None, "Foreign key from ranking_records to seo_goals not found"

    def test_backlinks_foreign_key_to_goals(self, db_engine):
        """Test that backlinks has foreign key to seo_goals."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('backlinks')
        
        goal_fk = next((fk for fk in fks if fk['constrained_columns'] == ['goal_id']), None)
        assert goal_fk is not None, "Foreign key from backlinks to seo_goals not found"

    def test_content_foreign_key_to_goals(self, db_engine):
        """Test that content has foreign key to seo_goals."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('content')
        
        goal_fk = next((fk for fk in fks if fk['constrained_columns'] == ['goal_id']), None)
        assert goal_fk is not None, "Foreign key from content to seo_goals not found"

    def test_competitors_foreign_key_to_goals(self, db_engine):
        """Test that competitors has foreign key to seo_goals."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('competitors')
        
        goal_fk = next((fk for fk in fks if fk['constrained_columns'] == ['goal_id']), None)
        assert goal_fk is not None, "Foreign key from competitors to seo_goals not found"

    def test_brand_mentions_foreign_key_to_users(self, db_engine):
        """Test that brand_mentions has foreign key to users."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('brand_mentions')
        
        user_fk = next((fk for fk in fks if fk['constrained_columns'] == ['user_id']), None)
        assert user_fk is not None, "Foreign key from brand_mentions to users not found"

    def test_analytics_metrics_foreign_key_to_goals(self, db_engine):
        """Test that analytics_metrics has foreign key to seo_goals."""
        inspector = inspect(db_engine)
        fks = inspector.get_foreign_keys('analytics_metrics')
        
        goal_fk = next((fk for fk in fks if fk['constrained_columns'] == ['goal_id']), None)
        assert goal_fk is not None, "Foreign key from analytics_metrics to seo_goals not found"


class TestMigrationDataIntegrity:
    """Tests for data integrity after migration."""

    def test_insert_user_and_retrieve(self, db_session):
        """Test inserting and retrieving a user."""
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

    def test_insert_goal_with_user_relationship(self, db_session):
        """Test inserting a goal with user relationship."""
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
            target_keywords=["keyword1", "keyword2"],
            target_locations=["US", "UK"],
        )
        
        db_session.add(goal)
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Test Goal").first()
        assert retrieved_goal is not None
        assert retrieved_goal.user_id == user.id
        assert len(retrieved_goal.target_keywords) == 2

    def test_cascade_delete_user_deletes_goals(self, db_session):
        """Test that deleting a user cascades to delete their goals."""
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(goal)
        db_session.commit()
        
        user_id = user.id
        goal_id = goal.id
        
        # Delete user
        db_session.delete(user)
        db_session.commit()
        
        # Verify goal is also deleted
        deleted_goal = db_session.query(SEOGoal).filter_by(id=goal_id).first()
        assert deleted_goal is None

    def test_cascade_delete_goal_deletes_related_data(self, db_session):
        """Test that deleting a goal cascades to delete related data."""
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(goal)
        db_session.flush()
        
        ranking = RankingRecord(
            goal_id=goal.id,
            keyword="test",
            location="US",
        )
        db_session.add(ranking)
        db_session.commit()
        
        goal_id = goal.id
        ranking_id = ranking.id
        
        # Delete goal
        db_session.delete(goal)
        db_session.commit()
        
        # Verify ranking is also deleted
        deleted_ranking = db_session.query(RankingRecord).filter_by(id=ranking_id).first()
        assert deleted_ranking is None

    def test_insert_all_entity_types(self, db_session):
        """Test inserting all 10 entity types."""
        # Create user
        user = User(
            email="test@example.com",
            password_hash="hashed_password",
        )
        db_session.add(user)
        db_session.flush()
        
        # Create agent
        agent = AIAgent(
            agent_type="GSO",
            status="idle",
        )
        db_session.add(agent)
        db_session.flush()
        
        # Create goal
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(goal)
        db_session.flush()
        
        # Create execution log
        log = ExecutionLog(
            agent_id=agent.id,
            goal_id=goal.id,
            task_type="test",
        )
        db_session.add(log)
        
        # Create ranking record
        ranking = RankingRecord(
            goal_id=goal.id,
            keyword="test",
            location="US",
        )
        db_session.add(ranking)
        
        # Create backlink
        backlink = Backlink(
            goal_id=goal.id,
            source_url="https://source.com",
            target_url="https://target.com",
        )
        db_session.add(backlink)
        
        # Create content
        content = Content(
            goal_id=goal.id,
            title="Test",
            content="Test content",
        )
        db_session.add(content)
        
        # Create competitor
        competitor = Competitor(
            goal_id=goal.id,
            domain="competitor.com",
        )
        db_session.add(competitor)
        
        # Create brand mention
        mention = BrandMention(
            user_id=user.id,
            mention_text="Test mention",
            source_url="https://source.com",
        )
        db_session.add(mention)
        
        # Create analytics metric
        metric = AnalyticsMetric(
            goal_id=goal.id,
            metric_type="organic_traffic",
            metric_value=100.0,
        )
        db_session.add(metric)
        
        db_session.commit()
        
        # Verify all entities were created
        assert db_session.query(User).count() == 1
        assert db_session.query(AIAgent).count() == 1
        assert db_session.query(SEOGoal).count() == 1
        assert db_session.query(ExecutionLog).count() == 1
        assert db_session.query(RankingRecord).count() == 1
        assert db_session.query(Backlink).count() == 1
        assert db_session.query(Content).count() == 1
        assert db_session.query(Competitor).count() == 1
        assert db_session.query(BrandMention).count() == 1
        assert db_session.query(AnalyticsMetric).count() == 1


class TestMigrationConstraints:
    """Tests for database constraints."""

    def test_user_email_unique_constraint(self, db_session):
        """Test that user email is unique."""
        user1 = User(
            email="test@example.com",
            password_hash="hash1",
        )
        db_session.add(user1)
        db_session.commit()
        
        user2 = User(
            email="test@example.com",
            password_hash="hash2",
        )
        db_session.add(user2)
        
        with pytest.raises(Exception):  # IntegrityError
            db_session.commit()

    def test_not_null_constraints(self, db_session):
        """Test that NOT NULL constraints are enforced."""
        # Try to create user without email
        user = User(password_hash="hash")
        db_session.add(user)
        
        with pytest.raises(Exception):  # IntegrityError
            db_session.commit()

    def test_foreign_key_constraint_enforcement(self, db_session):
        """Test that foreign key constraints are enforced."""
        # Try to create goal with non-existent user
        goal = SEOGoal(
            user_id=uuid4(),
            name="Test Goal",
        )
        db_session.add(goal)
        
        with pytest.raises(Exception):  # IntegrityError
            db_session.commit()


class TestMigrationDefaults:
    """Tests for default values set by migration."""

    def test_user_role_default(self, db_session):
        """Test that user role defaults to 'analyst'."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.commit()
        
        retrieved_user = db_session.query(User).filter_by(email="test@example.com").first()
        assert retrieved_user.role == "analyst"

    def test_user_subscription_tier_default(self, db_session):
        """Test that subscription tier defaults to 'starter'."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.commit()
        
        retrieved_user = db_session.query(User).filter_by(email="test@example.com").first()
        assert retrieved_user.subscription_tier == "starter"

    def test_seo_goal_status_default(self, db_session):
        """Test that goal status defaults to 'active'."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(goal)
        db_session.commit()
        
        retrieved_goal = db_session.query(SEOGoal).filter_by(name="Test Goal").first()
        assert retrieved_goal.status == "active"

    def test_ranking_record_search_engine_default(self, db_session):
        """Test that search_engine defaults to 'google'."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(goal)
        db_session.flush()
        
        ranking = RankingRecord(
            goal_id=goal.id,
            keyword="test",
            location="US",
        )
        db_session.add(ranking)
        db_session.commit()
        
        retrieved_ranking = db_session.query(RankingRecord).first()
        assert retrieved_ranking.search_engine == "google"

    def test_backlink_link_type_default(self, db_session):
        """Test that link_type defaults to 'dofollow'."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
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
        assert retrieved_backlink.link_type == "dofollow"

    def test_content_content_type_default(self, db_session):
        """Test that content_type defaults to 'blog_post'."""
        user = User(
            email="test@example.com",
            password_hash="hash",
        )
        db_session.add(user)
        db_session.flush()
        
        goal = SEOGoal(
            user_id=user.id,
            name="Test Goal",
        )
        db_session.add(goal)
        db_session.flush()
        
        content = Content(
            goal_id=goal.id,
            title="Test",
            content="Test content",
        )
        db_session.add(content)
        db_session.commit()
        
        retrieved_content = db_session.query(Content).first()
        assert retrieved_content.content_type == "blog_post"
