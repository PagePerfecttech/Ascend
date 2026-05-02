# Database Setup and Configuration

## Quick Start

### 1. Create Neon Account and Project

```bash
# Visit https://neon.tech and create an account
# Create a new project named "ai-seo-agent-saas"
# Copy the connection string
```

### 2. Configure Environment Variables

```bash
# Copy .env.example to .env
cp .env.example .env

# Edit .env and add your Neon connection string
DATABASE_URL=postgresql://user:password@host/database?sslmode=require
DATABASE_POOL_URL=postgresql://user:password@host-pooler/database?sslmode=require
```

### 3. Create Database Schema

```bash
# Run the schema creation script
psql "postgresql://user:password@host/database?sslmode=require" < database/schema.sql
```

### 4. Test Connection

```bash
# Install dependencies
pip install psycopg2-binary

# Run connection test
python scripts/test_db_connection.py
```

## Database Architecture

### 10 Core Entities

The database consists of 10 interconnected entities:

```
┌─────────────────────────────────────────────────────────────┐
│                         USERS                               │
│  (User accounts, authentication, preferences)               │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
┌───────▼──────────┐    ┌────────▼──────────┐
│   SEO_GOALS      │    │ BRAND_MENTIONS    │
│ (Keywords,       │    │ (Brand tracking,  │
│  Locations,      │    │  Reputation mgmt) │
│  Dimensions)     │    └───────────────────┘
└───────┬──────────┘
        │
    ┌───┴────────────────────────────────────────┐
    │                                            │
┌───▼──────────┐  ┌──────────────┐  ┌──────────▼──────┐
│ AI_AGENTS    │  │ RANKING_     │  │ EXECUTION_LOGS  │
│ (Agent       │  │ RECORDS      │  │ (Agent task     │
│  instances)  │  │ (Rankings    │  │  execution      │
└──────────────┘  │  over time)  │  │  history)       │
                  └──────────────┘  └─────────────────┘
        │
    ┌───┴────────────────────────────────────────┐
    │                                            │
┌───▼──────────┐  ┌──────────────┐  ┌──────────▼──────┐
│ BACKLINKS    │  │ CONTENT      │  │ COMPETITORS     │
│ (Link        │  │ (Generated   │  │ (Competitor     │
│  tracking)   │  │  content)    │  │  analysis)      │
└──────────────┘  └──────────────┘  └─────────────────┘
        │
        └────────────────────────────────────────┐
                                                 │
                                    ┌────────────▼──────┐
                                    │ ANALYTICS_METRICS │
                                    │ (Performance KPIs)│
                                    └───────────────────┘
```

### Entity Relationships

- **users** → **seo_goals** (1:N) - User has multiple goals
- **users** → **brand_mentions** (1:N) - User has multiple brand mentions
- **seo_goals** → **ai_agents** (N:N) - Goals assigned to agents
- **seo_goals** → **ranking_records** (1:N) - Goal has multiple rankings
- **seo_goals** → **backlinks** (1:N) - Goal has multiple backlinks
- **seo_goals** → **content** (1:N) - Goal has multiple content pieces
- **seo_goals** → **competitors** (1:N) - Goal has multiple competitors
- **seo_goals** → **analytics_metrics** (1:N) - Goal has multiple metrics
- **ai_agents** → **execution_logs** (1:N) - Agent has multiple executions
- **seo_goals** → **execution_logs** (1:N) - Goal has multiple executions

## Database Schema

### Users Table

Stores user accounts and authentication information.

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    company_name VARCHAR(255),
    role VARCHAR(50) CHECK (role IN ('admin', 'manager', 'analyst', 'viewer')),
    subscription_tier VARCHAR(50) CHECK (subscription_tier IN ('starter', 'professional', 'enterprise')),
    is_active BOOLEAN DEFAULT true,
    preferences JSONB,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    last_login_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE
);
```

### SEO Goals Table

Stores SEO goals with keywords, locations, and optimization dimensions.

```sql
CREATE TABLE seo_goals (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    target_keywords TEXT[] NOT NULL,
    target_locations TEXT[] NOT NULL,
    desired_ranking_positions INTEGER[] NOT NULL,
    optimization_dimensions TEXT[] NOT NULL,
    status VARCHAR(50) CHECK (status IN ('active', 'paused', 'completed', 'archived')),
    target_website_url VARCHAR(2048) NOT NULL,
    baseline_metrics JSONB,
    current_metrics JSONB,
    assigned_agents UUID[],
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE
);
```

### AI Agents Table

Stores AI agent instances and their status.

```sql
CREATE TABLE ai_agents (
    id UUID PRIMARY KEY,
    agent_type VARCHAR(50) CHECK (agent_type IN ('GSO', 'ASO', 'NLP', 'LLM', 'AEO', 'GEO', 'SXO', 'LEO', 'AIO', 'Quantum')),
    status VARCHAR(50) CHECK (status IN ('idle', 'executing', 'paused', 'error')),
    assigned_goals UUID[],
    current_task JSONB,
    performance_metrics JSONB,
    configuration JSONB,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE,
    last_execution_at TIMESTAMP WITH TIME ZONE
);
```

### Execution Logs Table

Stores AI agent execution history and results.

```sql
CREATE TABLE execution_logs (
    id UUID PRIMARY KEY,
    agent_id UUID REFERENCES ai_agents(id),
    goal_id UUID REFERENCES seo_goals(id),
    task_type VARCHAR(100) NOT NULL,
    status VARCHAR(50) CHECK (status IN ('pending', 'in_progress', 'completed', 'failed')),
    start_time TIMESTAMP WITH TIME ZONE,
    end_time TIMESTAMP WITH TIME ZONE,
    duration_seconds INTEGER,
    actions_taken TEXT[],
    results JSONB,
    errors TEXT[],
    metrics_impact JSONB,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Ranking Records Table

Stores keyword rankings over time for tracking progress.

```sql
CREATE TABLE ranking_records (
    id UUID PRIMARY KEY,
    goal_id UUID REFERENCES seo_goals(id),
    keyword VARCHAR(500) NOT NULL,
    location VARCHAR(255) NOT NULL,
    search_engine VARCHAR(50) DEFAULT 'google',
    ranking_position INTEGER NOT NULL,
    search_volume INTEGER,
    keyword_difficulty DECIMAL(5, 2),
    url_ranking VARCHAR(2048),
    traffic_estimate INTEGER,
    recorded_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE
);
```

### Backlinks Table

Stores backlink profile and tracking information.

```sql
CREATE TABLE backlinks (
    id UUID PRIMARY KEY,
    goal_id UUID REFERENCES seo_goals(id),
    source_url VARCHAR(2048) NOT NULL,
    target_url VARCHAR(2048) NOT NULL,
    anchor_text VARCHAR(500),
    domain_authority DECIMAL(5, 2),
    page_authority DECIMAL(5, 2),
    link_type VARCHAR(50) CHECK (link_type IN ('dofollow', 'nofollow')),
    status VARCHAR(50) CHECK (status IN ('active', 'lost', 'pending')),
    quality_score DECIMAL(5, 2),
    discovered_at TIMESTAMP WITH TIME ZONE,
    lost_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Content Table

Stores generated and published content.

```sql
CREATE TABLE content (
    id UUID PRIMARY KEY,
    goal_id UUID REFERENCES seo_goals(id),
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    content_type VARCHAR(100) CHECK (content_type IN ('blog_post', 'landing_page', 'guide', 'article', 'resource')),
    target_keywords TEXT[],
    status VARCHAR(50) CHECK (status IN ('draft', 'published', 'archived')),
    seo_score DECIMAL(5, 2),
    performance_metrics JSONB,
    variations JSONB,
    created_at TIMESTAMP WITH TIME ZONE,
    published_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Competitors Table

Stores competitor analysis and intelligence.

```sql
CREATE TABLE competitors (
    id UUID PRIMARY KEY,
    goal_id UUID REFERENCES seo_goals(id),
    domain VARCHAR(255) NOT NULL,
    keywords_ranking JSONB,
    backlink_count INTEGER,
    estimated_traffic INTEGER,
    content_strategy JSONB,
    analysis_frequency VARCHAR(50) DEFAULT 'weekly',
    last_analyzed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Brand Mentions Table

Stores brand mention tracking and reputation management.

```sql
CREATE TABLE brand_mentions (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    mention_text TEXT NOT NULL,
    source_url VARCHAR(2048) NOT NULL,
    source_type VARCHAR(50) CHECK (source_type IN ('website', 'blog', 'news', 'social_media', 'forum')),
    sentiment VARCHAR(50) CHECK (sentiment IN ('positive', 'neutral', 'negative')),
    has_link BOOLEAN DEFAULT false,
    status VARCHAR(50) CHECK (status IN ('new', 'contacted', 'converted', 'ignored')),
    discovered_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE
);
```

### Analytics Metrics Table

Stores performance metrics and KPIs.

```sql
CREATE TABLE analytics_metrics (
    id UUID PRIMARY KEY,
    goal_id UUID REFERENCES seo_goals(id),
    metric_type VARCHAR(100) CHECK (metric_type IN ('organic_traffic', 'rankings', 'backlinks', 'visibility', 'ctr', 'conversions', 'revenue')),
    metric_value DECIMAL(15, 2) NOT NULL,
    dimension VARCHAR(255),
    comparison_value DECIMAL(15, 2),
    recorded_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE
);
```

## Indexes

The database includes optimized indexes for frequently queried columns:

- **Users**: email, created_at, is_active
- **SEO Goals**: user_id, status, created_at, user_id+status
- **Ranking Records**: goal_id, keyword, recorded_at, goal_id+keyword, goal_id+recorded_at
- **Execution Logs**: agent_id, goal_id, status, created_at, agent_id+status
- **Backlinks**: goal_id, status, discovered_at, goal_id+status
- **Content**: goal_id, status, published_at, goal_id+status
- **Competitors**: goal_id, last_analyzed_at
- **Brand Mentions**: user_id, discovered_at, sentiment, user_id+sentiment
- **Analytics Metrics**: goal_id, recorded_at, metric_type, goal_id+metric_type

## Views

The database includes helpful views for common queries:

- **v_current_rankings**: Current rankings for all goals
- **v_active_backlinks**: Active backlinks by goal
- **v_content_performance**: Content performance summary
- **v_agent_execution_summary**: Agent execution summary

## Migrations

Database migrations are managed with Alembic. To create a new migration:

```bash
# After modifying SQLAlchemy models
alembic revision --autogenerate -m "Descriptive message"

# Review the migration file
cat alembic/versions/001_descriptive_message.py

# Apply the migration
alembic upgrade head
```

## Backups

### Automatic Backups (Neon)

Neon provides automatic backups:
- Daily full backups (retained 7 days)
- Hourly incremental backups (retained 24 hours)
- Point-in-time recovery (7 days)

### Manual Backups

```bash
# Create a backup
python scripts/backup_database.py

# Upload to R2
python scripts/backup_database.py --upload-r2

# Upload to S3
python scripts/backup_database.py --upload-s3

# List backups
python scripts/backup_database.py --list

# Restore from backup
python scripts/backup_database.py --restore backup_20240101_120000.sql.gz
```

## Connection Pooling

The database uses PgBouncer connection pooling:

- **Pool Size**: 25 connections
- **Idle Timeout**: 5 minutes
- **Max Connections**: 100
- **Mode**: Transaction (recommended for serverless)

Use the pooled connection string for production:

```
postgresql://user:password@host-pooler/database?sslmode=require
```

## Performance Optimization

### Query Optimization

```sql
-- Check slow queries
SELECT query, calls, mean_time, max_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;

-- Check index usage
SELECT schemaname, tablename, indexname, idx_scan
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- Check missing indexes
SELECT * FROM pg_stat_user_tables
WHERE seq_scan > idx_scan;
```

### Connection Pooling

```python
# SQLAlchemy connection pool configuration
from sqlalchemy import create_engine

engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=3600,
    echo=False
)
```

## Monitoring

### Database Metrics

Monitor these key metrics:

- **Connection Count**: Current active connections
- **Query Performance**: Average query time
- **Cache Hit Ratio**: Percentage of queries served from cache
- **Disk Usage**: Database size and growth
- **Backup Status**: Last backup time and size

### Neon Console

Access monitoring in Neon console:
1. Go to your project
2. Click "Monitoring"
3. View metrics and alerts

## Troubleshooting

### Connection Issues

```bash
# Test connection
psql "postgresql://user:password@host/database?sslmode=require"

# Check connection pooling
psql "postgresql://user:password@host-pooler/database?sslmode=require"

# Verify SSL
psql "postgresql://user:password@host/database?sslmode=require" -c "SELECT version();"
```

### Performance Issues

```sql
-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM seo_goals WHERE user_id = 'xxx';

-- Check table statistics
ANALYZE seo_goals;

-- Reindex table
REINDEX TABLE seo_goals;
```

### Backup Issues

```bash
# Check backup status
python scripts/test_db_connection.py

# Create manual backup
python scripts/backup_database.py

# Verify backup
gunzip -c backup_*.sql.gz | head -20
```

## Documentation

- [Neon DB Setup Guide](./NEON_DB_SETUP.md)
- [Alembic Migration Guide](./ALEMBIC_MIGRATION_GUIDE.md)
- [Setup Verification Checklist](./SETUP_VERIFICATION_CHECKLIST.md)
- [Database Credentials](./DATABASE_CREDENTIALS.md)

## References

- [Neon Documentation](https://neon.tech/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
