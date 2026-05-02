# Neon DB Quick Start Guide

## 5-Minute Setup

### Step 1: Create Neon Project (2 minutes)

1. Go to https://neon.tech
2. Sign up or log in
3. Click "New Project"
4. Configure:
   - Name: `ai-seo-agent-saas`
   - Database: `ai_seo_agent`
   - Region: Closest to your deployment
5. Copy connection string

### Step 2: Configure Backend (2 minutes)

```bash
# Set environment variable
export DATABASE_URL="postgresql://user:password@host:6432/ai_seo_agent?sslmode=require"

# Or add to .env file
echo "DATABASE_URL=postgresql://user:password@host:6432/ai_seo_agent?sslmode=require" >> backend/.env
```

### Step 3: Apply Migrations (1 minute)

```bash
cd backend
alembic upgrade head
```

### Step 4: Test Connection

```bash
python test_neon_connection.py
```

## Common Commands

### Test Connection

```bash
# Full test suite
python backend/test_neon_connection.py

# Quick test
psql $DATABASE_URL -c "SELECT 1"
```

### Check Database Status

```bash
# Via health endpoints
curl http://localhost:8000/health/db
curl http://localhost:8000/health/db/tables
curl http://localhost:8000/health/db/records

# Via psql
psql $DATABASE_URL -c "SELECT COUNT(*) FROM users;"
```

### Run Migrations

```bash
# Apply all migrations
alembic upgrade head

# Check current version
alembic current

# View history
alembic history

# Rollback one migration
alembic downgrade -1
```

### Backup Database

```bash
# Manual backup
bash backend/scripts/backup_neon.sh

# Setup automated backups
sudo bash backend/scripts/cron_backup_setup.sh
```

### Monitor Performance

```bash
# Check active connections
curl http://localhost:8000/health/db/connections

# Check database size
curl http://localhost:8000/health/db/sizes

# Check slow queries
psql $DATABASE_URL -c "
SELECT query, calls, mean_time FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;
"
```

## Troubleshooting

### Connection Refused

```bash
# Verify connection string
echo $DATABASE_URL

# Test with psql
psql $DATABASE_URL -c "SELECT 1"

# Check Neon project status
# Go to https://neon.tech and verify project is active
```

### SSL Certificate Error

```bash
# Ensure sslmode=require in connection string
echo $DATABASE_URL | grep "sslmode=require"

# Update SSL certificates
pip install --upgrade certifi
```

### Migration Fails

```bash
# Check migration status
alembic current

# View migration file
cat backend/migrations/versions/001_initial_migration.py

# Check database permissions
psql $DATABASE_URL -c "SELECT current_user;"
```

### Health Check Fails

```bash
# Check if FastAPI is running
curl http://localhost:8000/health/

# Check database connection
curl http://localhost:8000/health/db

# View application logs
# Check terminal where FastAPI is running
```

## Environment Variables

### Required

```bash
DATABASE_URL=postgresql://user:password@host:6432/ai_seo_agent?sslmode=require
```

### Optional

```bash
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_POOL_RECYCLE=3600
```

## Health Check Endpoints

```bash
# Basic health
curl http://localhost:8000/health/

# Database connection
curl http://localhost:8000/health/db

# All tables exist
curl http://localhost:8000/health/db/tables

# Indexes created
curl http://localhost:8000/health/db/indexes

# Active connections
curl http://localhost:8000/health/db/connections

# Database size
curl http://localhost:8000/health/db/sizes

# Record counts
curl http://localhost:8000/health/db/records

# Full diagnostics
curl http://localhost:8000/health/full
```

## Database Entities

All 10 entities are created:

1. **users** - User accounts
2. **seo_goals** - SEO goals and targets
3. **ai_agents** - AI agent instances
4. **execution_logs** - Agent execution history
5. **ranking_records** - Keyword rankings
6. **backlinks** - Backlink data
7. **content** - Generated content
8. **competitors** - Competitor data
9. **brand_mentions** - Brand mentions
10. **analytics_metrics** - Analytics data

## Indexes

40+ indexes created for performance:

- User authentication queries
- Goal filtering and status
- Ranking queries by keyword/location
- Time-series queries
- Metric aggregation

## Backups

### Automatic (Neon)

- Daily full backups
- 7-day retention (free) or 30 days (paid)
- Point-in-time recovery

### Manual

```bash
# Create backup
bash backend/scripts/backup_neon.sh

# Setup cron
sudo bash backend/scripts/cron_backup_setup.sh

# Restore backup
gunzip -c backup.sql.gz | psql $DATABASE_URL
```

## Next Steps

1. ✅ Create Neon project
2. ✅ Configure backend
3. ✅ Apply migrations
4. ✅ Test connection
5. → Deploy to Railway
6. → Configure monitoring
7. → Setup backups

## Documentation

- **Full Setup Guide**: `NEON_DB_SETUP.md`
- **Railway Deployment**: `RAILWAY_DEPLOYMENT.md`
- **Verification Checklist**: `TASK_1_1_VERIFICATION_CHECKLIST.md`
- **Task Summary**: `TASK_1_1_NEON_DB_SETUP_SUMMARY.md`

## Support

- [Neon Documentation](https://neon.tech/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

**Ready to deploy?** Follow the 5-minute setup above, then check `RAILWAY_DEPLOYMENT.md` for production deployment.

