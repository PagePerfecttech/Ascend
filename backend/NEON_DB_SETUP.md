# Neon DB (PostgreSQL Serverless) Setup Guide

## Overview

This document provides comprehensive instructions for setting up and configuring Neon DB (PostgreSQL Serverless) for the AI SEO Agent SaaS Platform. Neon provides a serverless PostgreSQL database with automatic scaling, connection pooling, and built-in backups.

## Prerequisites

- Neon account (free tier available at https://neon.tech)
- Railway account for backend deployment
- PostgreSQL client tools (psql) for testing
- Python 3.11+ with FastAPI backend setup

## Part 1: Neon Account and Project Setup

### Step 1: Create Neon Account

1. Visit https://neon.tech
2. Click "Sign Up" and create an account
3. Verify your email address
4. Complete the onboarding process

### Step 2: Create Neon Project

1. In the Neon console, click "New Project"
2. Configure the project:
   - **Project Name**: `ai-seo-agent-saas`
   - **Database Name**: `ai_seo_agent`
   - **Region**: Select closest to your deployment region (e.g., us-east-1 for Railway)
   - **PostgreSQL Version**: 15 or later (recommended: 16)
3. Click "Create Project"

### Step 3: Get Connection String

1. In the Neon console, navigate to your project
2. Click "Connection string" or "Connection details"
3. Copy the connection string in the format:
   ```
   postgresql://user:password@host:5432/database_name
   ```
4. Note the connection details:
   - **Host**: `host.neon.tech`
   - **Port**: `5432`
   - **Database**: `ai_seo_agent`
   - **User**: `neondb_owner` (or your configured user)
   - **Password**: (securely stored)

### Step 4: Create Additional Roles (Optional)

For production, create separate roles for different purposes:

```sql
-- Connect as admin first
psql "postgresql://neondb_owner:password@host:5432/ai_seo_agent"

-- Create application role
CREATE ROLE app_user WITH LOGIN PASSWORD 'app_password';
GRANT CONNECT ON DATABASE ai_seo_agent TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO app_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO app_user;

-- Create read-only role for analytics
CREATE ROLE analytics_user WITH LOGIN PASSWORD 'analytics_password';
GRANT CONNECT ON DATABASE ai_seo_agent TO analytics_user;
GRANT USAGE ON SCHEMA public TO analytics_user;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO analytics_user;
```

## Part 2: Connection Pooling with PgBouncer

### Why Connection Pooling?

Neon serverless databases have connection limits. PgBouncer provides:
- Connection pooling to reduce connection overhead
- Support for multiple connection modes (session, transaction, statement)
- Automatic connection reuse
- Better performance under high load

### Step 1: Configure PgBouncer in Backend

PgBouncer can be configured in two ways:

#### Option A: Using Neon's Built-in Connection Pooling (Recommended)

Neon provides built-in connection pooling. To use it:

1. In Neon console, go to your project settings
2. Enable "Connection pooling"
3. Select pooling mode:
   - **Session**: Recommended for most applications (default)
   - **Transaction**: For high-concurrency scenarios
   - **Statement**: For maximum connection reuse
4. Copy the pooled connection string (ends with `:6432`)

Example pooled connection string:
```
postgresql://user:password@host:6432/database_name?sslmode=require
```

#### Option B: Self-Hosted PgBouncer (Advanced)

If you need more control, deploy PgBouncer separately:

1. Create `pgbouncer.ini` configuration:

```ini
[databases]
ai_seo_agent = host=host.neon.tech port=5432 dbname=ai_seo_agent

[pgbouncer]
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 25
min_pool_size = 10
reserve_pool_size = 5
reserve_pool_timeout = 3
max_db_connections = 100
max_user_connections = 100
server_lifetime = 3600
server_idle_timeout = 600
```

2. Deploy PgBouncer container (Docker):

```dockerfile
FROM pgbouncer:latest

COPY pgbouncer.ini /etc/pgbouncer/pgbouncer.ini
COPY userlist.txt /etc/pgbouncer/userlist.txt

EXPOSE 6432

CMD ["pgbouncer", "-d", "/etc/pgbouncer/pgbouncer.ini"]
```

### Step 2: Update Backend Configuration

Update `backend/app/core/config.py`:

```python
class Settings(BaseSettings):
    # Database
    DATABASE_URL: str  # Use pooled connection string from Neon
    DATABASE_POOL_SIZE: int = 20  # Reduced for pooled connections
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_POOL_TIMEOUT: int = 30
    DATABASE_POOL_RECYCLE: int = 3600  # Recycle connections after 1 hour
```

Update `backend/app/core/database.py`:

```python
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_timeout=settings.DATABASE_POOL_TIMEOUT,
    pool_recycle=settings.DATABASE_POOL_RECYCLE,
    pool_pre_ping=True,  # Test connections before using
    echo=settings.DEBUG,
)
```

### Step 3: Environment Variables

Update `.env` file:

```bash
# Use Neon's pooled connection string
DATABASE_URL=postgresql://user:password@host:6432/ai_seo_agent?sslmode=require

# Connection pool settings
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_POOL_RECYCLE=3600
```

## Part 3: Database Schema and Migrations

### Step 1: Verify Schema is Created

The database schema has been created via Alembic migrations. To verify:

```bash
cd backend

# Check migration status
alembic current

# View migration history
alembic history
```

### Step 2: Apply Migrations to Neon

```bash
# Set DATABASE_URL to your Neon connection string
export DATABASE_URL="postgresql://user:password@host:6432/ai_seo_agent?sslmode=require"

# Run migrations
alembic upgrade head

# Verify tables were created
psql $DATABASE_URL -c "\dt"
```

### Step 3: Verify All Entities

```bash
psql $DATABASE_URL << EOF
-- List all tables
SELECT tablename FROM pg_tables WHERE schemaname = 'public';

-- Count records in each table
SELECT 'users' as table_name, COUNT(*) as count FROM users
UNION ALL
SELECT 'seo_goals', COUNT(*) FROM seo_goals
UNION ALL
SELECT 'ai_agents', COUNT(*) FROM ai_agents
UNION ALL
SELECT 'execution_logs', COUNT(*) FROM execution_logs
UNION ALL
SELECT 'ranking_records', COUNT(*) FROM ranking_records
UNION ALL
SELECT 'backlinks', COUNT(*) FROM backlinks
UNION ALL
SELECT 'content', COUNT(*) FROM content
UNION ALL
SELECT 'competitors', COUNT(*) FROM competitors
UNION ALL
SELECT 'brand_mentions', COUNT(*) FROM brand_mentions
UNION ALL
SELECT 'analytics_metrics', COUNT(*) FROM analytics_metrics;
EOF
```

## Part 4: Database Indexes

### Verify Indexes

All indexes have been created in the initial migration. To verify:

```bash
psql $DATABASE_URL << EOF
-- List all indexes
SELECT indexname, tablename FROM pg_indexes WHERE schemaname = 'public' ORDER BY tablename;

-- Check index sizes
SELECT 
    schemaname,
    tablename,
    indexname,
    pg_size_pretty(pg_relation_size(indexrelid)) as index_size
FROM pg_stat_user_indexes
ORDER BY pg_relation_size(indexrelid) DESC;
EOF
```

### Index Summary

The following indexes have been created for optimal query performance:

**Users Table**:
- `idx_user_email_active` - For login queries
- `idx_user_subscription_tier` - For subscription filtering
- `idx_user_role` - For role-based access control

**SEO Goals Table**:
- `idx_seo_goal_user_id_status` - For user's active goals
- `idx_seo_goal_status` - For status filtering
- `idx_seo_goal_user_id` - For user lookups

**Ranking Records Table**:
- `idx_ranking_record_goal_id_keyword_location` - For ranking queries
- `idx_ranking_record_goal_id_recorded_at` - For time-series queries
- `idx_ranking_record_keyword_location` - For keyword lookups

**Execution Logs Table**:
- `idx_execution_log_agent_id_status` - For agent status tracking
- `idx_execution_log_goal_id_status` - For goal execution history
- `idx_execution_log_status` - For status filtering

**Analytics Metrics Table**:
- `idx_analytics_metric_goal_id_metric_type` - For metric queries
- `idx_analytics_metric_goal_id_recorded_at` - For time-series queries
- `idx_analytics_metric_metric_type_recorded_at` - For metric type filtering

## Part 5: Automated Backups

### Neon Built-in Backups

Neon provides automatic backups:

1. **Daily Full Backups**: Automatic daily snapshots
2. **Point-in-Time Recovery**: 7-day retention (free tier) or 30 days (paid)
3. **Backup Management**: Via Neon console

To configure backups:

1. Go to Neon console → Project settings
2. Navigate to "Backups" section
3. Configure retention policy:
   - Free tier: 7 days
   - Pro tier: 30 days
   - Enterprise: Custom retention

### Manual Backup Strategy

For additional safety, implement manual backups:

```bash
#!/bin/bash
# backup_neon.sh - Manual backup script

BACKUP_DIR="/backups/neon"
DATABASE_URL="postgresql://user:password@host:6432/ai_seo_agent?sslmode=require"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ai_seo_agent_$TIMESTAMP.sql.gz"

# Create backup directory
mkdir -p $BACKUP_DIR

# Perform backup
pg_dump "$DATABASE_URL" | gzip > "$BACKUP_FILE"

# Verify backup
if [ -f "$BACKUP_FILE" ]; then
    echo "Backup created: $BACKUP_FILE"
    echo "Size: $(du -h $BACKUP_FILE | cut -f1)"
else
    echo "Backup failed!"
    exit 1
fi

# Keep only last 30 backups
cd $BACKUP_DIR
ls -t ai_seo_agent_*.sql.gz | tail -n +31 | xargs rm -f

echo "Backup completed successfully"
```

### Automated Backup with Cron

Add to crontab for daily backups:

```bash
# Daily backup at 2 AM UTC
0 2 * * * /path/to/backup_neon.sh >> /var/log/neon_backup.log 2>&1

# Hourly incremental backup (optional)
0 * * * * /path/to/backup_neon_incremental.sh >> /var/log/neon_backup_incremental.log 2>&1
```

### Backup Verification

Test backup restoration:

```bash
# List backups
ls -lh /backups/neon/

# Restore from backup (to test database)
gunzip -c /backups/neon/ai_seo_agent_20240101_020000.sql.gz | \
  psql "postgresql://user:password@host:6432/ai_seo_agent_test?sslmode=require"

# Verify restored data
psql "postgresql://user:password@host:6432/ai_seo_agent_test?sslmode=require" -c "SELECT COUNT(*) FROM users;"
```

## Part 6: Connection Testing from Railway Backend

### Step 1: Configure Railway Environment

In Railway dashboard:

1. Create new service or use existing backend service
2. Add environment variables:
   ```
   DATABASE_URL=postgresql://user:password@host:6432/ai_seo_agent?sslmode=require
   DATABASE_POOL_SIZE=20
   DATABASE_MAX_OVERFLOW=10
   ```

3. Deploy backend service

### Step 2: Test Connection

Create a test script `backend/test_neon_connection.py`:

```python
"""Test Neon database connection."""

import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def test_connection():
    """Test database connection."""
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print("ERROR: DATABASE_URL not set")
        return False
    
    try:
        # Create engine
        engine = create_engine(
            database_url,
            pool_size=5,
            max_overflow=2,
            pool_pre_ping=True,
        )
        
        # Test connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("✓ Connection successful")
            
        # Test query
        with engine.connect() as connection:
            result = connection.execute(text("SELECT COUNT(*) FROM users"))
            count = result.scalar()
            print(f"✓ Query successful - Users table has {count} records")
        
        # Test transaction
        Session = sessionmaker(bind=engine)
        session = Session()
        try:
            result = session.query(text("SELECT version()")).first()
            print(f"✓ Transaction successful - PostgreSQL version: {result[0]}")
        finally:
            session.close()
        
        print("\n✓ All connection tests passed!")
        return True
        
    except Exception as e:
        print(f"✗ Connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
```

Run the test:

```bash
# Locally
export DATABASE_URL="postgresql://user:password@host:6432/ai_seo_agent?sslmode=require"
python backend/test_neon_connection.py

# In Railway (via logs)
# The test will run during deployment
```

### Step 3: Health Check Endpoint

Add health check endpoint to FastAPI:

```python
# backend/app/routers/health.py

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db

router = APIRouter(prefix="/health", tags=["health"])

@router.get("/")
async def health_check():
    """Basic health check."""
    return {"status": "ok"}

@router.get("/db")
async def db_health_check(db: Session = Depends(get_db)):
    """Database health check."""
    try:
        result = db.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "database": "connected",
            "message": "Database connection successful"
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "message": str(e)
        }

@router.get("/db/tables")
async def db_tables_check(db: Session = Depends(get_db)):
    """Check if all required tables exist."""
    required_tables = [
        'users', 'seo_goals', 'ai_agents', 'execution_logs',
        'ranking_records', 'backlinks', 'content', 'competitors',
        'brand_mentions', 'analytics_metrics'
    ]
    
    try:
        result = db.execute(text("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public'
        """))
        existing_tables = {row[0] for row in result}
        
        missing_tables = set(required_tables) - existing_tables
        
        return {
            "status": "ok" if not missing_tables else "error",
            "required_tables": required_tables,
            "existing_tables": list(existing_tables),
            "missing_tables": list(missing_tables),
            "message": "All tables present" if not missing_tables else f"Missing tables: {missing_tables}"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
```

Add to main FastAPI app:

```python
# backend/main.py

from fastapi import FastAPI
from app.routers import health

app = FastAPI()

# Include health check routes
app.include_router(health.router)

# Other routes...
```

Test endpoints:

```bash
# Basic health check
curl https://your-railway-app.railway.app/health/

# Database health check
curl https://your-railway-app.railway.app/health/db

# Tables check
curl https://your-railway-app.railway.app/health/db/tables
```

## Part 7: Documentation and Credentials

### Connection String Documentation

**Production Connection String** (Neon Pooled):
```
postgresql://neondb_owner:password@host.neon.tech:6432/ai_seo_agent?sslmode=require
```

**Components**:
- **Protocol**: `postgresql://`
- **User**: `neondb_owner`
- **Password**: (stored in Railway secrets)
- **Host**: `host.neon.tech` (Neon endpoint)
- **Port**: `6432` (pooled connection port)
- **Database**: `ai_seo_agent`
- **SSL Mode**: `require` (required for Neon)

### Credentials Management

**Store credentials in Railway secrets**:

1. Go to Railway dashboard
2. Select your project
3. Go to "Variables" tab
4. Add secrets:
   - `DATABASE_URL`: Full connection string
   - `DATABASE_USER`: Username
   - `DATABASE_PASSWORD`: Password
   - `DATABASE_HOST`: Host
   - `DATABASE_PORT`: Port (6432 for pooled)

**Never commit credentials to git**:

```bash
# .gitignore
.env
.env.local
.env.*.local
credentials.json
```

### Monitoring and Maintenance

**Monitor database performance**:

```sql
-- Check active connections
SELECT datname, count(*) FROM pg_stat_activity GROUP BY datname;

-- Check slow queries
SELECT query, calls, mean_time FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;

-- Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) 
FROM pg_tables WHERE schemaname = 'public' 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Check index usage
SELECT schemaname, tablename, indexname, idx_scan 
FROM pg_stat_user_indexes 
ORDER BY idx_scan DESC;
```

## Troubleshooting

### Connection Refused

**Problem**: `psql: error: could not connect to server`

**Solution**:
1. Verify DATABASE_URL is correct
2. Check if Neon project is active
3. Verify SSL mode is set to `require`
4. Check firewall/network settings

### Connection Timeout

**Problem**: `timeout expired`

**Solution**:
1. Increase `DATABASE_POOL_TIMEOUT` in config
2. Check Neon project status
3. Verify network connectivity
4. Check for connection pool exhaustion

### SSL Certificate Error

**Problem**: `SSL: CERTIFICATE_VERIFY_FAILED`

**Solution**:
1. Ensure `sslmode=require` in connection string
2. Update SSL certificates: `pip install --upgrade certifi`
3. For development only: use `sslmode=disable` (not recommended for production)

### Migration Failures

**Problem**: `alembic upgrade head` fails

**Solution**:
1. Check database permissions
2. Verify all tables don't already exist
3. Check migration file syntax
4. Review Alembic logs for details

## Next Steps

1. ✅ Create Neon account and project
2. ✅ Configure connection pooling
3. ✅ Apply database migrations
4. ✅ Verify all entities and indexes
5. ✅ Set up automated backups
6. ✅ Test connection from Railway
7. ✅ Document connection strings and credentials
8. Monitor database performance and optimize as needed

## References

- [Neon Documentation](https://neon.tech/docs)
- [Neon Connection Pooling](https://neon.tech/docs/connect/connection-pooling)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Connection Pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

