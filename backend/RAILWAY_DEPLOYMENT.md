# Railway Backend Deployment Guide

## Overview

This guide provides step-by-step instructions for deploying the AI SEO Agent SaaS backend to Railway with Neon database integration.

## Prerequisites

- Railway account (https://railway.app)
- GitHub repository with backend code
- Neon database project and connection string
- Docker (for local testing)

## Part 1: Railway Project Setup

### Step 1: Create Railway Project

1. Go to https://railway.app
2. Click "New Project"
3. Select "Deploy from GitHub"
4. Authorize Railway to access your GitHub account
5. Select your repository
6. Click "Deploy"

### Step 2: Configure Environment Variables

In Railway dashboard:

1. Go to your project
2. Click on the backend service
3. Go to "Variables" tab
4. Add the following environment variables:

```
# Application
APP_NAME=AI SEO Agent SaaS
APP_VERSION=1.0.0
DEBUG=False
ENVIRONMENT=production

# Server
HOST=0.0.0.0
PORT=8000

# Database (from Neon)
DATABASE_URL=postgresql://user:password@host:6432/ai_seo_agent?sslmode=require
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_POOL_RECYCLE=3600

# Redis (optional, for caching)
REDIS_URL=redis://localhost:6379

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ORIGINS=["https://your-frontend-domain.com"]

# Logging
LOG_LEVEL=INFO

# Google APIs
GOOGLE_CREDENTIALS_JSON={"type":"service_account",...}

# LLM Configuration
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
LLM_DEFAULT_MODEL=gpt-4
LLM_CACHE_TTL=86400
```

### Step 3: Configure Build Settings

1. In Railway dashboard, go to "Settings" tab
2. Configure build settings:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Root Directory**: `backend`

### Step 4: Configure Custom Domain

1. Go to "Settings" tab
2. Click "Add Custom Domain"
3. Enter your domain (e.g., `api.yourdomain.com`)
4. Configure DNS records as instructed by Railway

## Part 2: Database Migration on Railway

### Step 1: Run Migrations

After deployment, run database migrations:

```bash
# Via Railway CLI
railway run alembic upgrade head

# Or via SSH (if available)
ssh into-railway-container
cd backend
alembic upgrade head
```

### Step 2: Verify Schema

```bash
# Check migration status
railway run alembic current

# Verify tables
railway run python -c "
from app.core.database import engine
from sqlalchemy import inspect
inspector = inspect(engine)
print('Tables:', inspector.get_table_names())
"
```

### Step 3: Seed Initial Data (Optional)

```bash
# Run seed script if available
railway run python backend/scripts/seed_data.py
```

## Part 3: Health Checks and Monitoring

### Step 1: Configure Health Checks

In Railway dashboard:

1. Go to "Settings" tab
2. Configure health check:
   - **Health Check URL**: `/health/db`
   - **Interval**: 30 seconds
   - **Timeout**: 10 seconds
   - **Healthy Threshold**: 2
   - **Unhealthy Threshold**: 3

### Step 2: Test Health Endpoints

```bash
# Basic health check
curl https://your-api.railway.app/health/

# Database health check
curl https://your-api.railway.app/health/db

# Full health check
curl https://your-api.railway.app/health/full

# Tables check
curl https://your-api.railway.app/health/db/tables

# Records check
curl https://your-api.railway.app/health/db/records
```

### Step 3: Monitor Logs

In Railway dashboard:

1. Go to your service
2. Click "Logs" tab
3. View real-time logs
4. Filter by log level (INFO, ERROR, WARNING)

## Part 4: Auto-Deployment Configuration

### Step 1: GitHub Integration

Railway automatically deploys when you push to your repository:

1. Go to "Settings" tab
2. Configure deployment triggers:
   - **Auto Deploy**: Enabled
   - **Deploy on Push**: Enabled
   - **Branch**: main (or your default branch)

### Step 2: Deployment Workflow

```
Code Push to GitHub
    ↓
Railway Webhook Triggered
    ↓
Build Docker Image
    ↓
Run Tests (if configured)
    ↓
Deploy to Production
    ↓
Health Checks
    ↓
Deployment Complete
```

### Step 3: Rollback Procedure

If deployment fails:

1. Go to "Deployments" tab
2. Select previous successful deployment
3. Click "Rollback"
4. Confirm rollback

## Part 5: Scaling and Performance

### Step 1: Configure Auto-Scaling

In Railway dashboard:

1. Go to "Settings" tab
2. Configure scaling:
   - **Min Instances**: 1
   - **Max Instances**: 3
   - **CPU Threshold**: 70%
   - **Memory Threshold**: 80%

### Step 2: Monitor Performance

```bash
# Check CPU and memory usage
railway logs --service backend

# Monitor database connections
curl https://your-api.railway.app/health/db/connections

# Check database size
curl https://your-api.railway.app/health/db/sizes
```

### Step 3: Optimize Database Queries

Monitor slow queries:

```bash
# Via Railway CLI
railway run psql $DATABASE_URL -c "
SELECT query, calls, mean_time FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;
"
```

## Part 6: Backup and Disaster Recovery

### Step 1: Configure Automated Backups

Neon provides automatic backups. To verify:

1. Go to Neon console
2. Select your project
3. Go to "Backups" section
4. Verify backup schedule

### Step 2: Test Backup Restoration

```bash
# Create test database
railway run psql $DATABASE_URL -c "CREATE DATABASE ai_seo_agent_test;"

# Restore from backup
railway run pg_restore -d ai_seo_agent_test /path/to/backup.sql

# Verify restoration
railway run psql -d ai_seo_agent_test -c "SELECT COUNT(*) FROM users;"
```

### Step 3: Document Recovery Procedures

Create a runbook for disaster recovery:

1. Identify backup location
2. Restore to test database
3. Verify data integrity
4. Restore to production if needed

## Part 7: Monitoring and Alerts

### Step 1: Configure Monitoring

In Railway dashboard:

1. Go to "Monitoring" tab
2. Enable monitoring for:
   - CPU usage
   - Memory usage
   - Network I/O
   - Deployment status

### Step 2: Set Up Alerts

Configure alerts for:

- High CPU usage (>80%)
- High memory usage (>80%)
- Deployment failures
- Health check failures
- Database connection errors

### Step 3: View Metrics

```bash
# CPU and memory usage
railway logs --service backend --tail 100

# Database metrics
curl https://your-api.railway.app/health/db/connections
curl https://your-api.railway.app/health/db/sizes
```

## Part 8: Security Configuration

### Step 1: Environment Variables Security

1. Never commit `.env` files to git
2. Use Railway's secret management
3. Rotate secrets regularly
4. Use strong, random values for SECRET_KEY

### Step 2: SSL/TLS Configuration

Railway automatically provides SSL/TLS:

1. All connections use HTTPS
2. SSL certificates are auto-renewed
3. Custom domains use Let's Encrypt

### Step 3: Database Security

1. Use Neon's SSL mode: `sslmode=require`
2. Restrict database access to Railway service
3. Use strong passwords
4. Enable connection pooling

## Part 9: Troubleshooting

### Deployment Fails

**Problem**: Deployment fails during build

**Solution**:
1. Check build logs in Railway dashboard
2. Verify `requirements.txt` is up to date
3. Check for syntax errors in code
4. Verify environment variables are set

### Database Connection Error

**Problem**: `psql: error: could not connect to server`

**Solution**:
1. Verify DATABASE_URL is correct
2. Check Neon project status
3. Verify SSL mode is set to `require`
4. Check firewall/network settings

### Health Check Fails

**Problem**: Health check endpoint returns error

**Solution**:
1. Check database connection
2. Verify all tables exist
3. Check application logs
4. Verify environment variables

### High Memory Usage

**Problem**: Service uses too much memory

**Solution**:
1. Check for memory leaks in code
2. Reduce connection pool size
3. Enable caching
4. Optimize database queries

## Part 10: Deployment Checklist

Before deploying to production:

- [ ] All environment variables configured
- [ ] Database migrations tested locally
- [ ] Health check endpoints working
- [ ] SSL/TLS configured
- [ ] Backups configured
- [ ] Monitoring enabled
- [ ] Alerts configured
- [ ] Rollback procedure documented
- [ ] Team trained on deployment process
- [ ] Disaster recovery plan in place

## References

- [Railway Documentation](https://docs.railway.app)
- [Railway CLI Reference](https://docs.railway.app/cli/commands)
- [Neon Documentation](https://neon.tech/docs)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [PostgreSQL Connection Pooling](https://www.postgresql.org/docs/current/runtime-config-connection.html)

## Support

For issues or questions:

1. Check Railway documentation
2. Review application logs
3. Test locally with Docker
4. Contact Railway support
5. Check Neon support

