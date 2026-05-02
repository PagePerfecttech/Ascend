"""Initial migration: Create all 10 core entities

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create all 10 core entities with proper relationships and indexes."""
    
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('first_name', sa.String(100), nullable=True),
        sa.Column('last_name', sa.String(100), nullable=True),
        sa.Column('company_name', sa.String(255), nullable=True),
        sa.Column('role', sa.String(50), nullable=False, server_default='analyst'),
        sa.Column('subscription_tier', sa.String(50), nullable=False, server_default='starter'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('preferences', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email'),
    )
    op.create_index('idx_user_email_active', 'users', ['email', 'is_active'])
    op.create_index('idx_user_subscription_tier', 'users', ['subscription_tier'])
    op.create_index('idx_user_role', 'users', ['role'])
    op.create_index('ix_users_id', 'users', ['id'])
    op.create_index('ix_users_created_at', 'users', ['created_at'])
    op.create_index('ix_users_updated_at', 'users', ['updated_at'])

    # Create ai_agents table
    op.create_table(
        'ai_agents',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('agent_type', sa.String(50), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, server_default='idle'),
        sa.Column('assigned_goals', postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=False, server_default='{}'),
        sa.Column('current_task', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('performance_metrics', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('configuration', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_ai_agent_type_status', 'ai_agents', ['agent_type', 'status'])
    op.create_index('idx_ai_agent_status', 'ai_agents', ['status'])
    op.create_index('idx_ai_agent_type', 'ai_agents', ['agent_type'])
    op.create_index('ix_ai_agents_id', 'ai_agents', ['id'])
    op.create_index('ix_ai_agents_created_at', 'ai_agents', ['created_at'])
    op.create_index('ix_ai_agents_updated_at', 'ai_agents', ['updated_at'])

    # Create seo_goals table
    op.create_table(
        'seo_goals',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('target_keywords', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('target_locations', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('desired_ranking_positions', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('optimization_dimensions', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('status', sa.String(50), nullable=False, server_default='active'),
        sa.Column('target_website_url', sa.String(500), nullable=True),
        sa.Column('baseline_metrics', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('current_metrics', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('assigned_agents', postgresql.ARRAY(postgresql.UUID(as_uuid=True)), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_seo_goal_user_id_status', 'seo_goals', ['user_id', 'status'])
    op.create_index('idx_seo_goal_status', 'seo_goals', ['status'])
    op.create_index('idx_seo_goal_user_id', 'seo_goals', ['user_id'])
    op.create_index('ix_seo_goals_id', 'seo_goals', ['id'])
    op.create_index('ix_seo_goals_created_at', 'seo_goals', ['created_at'])
    op.create_index('ix_seo_goals_updated_at', 'seo_goals', ['updated_at'])

    # Create execution_logs table
    op.create_table(
        'execution_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('agent_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('goal_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('task_type', sa.String(100), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, server_default='pending'),
        sa.Column('start_time', sa.DateTime(), nullable=True),
        sa.Column('end_time', sa.DateTime(), nullable=True),
        sa.Column('actions_taken', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('results', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('errors', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('metrics_impact', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['agent_id'], ['ai_agents.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['goal_id'], ['seo_goals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_execution_log_agent_id_status', 'execution_logs', ['agent_id', 'status'])
    op.create_index('idx_execution_log_goal_id_status', 'execution_logs', ['goal_id', 'status'])
    op.create_index('idx_execution_log_status', 'execution_logs', ['status'])
    op.create_index('idx_execution_log_task_type', 'execution_logs', ['task_type'])
    op.create_index('idx_execution_log_created_at', 'execution_logs', ['created_at'])
    op.create_index('ix_execution_logs_id', 'execution_logs', ['id'])
    op.create_index('ix_execution_logs_updated_at', 'execution_logs', ['updated_at'])

    # Create ranking_records table
    op.create_table(
        'ranking_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('goal_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('keyword', sa.String(500), nullable=False),
        sa.Column('location', sa.String(255), nullable=False),
        sa.Column('search_engine', sa.String(50), nullable=False, server_default='google'),
        sa.Column('ranking_position', sa.Integer(), nullable=True),
        sa.Column('search_volume', sa.Integer(), nullable=True),
        sa.Column('keyword_difficulty', sa.Float(), nullable=True),
        sa.Column('recorded_at', sa.DateTime(), nullable=False),
        sa.Column('url_ranking', sa.String(500), nullable=True),
        sa.Column('traffic_estimate', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['goal_id'], ['seo_goals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_ranking_record_goal_id_keyword_location', 'ranking_records', ['goal_id', 'keyword', 'location'])
    op.create_index('idx_ranking_record_goal_id_recorded_at', 'ranking_records', ['goal_id', 'recorded_at'])
    op.create_index('idx_ranking_record_keyword_location', 'ranking_records', ['keyword', 'location'])
    op.create_index('idx_ranking_record_recorded_at', 'ranking_records', ['recorded_at'])
    op.create_index('ix_ranking_records_id', 'ranking_records', ['id'])
    op.create_index('ix_ranking_records_created_at', 'ranking_records', ['created_at'])
    op.create_index('ix_ranking_records_updated_at', 'ranking_records', ['updated_at'])

    # Create backlinks table
    op.create_table(
        'backlinks',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('goal_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_url', sa.String(500), nullable=False),
        sa.Column('target_url', sa.String(500), nullable=False),
        sa.Column('anchor_text', sa.String(500), nullable=True),
        sa.Column('domain_authority', sa.Float(), nullable=True),
        sa.Column('page_authority', sa.Float(), nullable=True),
        sa.Column('link_type', sa.String(50), nullable=False, server_default='dofollow'),
        sa.Column('status', sa.String(50), nullable=False, server_default='active'),
        sa.Column('discovered_at', sa.DateTime(), nullable=False),
        sa.Column('lost_at', sa.DateTime(), nullable=True),
        sa.Column('quality_score', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['goal_id'], ['seo_goals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_backlink_goal_id_status', 'backlinks', ['goal_id', 'status'])
    op.create_index('idx_backlink_source_url', 'backlinks', ['source_url'])
    op.create_index('idx_backlink_status', 'backlinks', ['status'])
    op.create_index('idx_backlink_discovered_at', 'backlinks', ['discovered_at'])
    op.create_index('ix_backlinks_id', 'backlinks', ['id'])
    op.create_index('ix_backlinks_created_at', 'backlinks', ['created_at'])
    op.create_index('ix_backlinks_updated_at', 'backlinks', ['updated_at'])

    # Create content table
    op.create_table(
        'content',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('goal_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(500), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('content_type', sa.String(100), nullable=False, server_default='blog_post'),
        sa.Column('target_keywords', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('status', sa.String(50), nullable=False, server_default='draft'),
        sa.Column('seo_score', sa.Float(), nullable=True),
        sa.Column('performance_metrics', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('published_at', sa.DateTime(), nullable=True),
        sa.Column('variations', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['goal_id'], ['seo_goals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_content_goal_id_status', 'content', ['goal_id', 'status'])
    op.create_index('idx_content_status', 'content', ['status'])
    op.create_index('idx_content_content_type', 'content', ['content_type'])
    op.create_index('idx_content_published_at', 'content', ['published_at'])
    op.create_index('ix_content_id', 'content', ['id'])
    op.create_index('ix_content_created_at', 'content', ['created_at'])
    op.create_index('ix_content_updated_at', 'content', ['updated_at'])

    # Create competitors table
    op.create_table(
        'competitors',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('goal_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('domain', sa.String(255), nullable=False),
        sa.Column('keywords_ranking', postgresql.JSON(), nullable=False, server_default='[]'),
        sa.Column('backlink_count', sa.Integer(), nullable=True),
        sa.Column('estimated_traffic', sa.Integer(), nullable=True),
        sa.Column('content_strategy', postgresql.JSON(), nullable=False, server_default='{}'),
        sa.Column('last_analyzed_at', sa.DateTime(), nullable=True),
        sa.Column('analysis_frequency', sa.String(50), nullable=False, server_default='weekly'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['goal_id'], ['seo_goals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_competitor_goal_id_domain', 'competitors', ['goal_id', 'domain'])
    op.create_index('idx_competitor_domain', 'competitors', ['domain'])
    op.create_index('idx_competitor_last_analyzed_at', 'competitors', ['last_analyzed_at'])
    op.create_index('ix_competitors_id', 'competitors', ['id'])
    op.create_index('ix_competitors_created_at', 'competitors', ['created_at'])
    op.create_index('ix_competitors_updated_at', 'competitors', ['updated_at'])

    # Create brand_mentions table
    op.create_table(
        'brand_mentions',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('mention_text', sa.String(1000), nullable=False),
        sa.Column('source_url', sa.String(500), nullable=False),
        sa.Column('source_type', sa.String(50), nullable=False, server_default='website'),
        sa.Column('sentiment', sa.String(50), nullable=False, server_default='neutral'),
        sa.Column('has_link', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('discovered_at', sa.DateTime(), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, server_default='new'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_brand_mention_user_id_status', 'brand_mentions', ['user_id', 'status'])
    op.create_index('idx_brand_mention_user_id_has_link', 'brand_mentions', ['user_id', 'has_link'])
    op.create_index('idx_brand_mention_sentiment', 'brand_mentions', ['sentiment'])
    op.create_index('idx_brand_mention_discovered_at', 'brand_mentions', ['discovered_at'])
    op.create_index('ix_brand_mentions_id', 'brand_mentions', ['id'])
    op.create_index('ix_brand_mentions_created_at', 'brand_mentions', ['created_at'])
    op.create_index('ix_brand_mentions_updated_at', 'brand_mentions', ['updated_at'])

    # Create analytics_metrics table
    op.create_table(
        'analytics_metrics',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('goal_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('metric_type', sa.String(100), nullable=False),
        sa.Column('metric_value', sa.Float(), nullable=False),
        sa.Column('recorded_at', sa.DateTime(), nullable=False),
        sa.Column('dimension', sa.String(255), nullable=True),
        sa.Column('comparison_value', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['goal_id'], ['seo_goals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('idx_analytics_metric_goal_id_metric_type', 'analytics_metrics', ['goal_id', 'metric_type'])
    op.create_index('idx_analytics_metric_goal_id_recorded_at', 'analytics_metrics', ['goal_id', 'recorded_at'])
    op.create_index('idx_analytics_metric_metric_type_recorded_at', 'analytics_metrics', ['metric_type', 'recorded_at'])
    op.create_index('idx_analytics_metric_recorded_at', 'analytics_metrics', ['recorded_at'])
    op.create_index('ix_analytics_metrics_id', 'analytics_metrics', ['id'])
    op.create_index('ix_analytics_metrics_created_at', 'analytics_metrics', ['created_at'])
    op.create_index('ix_analytics_metrics_updated_at', 'analytics_metrics', ['updated_at'])


def downgrade() -> None:
    """Drop all tables in reverse order."""
    
    # Drop analytics_metrics table
    op.drop_index('ix_analytics_metrics_updated_at', table_name='analytics_metrics')
    op.drop_index('ix_analytics_metrics_created_at', table_name='analytics_metrics')
    op.drop_index('ix_analytics_metrics_id', table_name='analytics_metrics')
    op.drop_index('idx_analytics_metric_recorded_at', table_name='analytics_metrics')
    op.drop_index('idx_analytics_metric_metric_type_recorded_at', table_name='analytics_metrics')
    op.drop_index('idx_analytics_metric_goal_id_recorded_at', table_name='analytics_metrics')
    op.drop_index('idx_analytics_metric_goal_id_metric_type', table_name='analytics_metrics')
    op.drop_table('analytics_metrics')

    # Drop brand_mentions table
    op.drop_index('ix_brand_mentions_updated_at', table_name='brand_mentions')
    op.drop_index('ix_brand_mentions_created_at', table_name='brand_mentions')
    op.drop_index('ix_brand_mentions_id', table_name='brand_mentions')
    op.drop_index('idx_brand_mention_discovered_at', table_name='brand_mentions')
    op.drop_index('idx_brand_mention_sentiment', table_name='brand_mentions')
    op.drop_index('idx_brand_mention_user_id_has_link', table_name='brand_mentions')
    op.drop_index('idx_brand_mention_user_id_status', table_name='brand_mentions')
    op.drop_table('brand_mentions')

    # Drop competitors table
    op.drop_index('ix_competitors_updated_at', table_name='competitors')
    op.drop_index('ix_competitors_created_at', table_name='competitors')
    op.drop_index('ix_competitors_id', table_name='competitors')
    op.drop_index('idx_competitor_last_analyzed_at', table_name='competitors')
    op.drop_index('idx_competitor_domain', table_name='competitors')
    op.drop_index('idx_competitor_goal_id_domain', table_name='competitors')
    op.drop_table('competitors')

    # Drop content table
    op.drop_index('ix_content_updated_at', table_name='content')
    op.drop_index('ix_content_created_at', table_name='content')
    op.drop_index('ix_content_id', table_name='content')
    op.drop_index('idx_content_published_at', table_name='content')
    op.drop_index('idx_content_content_type', table_name='content')
    op.drop_index('idx_content_goal_id_status', table_name='content')
    op.drop_table('content')

    # Drop backlinks table
    op.drop_index('ix_backlinks_updated_at', table_name='backlinks')
    op.drop_index('ix_backlinks_created_at', table_name='backlinks')
    op.drop_index('ix_backlinks_id', table_name='backlinks')
    op.drop_index('idx_backlink_discovered_at', table_name='backlinks')
    op.drop_index('idx_backlink_status', table_name='backlinks')
    op.drop_index('idx_backlink_source_url', table_name='backlinks')
    op.drop_index('idx_backlink_goal_id_status', table_name='backlinks')
    op.drop_table('backlinks')

    # Drop ranking_records table
    op.drop_index('ix_ranking_records_updated_at', table_name='ranking_records')
    op.drop_index('ix_ranking_records_created_at', table_name='ranking_records')
    op.drop_index('ix_ranking_records_id', table_name='ranking_records')
    op.drop_index('idx_ranking_record_recorded_at', table_name='ranking_records')
    op.drop_index('idx_ranking_record_keyword_location', table_name='ranking_records')
    op.drop_index('idx_ranking_record_goal_id_recorded_at', table_name='ranking_records')
    op.drop_index('idx_ranking_record_goal_id_keyword_location', table_name='ranking_records')
    op.drop_table('ranking_records')

    # Drop execution_logs table
    op.drop_index('ix_execution_logs_updated_at', table_name='execution_logs')
    op.drop_index('ix_execution_logs_id', table_name='execution_logs')
    op.drop_index('idx_execution_log_created_at', table_name='execution_logs')
    op.drop_index('idx_execution_log_task_type', table_name='execution_logs')
    op.drop_index('idx_execution_log_status', table_name='execution_logs')
    op.drop_index('idx_execution_log_goal_id_status', table_name='execution_logs')
    op.drop_index('idx_execution_log_agent_id_status', table_name='execution_logs')
    op.drop_table('execution_logs')

    # Drop seo_goals table
    op.drop_index('ix_seo_goals_updated_at', table_name='seo_goals')
    op.drop_index('ix_seo_goals_created_at', table_name='seo_goals')
    op.drop_index('ix_seo_goals_id', table_name='seo_goals')
    op.drop_index('idx_seo_goal_user_id', table_name='seo_goals')
    op.drop_index('idx_seo_goal_status', table_name='seo_goals')
    op.drop_index('idx_seo_goal_user_id_status', table_name='seo_goals')
    op.drop_table('seo_goals')

    # Drop ai_agents table
    op.drop_index('ix_ai_agents_updated_at', table_name='ai_agents')
    op.drop_index('ix_ai_agents_created_at', table_name='ai_agents')
    op.drop_index('ix_ai_agents_id', table_name='ai_agents')
    op.drop_index('idx_ai_agent_type', table_name='ai_agents')
    op.drop_index('idx_ai_agent_status', table_name='ai_agents')
    op.drop_index('idx_ai_agent_type_status', table_name='ai_agents')
    op.drop_table('ai_agents')

    # Drop users table
    op.drop_index('ix_users_updated_at', table_name='users')
    op.drop_index('ix_users_created_at', table_name='users')
    op.drop_index('ix_users_id', table_name='users')
    op.drop_index('idx_user_role', table_name='users')
    op.drop_index('idx_user_subscription_tier', table_name='users')
    op.drop_index('idx_user_email_active', table_name='users')
    op.drop_table('users')
