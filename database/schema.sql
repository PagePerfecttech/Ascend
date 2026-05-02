-- AI SEO Agent SaaS Platform - Database Schema
-- PostgreSQL 15+
-- This schema defines all 10 core entities for the platform

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- ============================================================================
-- 1. USERS TABLE
-- ============================================================================
-- Stores user accounts and authentication information

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    company_name VARCHAR(255),
    role VARCHAR(50) NOT NULL DEFAULT 'analyst' CHECK (role IN ('admin', 'manager', 'analyst', 'viewer')),
    subscription_tier VARCHAR(50) NOT NULL DEFAULT 'starter' CHECK (subscription_tier IN ('starter', 'professional', 'enterprise')),
    is_active BOOLEAN NOT NULL DEFAULT true,
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- ============================================================================
-- 2. SEO_GOALS TABLE
-- ============================================================================
-- Stores SEO goals with keywords, locations, and optimization dimensions

CREATE TABLE seo_goals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    target_keywords TEXT[] NOT NULL, -- Array of keywords
    target_locations TEXT[] NOT NULL, -- Array of locations
    desired_ranking_positions INTEGER[] NOT NULL, -- Array of target positions
    optimization_dimensions TEXT[] NOT NULL, -- Array of dimensions (GSO, ASO, NLP, etc.)
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'paused', 'completed', 'archived')),
    target_website_url VARCHAR(2048) NOT NULL,
    baseline_metrics JSONB DEFAULT '{}',
    current_metrics JSONB DEFAULT '{}',
    assigned_agents UUID[] DEFAULT '{}', -- Array of agent IDs
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- ============================================================================
-- 3. AI_AGENTS TABLE
-- ============================================================================
-- Stores AI agent instances and their status

CREATE TABLE ai_agents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_type VARCHAR(50) NOT NULL CHECK (agent_type IN ('GSO', 'ASO', 'NLP', 'LLM', 'AEO', 'GEO', 'SXO', 'LEO', 'AIO', 'Quantum')),
    status VARCHAR(50) NOT NULL DEFAULT 'idle' CHECK (status IN ('idle', 'executing', 'paused', 'error')),
    assigned_goals UUID[] DEFAULT '{}', -- Array of goal IDs
    current_task JSONB,
    performance_metrics JSONB DEFAULT '{}',
    configuration JSONB DEFAULT '{}',
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_execution_at TIMESTAMP WITH TIME ZONE
);

-- ============================================================================
-- 4. EXECUTION_LOGS TABLE
-- ============================================================================
-- Stores AI agent execution history and results

CREATE TABLE execution_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id UUID NOT NULL REFERENCES ai_agents(id) ON DELETE CASCADE,
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    task_type VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'completed', 'failed')),
    start_time TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP WITH TIME ZONE,
    duration_seconds INTEGER,
    actions_taken TEXT[] DEFAULT '{}', -- Array of action descriptions
    results JSONB DEFAULT '{}',
    errors TEXT[] DEFAULT '{}', -- Array of error messages
    metrics_impact JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 5. RANKING_RECORDS TABLE
-- ============================================================================
-- Stores keyword rankings over time for tracking progress

CREATE TABLE ranking_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    keyword VARCHAR(500) NOT NULL,
    location VARCHAR(255) NOT NULL,
    search_engine VARCHAR(50) NOT NULL DEFAULT 'google' CHECK (search_engine IN ('google', 'bing', 'baidu', 'yandex')),
    ranking_position INTEGER NOT NULL,
    search_volume INTEGER,
    keyword_difficulty DECIMAL(5, 2),
    url_ranking VARCHAR(2048),
    traffic_estimate INTEGER,
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 6. BACKLINKS TABLE
-- ============================================================================
-- Stores backlink profile and tracking information

CREATE TABLE backlinks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    source_url VARCHAR(2048) NOT NULL,
    target_url VARCHAR(2048) NOT NULL,
    anchor_text VARCHAR(500),
    domain_authority DECIMAL(5, 2),
    page_authority DECIMAL(5, 2),
    link_type VARCHAR(50) NOT NULL DEFAULT 'dofollow' CHECK (link_type IN ('dofollow', 'nofollow')),
    status VARCHAR(50) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'lost', 'pending')),
    quality_score DECIMAL(5, 2),
    discovered_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    lost_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 7. CONTENT TABLE
-- ============================================================================
-- Stores generated and published content

CREATE TABLE content (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    content_type VARCHAR(100) NOT NULL DEFAULT 'blog_post' CHECK (content_type IN ('blog_post', 'landing_page', 'guide', 'article', 'resource')),
    target_keywords TEXT[] DEFAULT '{}', -- Array of target keywords
    status VARCHAR(50) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'archived')),
    seo_score DECIMAL(5, 2),
    performance_metrics JSONB DEFAULT '{}',
    variations JSONB DEFAULT '[]', -- Array of content variations
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    published_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 8. COMPETITORS TABLE
-- ============================================================================
-- Stores competitor analysis and intelligence

CREATE TABLE competitors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    domain VARCHAR(255) NOT NULL,
    keywords_ranking JSONB DEFAULT '{}', -- JSON object with keyword rankings
    backlink_count INTEGER,
    estimated_traffic INTEGER,
    content_strategy JSONB DEFAULT '{}',
    analysis_frequency VARCHAR(50) NOT NULL DEFAULT 'weekly' CHECK (analysis_frequency IN ('daily', 'weekly', 'monthly')),
    last_analyzed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 9. BRAND_MENTIONS TABLE
-- ============================================================================
-- Stores brand mention tracking and reputation management

CREATE TABLE brand_mentions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    mention_text TEXT NOT NULL,
    source_url VARCHAR(2048) NOT NULL,
    source_type VARCHAR(50) NOT NULL DEFAULT 'website' CHECK (source_type IN ('website', 'blog', 'news', 'social_media', 'forum')),
    sentiment VARCHAR(50) NOT NULL DEFAULT 'neutral' CHECK (sentiment IN ('positive', 'neutral', 'negative')),
    has_link BOOLEAN NOT NULL DEFAULT false,
    status VARCHAR(50) NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'contacted', 'converted', 'ignored')),
    discovered_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- 10. ANALYTICS_METRICS TABLE
-- ============================================================================
-- Stores performance metrics and KPIs

CREATE TABLE analytics_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    metric_type VARCHAR(100) NOT NULL CHECK (metric_type IN ('organic_traffic', 'rankings', 'backlinks', 'visibility', 'ctr', 'conversions', 'revenue')),
    metric_value DECIMAL(15, 2) NOT NULL,
    dimension VARCHAR(255), -- e.g., keyword, location, device, etc.
    comparison_value DECIMAL(15, 2), -- Previous period value
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- ============================================================================

-- Users table indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);
CREATE INDEX idx_users_is_active ON users(is_active);

-- SEO Goals table indexes
CREATE INDEX idx_seo_goals_user_id ON seo_goals(user_id);
CREATE INDEX idx_seo_goals_status ON seo_goals(status);
CREATE INDEX idx_seo_goals_created_at ON seo_goals(created_at);
CREATE INDEX idx_seo_goals_user_status ON seo_goals(user_id, status);

-- AI Agents table indexes
CREATE INDEX idx_ai_agents_agent_type ON ai_agents(agent_type);
CREATE INDEX idx_ai_agents_status ON ai_agents(status);

-- Execution Logs table indexes
CREATE INDEX idx_execution_logs_agent_id ON execution_logs(agent_id);
CREATE INDEX idx_execution_logs_goal_id ON execution_logs(goal_id);
CREATE INDEX idx_execution_logs_status ON execution_logs(status);
CREATE INDEX idx_execution_logs_created_at ON execution_logs(created_at);
CREATE INDEX idx_execution_logs_agent_status ON execution_logs(agent_id, status);

-- Ranking Records table indexes
CREATE INDEX idx_ranking_records_goal_id ON ranking_records(goal_id);
CREATE INDEX idx_ranking_records_keyword ON ranking_records(keyword);
CREATE INDEX idx_ranking_records_recorded_at ON ranking_records(recorded_at);
CREATE INDEX idx_ranking_records_goal_keyword ON ranking_records(goal_id, keyword);
CREATE INDEX idx_ranking_records_goal_recorded ON ranking_records(goal_id, recorded_at);

-- Backlinks table indexes
CREATE INDEX idx_backlinks_goal_id ON backlinks(goal_id);
CREATE INDEX idx_backlinks_status ON backlinks(status);
CREATE INDEX idx_backlinks_discovered_at ON backlinks(discovered_at);
CREATE INDEX idx_backlinks_goal_status ON backlinks(goal_id, status);

-- Content table indexes
CREATE INDEX idx_content_goal_id ON content(goal_id);
CREATE INDEX idx_content_status ON content(status);
CREATE INDEX idx_content_published_at ON content(published_at);
CREATE INDEX idx_content_goal_status ON content(goal_id, status);

-- Competitors table indexes
CREATE INDEX idx_competitors_goal_id ON competitors(goal_id);
CREATE INDEX idx_competitors_last_analyzed_at ON competitors(last_analyzed_at);

-- Brand Mentions table indexes
CREATE INDEX idx_brand_mentions_user_id ON brand_mentions(user_id);
CREATE INDEX idx_brand_mentions_discovered_at ON brand_mentions(discovered_at);
CREATE INDEX idx_brand_mentions_sentiment ON brand_mentions(sentiment);
CREATE INDEX idx_brand_mentions_user_sentiment ON brand_mentions(user_id, sentiment);

-- Analytics Metrics table indexes
CREATE INDEX idx_analytics_metrics_goal_id ON analytics_metrics(goal_id);
CREATE INDEX idx_analytics_metrics_recorded_at ON analytics_metrics(recorded_at);
CREATE INDEX idx_analytics_metrics_metric_type ON analytics_metrics(metric_type);
CREATE INDEX idx_analytics_metrics_goal_metric ON analytics_metrics(goal_id, metric_type);

-- ============================================================================
-- FULL-TEXT SEARCH INDEXES
-- ============================================================================

-- Content full-text search
CREATE INDEX idx_content_title_fts ON content USING GIN(to_tsvector('english', title));
CREATE INDEX idx_content_content_fts ON content USING GIN(to_tsvector('english', content));

-- Brand mentions full-text search
CREATE INDEX idx_brand_mentions_text_fts ON brand_mentions USING GIN(to_tsvector('english', mention_text));

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View: Current rankings for all goals
CREATE VIEW v_current_rankings AS
SELECT 
    rr.goal_id,
    rr.keyword,
    rr.location,
    rr.ranking_position,
    rr.search_volume,
    rr.keyword_difficulty,
    rr.traffic_estimate,
    rr.recorded_at,
    ROW_NUMBER() OVER (PARTITION BY rr.goal_id, rr.keyword, rr.location ORDER BY rr.recorded_at DESC) as rn
FROM ranking_records rr
WHERE rr.recorded_at >= CURRENT_DATE - INTERVAL '30 days';

-- View: Active backlinks by goal
CREATE VIEW v_active_backlinks AS
SELECT 
    goal_id,
    COUNT(*) as total_backlinks,
    COUNT(CASE WHEN link_type = 'dofollow' THEN 1 END) as dofollow_count,
    COUNT(CASE WHEN link_type = 'nofollow' THEN 1 END) as nofollow_count,
    AVG(domain_authority) as avg_domain_authority,
    AVG(quality_score) as avg_quality_score
FROM backlinks
WHERE status = 'active'
GROUP BY goal_id;

-- View: Content performance summary
CREATE VIEW v_content_performance AS
SELECT 
    goal_id,
    COUNT(*) as total_content,
    COUNT(CASE WHEN status = 'published' THEN 1 END) as published_count,
    COUNT(CASE WHEN status = 'draft' THEN 1 END) as draft_count,
    AVG(seo_score) as avg_seo_score,
    MAX(published_at) as last_published_at
FROM content
GROUP BY goal_id;

-- View: Agent execution summary
CREATE VIEW v_agent_execution_summary AS
SELECT 
    agent_id,
    COUNT(*) as total_executions,
    COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed_count,
    COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed_count,
    AVG(EXTRACT(EPOCH FROM (end_time - start_time))) as avg_duration_seconds,
    MAX(end_time) as last_execution_at
FROM execution_logs
WHERE end_time IS NOT NULL
GROUP BY agent_id;

-- ============================================================================
-- FUNCTIONS FOR COMMON OPERATIONS
-- ============================================================================

-- Function: Update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- TRIGGERS
-- ============================================================================

-- Trigger: Update users.updated_at
CREATE TRIGGER trigger_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update seo_goals.updated_at
CREATE TRIGGER trigger_seo_goals_updated_at
BEFORE UPDATE ON seo_goals
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update ai_agents.updated_at
CREATE TRIGGER trigger_ai_agents_updated_at
BEFORE UPDATE ON ai_agents
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update execution_logs.updated_at
CREATE TRIGGER trigger_execution_logs_updated_at
BEFORE UPDATE ON execution_logs
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update backlinks.updated_at
CREATE TRIGGER trigger_backlinks_updated_at
BEFORE UPDATE ON backlinks
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update content.updated_at
CREATE TRIGGER trigger_content_updated_at
BEFORE UPDATE ON content
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update competitors.updated_at
CREATE TRIGGER trigger_competitors_updated_at
BEFORE UPDATE ON competitors
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- Trigger: Update brand_mentions.updated_at
CREATE TRIGGER trigger_brand_mentions_updated_at
BEFORE UPDATE ON brand_mentions
FOR EACH ROW
EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- COMMENTS FOR DOCUMENTATION
-- ============================================================================

COMMENT ON TABLE users IS 'User accounts and authentication information';
COMMENT ON TABLE seo_goals IS 'SEO goals with keywords, locations, and optimization dimensions';
COMMENT ON TABLE ai_agents IS 'AI agent instances and their execution status';
COMMENT ON TABLE execution_logs IS 'AI agent execution history and results';
COMMENT ON TABLE ranking_records IS 'Keyword rankings over time for tracking progress';
COMMENT ON TABLE backlinks IS 'Backlink profile and tracking information';
COMMENT ON TABLE content IS 'Generated and published content';
COMMENT ON TABLE competitors IS 'Competitor analysis and intelligence';
COMMENT ON TABLE brand_mentions IS 'Brand mention tracking and reputation management';
COMMENT ON TABLE analytics_metrics IS 'Performance metrics and KPIs';

-- ============================================================================
-- SCHEMA COMPLETE
-- ============================================================================
-- All 10 entities created with proper relationships, indexes, and views
-- Ready for application integration
