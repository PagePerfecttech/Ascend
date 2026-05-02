# Neon DB Setup Guide

## Overview

This guide provides step-by-step instructions for setting up Neon DB (PostgreSQL Serverless) for the AI SEO Agent SaaS Platform. Neon provides a serverless PostgreSQL database with automatic scaling, connection pooling, and built-in backups.

## Prerequisites

- Neon account (free tier available at https://neon.tech)
- PostgreSQL client tools (psql) or DBeaver
- Python 3.11+ (for Alembic migrations)
- Git

## Step 1: Create Neon Account and Project

### 1.1 Sign Up for Neon

1. Visit https://neon.tech
2. Click "Sign Up" and create an account
3. Verify your email address
4. Complete the onboarding process

### 1.2 Create a New Project

1. In the Neon console, click "New Project"
2. Configure the project:
   - **Project Name**: `ai-seo-agent-saas`
   - **Database Name**: `seo_platform`
   - **Region**: Select closest to your deployment region (e.g., us-east-1)
   - **PostgreSQL Version**: 15 or latest
3. Click "Create Project"

### 1.3 Get Connection Details

After project creation, you'll see the connection string:

```
postgresql://[user]:[password]@[host]/[database]?sslmode=require
```

Save this connection string securely. You'll need it for:
- Local development
- Railway backend deployment
- Alembic migrations

## Step 2: Configure Connection Pooling with PgBouncer

Neon includes built-in connection pooling via PgBouncer. To enable it:

### 2.1 Enable Connection Pooling in Neon Console

1. Go to your project in Neon console
2. Click on the database name
3. Under "Connection pooling", toggle it ON
4. Select pooling mode:
   - **Transaction mode** (recommended for serverless): Reuses connections per transaction
   - **Session mode**: Maintains persistent connections

### 2.2 Get Pooled Connection String

The pooled connection string will be displayed:

```
postgresql://[user]:[password]@[host]/[database]?sslmode=require
```

Note: The pooled endpoint uses a different hostname (includes `-pooler`).

### 2.3 Connection Pool Configuration

Default settings:
- **Pool size**: 25 connections
- **Idle timeout**: 5 minutes
- **Max connections**: 100

For Railway backend, use the pooled connection string to avoid connection exhaustion.

## Step 3: Create Database Schema

### 3.1 Connect to Database

Using psql:

```bash
psql "postgresql://[user]:[password]@[host]/[database]?sslmode=require"
```

Or use DBeaver:
1. Create new PostgreSQL connection
2. Enter connection details from Neon console
3. Test connection

### 3.2 Create Schema

Run the SQL schema file (see `database/schema.sql`):

```bash
psql "postgresql://[user]:[password]@[host]/[database]?sslmode=require" < database/schema.sql
```

This creates all 10 entities:
1. **users** - User accounts and authentication
2. **seo_goals** - SEO goals with keywords and locations
3. **ai_agents** - AI agent instances and status
4. **execution_logs** - Agent execution history and results
5. **ranking_records** - Keyword rankings over time
6. **backlinks** - Backlink profile and tracking
7. **content** - Generated and published content
8. **competitors** - Competitor analysis data
9. **brand_mentions** - Brand mention tracking
10. **analytics_metrics** - Performance metrics and KPIs

## Step 4: Set Up Database Migrations with Alembic

### 4.1 Install Alembic

```bash
pip install alembic sqlalchemy psycopg2-binary
```

### 4.2 Initialize Alembic

```bash
alembic init alembic
```

### 4.3 Configure Alembic

Edit `alembic/env.py`:

```python
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/seo_platform")

config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL)
```

Edit `alembic.ini`:

```ini
sqlalchemy.url = driver://user:pass@localhost/dbname
```

### 4.4 Create Initial Migration

```bash
alembic revision --autogenerate -m "Initial schema"
```

### 4.5 Apply Migrations

```bash
alembic upgrade head
```

### 4.6 Verify Migration

```bash
alembic current
```

## Step 5: Create Database Indexes

### 5.1 Index Strategy

Indexes are created for frequently queried columns to optimize performance:

```sql
-- Users table
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);

-- SEO Goals table
CREATE INDEX idx_seo_goals_user_id ON seo_goals(user_id);
CREATE INDEX idx_seo_goals_status ON seo_goals(status);
CREATE INDEX idx_seo_goals_created_at ON seo_goals(created_at);

-- Ranking Records table
CREATE INDEX idx_ranking_records_goal_id ON ranking_records(goal_id);
CREATE INDEX idx_ranking_records_keyword ON ranking_records(keyword);
CREATE INDEX idx_ranking_records_recorded_at ON ranking_records(recorded_at);
CREATE INDEX idx_ranking_records_goal_keyword ON ranking_records(goal_id, keyword);

-- Execution Logs table
CREATE INDEX idx_execution_logs_agent_id ON execution_logs(agent_id);
CREATE INDEX idx_execution_logs_goal_id ON execution_logs(goal_id);
CREATE INDEX idx_execution_logs_status ON execution_logs(status);
CREATE INDEX idx_execution_logs_created_at ON execution_logs(created_at);

-- Backlinks table
CREATE INDEX idx_backlinks_goal_id ON backlinks(goal_id);
CREATE INDEX idx_backlinks_status ON backlinks(status);
CREATE INDEX idx_backlinks_discovered_at ON backlinks(discovered_at);

-- Content table
CREATE INDEX idx_content_goal_id ON content(goal_id);
CREATE INDEX idx_content_status ON content(status);
CREATE INDEX idx_content_published_at ON content(published_at);

-- Competitors table
CREATE INDEX idx_competitors_goal_id ON competitors(goal_id);
CREATE INDEX idx_competitors_last_analyzed_at ON competitors(last_analyzed_at);

-- Brand Mentions table
CREATE INDEX idx_brand_mentions_user_id ON brand_mentions(user_id);
CREATE INDEX idx_brand_mentions_discovered_at ON brand_mentions(discovered_at);
CREATE INDEX idx_brand_mentions_sentiment ON brand_mentions(sentiment);

-- Analytics Metrics table
CREATE INDEX idx_analytics_metrics_goal_id ON analytics_metrics(goal_id);
CREATE INDEX idx_analytics_metrics_recorded_at ON analytics_metrics(recorded_at);
CREATE INDEX idx_analytics_metrics_metric_type ON analytics_metrics(metric_type);
```

### 5.2 Apply Indexes

Run the index creation script:

```bash
psql "postgresql://[user]:[password]@[host]/[database]?sslmode=require" < database/indexes.sql
```

### 5.3 Monitor Index Performance

```sql
-- Check index usage
SELECT schemaname, tablename, indexname, idx_scan, idx_tup_read, idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- Check missing indexes
SELECT * FROM pg_stat_user_tables
WHERE seq_scan > idx_scan;
```

## Step 6: Set Up Automated Backups

### 6.1 Neon Automatic Backups

Neon provides automatic backups:
- **Daily full backups**: Retained for 7 days
- **Hourly incremental backups**: Retained for 24 hours
- **Point-in-time recovery**: Available for 7 days

### 6.2 Enable Backups in Neon Console

1. Go to project settings
2. Under "Backups", verify backups are enabled (default: ON)
3. Configure retention period (default: 7 days)

### 6.3 Manual Backup

To create a manual backup:

```bash
# Using pg_dump
pg_dump "postgresql://[user]:[password]@[host]/[database]?sslmode=require" > backup_$(date +%Y%m%d_%H%M%S).sql

# Compress backup
gzip backup_*.sql
```

### 6.4 Backup to S3 (Optional)

For additional redundancy, backup to Cloudflare R2 or AWS S3:

```bash
#!/bin/bash
# backup_to_s3.sh

DATABASE_URL="postgresql://[user]:[password]@[host]/[database]?sslmode=require"
BACKUP_FILE="backup_$(date +%Y%m%d_%H%M%S).sql"
S3_BUCKET="s3://your-bucket/backups/"

# Create backup
pg_dump "$DATABASE_URL" | gzip > "$BACKUP_FILE.gz"

# Upload to S3
aws s3 cp "$BACKUP_FILE.gz" "$S3_BUCKET"

# Clean up local backup
rm "$BACKUP_FILE.gz"

echo "Backup completed: $BACKUP_FILE.gz"
```

### 6.5 Restore from Backup

```bash
# Restore from backup file
psql "postgresql://[user]:[password]@[host]/[database]?sslmode=require" < backup_20240101_120000.sql

# Or restore from compressed backup
gunzip -c backup_20240101_120000.sql.gz | psql "postgresql://[user]:[password]@[host]/[database]?sslmode=require"
```

## Step 7: Test Connection from Railway Backend

### 7.1 Create Test Script

Create `scripts/test_db_connection.py`:

```python
import os
import psycopg2
from psycopg2 import sql

def test_connection():
    """Test database connection"""
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("ERROR: DATABASE_URL environment variable not set")
        return False
    
    try:
        # Connect to database
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # Test query
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"✓ Connected to PostgreSQL: {version[0]}")
        
        # Check tables
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        tables = cursor.fetchall()
        print(f"✓ Found {len(tables)} tables:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # Check indexes
        cursor.execute("""
            SELECT indexname 
            FROM pg_indexes 
            WHERE schemaname = 'public'
            ORDER BY indexname
        """)
        indexes = cursor.fetchall()
        print(f"✓ Found {len(indexes)} indexes")
        
        cursor.close()
        conn.close()
        
        print("\n✓ Database connection test PASSED")
        return True
        
    except Exception as e:
        print(f"✗ Database connection test FAILED: {e}")
        return False

if __name__ == "__main__":
    test_connection()
```

### 7.2 Run Test

```bash
export DATABASE_URL="postgresql://[user]:[password]@[host]/[database]?sslmode=require"
python scripts/test_db_connection.py
```

### 7.3 Configure Railway Environment Variables

In Railway dashboard:
1. Go to your project
2. Click "Variables"
3. Add environment variable:
   - **Key**: `DATABASE_URL`
   - **Value**: Your Neon connection string (pooled endpoint)
4. Deploy

## Step 8: Document Connection String and Credentials

### 8.1 Create `.env.example`

```bash
# Database Configuration
DATABASE_URL=postgresql://user:password@host/database?sslmode=require
DATABASE_POOL_URL=postgresql://user:password@host-pooler/database?sslmode=require

# Neon Project Details
NEON_PROJECT_ID=your_project_id
NEON_API_KEY=your_api_key

# Backup Configuration
BACKUP_ENABLED=true
BACKUP_SCHEDULE=0 2 * * * # Daily at 2 AM UTC
BACKUP_RETENTION_DAYS=7
```

### 8.2 Create Credentials Document

Create `docs/DATABASE_CREDENTIALS.md`:

```markdown
# Database Credentials

## Neon Project

- **Project ID**: [Your Project ID]
- **Project Name**: ai-seo-agent-saas
- **Region**: [Your Region]
- **PostgreSQL Version**: 15

## Connection Strings

### Direct Connection (Development)
```
postgresql://[user]:[password]@[host]/[database]?sslmode=require
```

### Pooled Connection (Production/Railway)
```
postgresql://[user]:[password]@[host]-pooler/[database]?sslmode=require
```

## Credentials

- **Username**: [Your Username]
- **Password**: [Your Password]
- **Database**: seo_platform

## Backup Information

- **Backup Retention**: 7 days
- **Backup Frequency**: Daily (full) + Hourly (incremental)
- **Last Backup**: [Date/Time]
- **Backup Location**: Neon managed storage

## Important Notes

1. Always use the pooled connection string for Railway backend
2. Keep credentials secure - never commit to version control
3. Rotate credentials regularly
4. Monitor backup status in Neon console
```

## Verification Checklist

- [ ] Neon account created
- [ ] Project created in Neon
- [ ] Connection pooling enabled
- [ ] Database schema created (10 entities)
- [ ] All indexes created
- [ ] Alembic migrations configured
- [ ] Automated backups enabled
- [ ] Connection tested from local machine
- [ ] Connection tested from Railway backend
- [ ] Credentials documented securely
- [ ] Environment variables configured in Railway
- [ ] Backup restoration tested

## Troubleshooting

### Connection Refused

**Problem**: `psycopg2.OperationalError: could not connect to server`

**Solution**:
1. Verify connection string is correct
2. Check IP whitelist in Neon console (should be open for Railway)
3. Ensure SSL mode is set to `require`
4. Test with psql directly

### Connection Pool Exhausted

**Problem**: `FATAL: remaining connection slots are reserved for non-replication superuser connections`

**Solution**:
1. Use pooled connection string (with `-pooler` in hostname)
2. Reduce connection pool size in application
3. Implement connection pooling in application (e.g., SQLAlchemy pool)

### Slow Queries

**Problem**: Queries taking >1 second

**Solution**:
1. Check if indexes are created: `SELECT * FROM pg_stat_user_indexes`
2. Analyze query plan: `EXPLAIN ANALYZE SELECT ...`
3. Add missing indexes based on query patterns
4. Consider query optimization

### Backup Issues

**Problem**: Backups not running

**Solution**:
1. Check backup status in Neon console
2. Verify backup retention settings
3. Check available storage space
4. Contact Neon support if issue persists

## Next Steps

1. Set up FastAPI project structure (Task 1.5)
2. Create SQLAlchemy models (Task 1.6)
3. Implement database migrations (Task 1.6)
4. Set up authentication system (Task 1.7)

## References

- [Neon Documentation](https://neon.tech/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [PgBouncer Documentation](https://www.pgbouncer.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
