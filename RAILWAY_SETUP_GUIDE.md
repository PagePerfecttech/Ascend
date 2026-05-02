# Railway Backend Deployment Setup Guide

## Overview

This comprehensive guide provides step-by-step instructions for deploying the AI SEO Agent SaaS backend to Railway with full integration of Neon PostgreSQL, Cloudflare R2 storage, monitoring, logging, and auto-scaling.

**Deployment Architecture:**
```
GitHub Repository
    ↓
Railway Webhook
    ↓
Docker Build
    ↓
Health Checks
    ↓
Production Deployment
    ↓
Monitoring & Alerts
```

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Railway Account Setup](#railway-account-setup)
3. [GitHub Integration](#github-integration)
4. [Environment Variables Configuration](#environment-variables-configuration)
5. [Database Migration](#database-migration)
6. [Custom Domain Configuration](#custom-domain-configuration)
7. [Monitoring and Logging Setup](#monitoring-and-logging-setup)
8. [Auto-Scaling Configuration](#auto-scaling-configuration)
9. [Deployment Pipeline Testing](#deployment-pipeline-testing)
10. [Troubleshooting](#troubleshooting)
11. [Rollback Procedures](#rollback-procedures)

---

## Prerequisites

Before starting, ensure you have:

- [ ] Railway account (https://railway.app) - Free tier available
- [ ] GitHub account with repository access
- [ ] Neon PostgreSQL database (from Task 1.1)
- [ ] Cloudflare R2 bucket (from Task 1.2)
- [ ] Docker installed locally (for testing)
- [ ] Railway CLI installed (`npm install -g @railway/cli`)
- [ ] Git configured with SSH keys
- [ ] Domain name (for custom domain configuration)

### Install Railway CLI

```bash
# macOS
brew install railway

# Linux
curl -L https://railway.app/install.sh | bash

# Windows (via npm)
npm install -g @railway/cli

# Verify installation
railway --version
```

---

## Railway Account Setup

### Step 1: Create Railway Account

1. Go to https://railway.app
2. Click "Start Free"
3. Sign up with GitHub (recommended for easier integration)
4. Authorize Railway to access your GitHub account
5. Complete email verification

### Step 2: Create New Project

1. In Railway dashboard, click "New Project"
2. Select "Deploy from GitHub"
3. Authorize Railway to access your GitHub repositories
4. Select your repository containing the AI SEO Agent code
5. Click "Deploy"

### Step 3: Configure Project Settings

1. Go to project settings
2. Set project name: `ai-seo-agent-saas`
3. Set environment: `production`
4. Enable auto-deploy on push
5. Save settings

---

## GitHub Integration

### Step 1: Connect GitHub Repository

1. In Railway dashboard, go to "Settings"
2. Click "GitHub Integration"
3. Select your repository
4. Choose deployment branch (typically `main`)
5. Enable "Auto Deploy on Push"

### Step 2: Configure Deployment Triggers

1. Go to "Deployments" tab
2. Configure deployment settings:
   - **Auto Deploy**: Enabled
   - **Deploy on Push**: Enabled
   - **Branch**: `main`
   - **Root Directory**: `backend` (if backend is in subdirectory)

### Step 3: Set Up Deployment Notifications

1. Go to "Settings" → "Notifications"
2. Enable notifications for:
   - Deployment started
   - Deployment succeeded
   - Deployment failed
3. Configure notification channels (email, Slack, etc.)

### Step 4: Test GitHub Integration

1. Make a small change to your repository
2. Push to main branch
3. Watch deployment in Railway dashboard
4. Verify deployment completes successfully

---

## Environment Variables Configuration

### Step 1: Access Environment Variables

1. In Railway dashboard, select your backend service
2. Go to "Variables" tab
3. Click "Add Variable"

### Step 2: Configure Application Variables

Add the following variables:

```
# Application Configuration
APP_NAME=AI SEO Agent SaaS
APP_VERSION=1.0.0
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Server Configuration
HOST=0.0.0.0
PORT=$PORT  # Railway provides this automatically

# Security
SECRET_KEY=<generate-strong-random-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

**Generate SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Step 3: Configure Database Variables

Add Neon database connection:

```
# Database (from Neon)
DATABASE_URL=postgresql://user:password@host:6432/ai_seo_agent?sslmode=require
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
DATABASE_POOL_TIMEOUT=30
DATABASE_POOL_RECYCLE=3600
```

**Get DATABASE_URL from Neon:**
1. Go to Neon console
2. Select your project
3. Go to "Connection string"
4. Copy the connection string
5. Paste into Railway variables

### Step 4: Configure Redis Variables (Optional)

If using Redis for caching:

```
REDIS_URL=redis://localhost:6379
REDIS_CACHE_TTL=3600
```

### Step 5: Configure CORS Variables

```
CORS_ORIGINS=["https://yourdomain.com","https://www.yourdomain.com"]
CORS_ALLOW_CREDENTIALS=true
CORS_ALLOW_METHODS=["GET","POST","PUT","DELETE","OPTIONS"]
CORS_ALLOW_HEADERS=["*"]
```

### Step 6: Configure Google APIs Variables

```
GOOGLE_CREDENTIALS_JSON=<your-service-account-json>
GOOGLE_SEARCH_CONSOLE_SITE_URL=https://yourdomain.com
```

**Get GOOGLE_CREDENTIALS_JSON:**
1. Go to Google Cloud Console
2. Create service account
3. Download JSON key
4. Copy entire JSON content
5. Paste into Railway variable

### Step 7: Configure Cloudflare R2 Variables

```
R2_ACCOUNT_ID=<your-account-id>
R2_ACCESS_KEY_ID=<your-access-key>
R2_SECRET_ACCESS_KEY=<your-secret-key>
R2_BUCKET_NAME=aiseo
R2_ENDPOINT=https://<account-id>.r2.cloudflarestorage.com
R2_CUSTOM_DOMAIN=https://cdn.yourdomain.com
R2_REGION=auto
```

**Get R2 credentials:**
1. Go to Cloudflare Dashboard
2. Select R2
3. Go to "Settings"
4. Create API token
5. Copy credentials

### Step 8: Configure LLM Variables

```
OPENAI_API_KEY=sk-<your-key>
ANTHROPIC_API_KEY=sk-ant-<your-key>
LLM_DEFAULT_MODEL=gpt-4
LLM_CACHE_TTL=86400
```

### Step 9: Configure Caching Variables

```
CACHE_TTL_RANKING_DATA=3600
CACHE_TTL_TRAFFIC_DATA=21600
CACHE_TTL_CAMPAIGN_DATA=86400
```

### Step 10: Configure Retry Logic

```
MAX_RETRIES=5
INITIAL_RETRY_DELAY=1.0
MAX_RETRY_DELAY=16.0
```

### Step 11: Verify All Variables

1. Go to "Variables" tab
2. Verify all variables are set
3. Check for any missing required variables
4. Save configuration

---

## Database Migration

### Step 1: Run Initial Migration

After deployment, run database migrations:

```bash
# Via Railway CLI
railway run alembic upgrade head

# Or via SSH
railway shell
cd backend
alembic upgrade head
exit
```

### Step 2: Verify Migration Status

```bash
# Check current migration
railway run alembic current

# View migration history
railway run alembic history
```

### Step 3: Verify Database Schema

```bash
# Connect to database
railway run psql $DATABASE_URL

# List tables
\dt

# Verify specific table
\d users

# Exit
\q
```

### Step 4: Seed Initial Data (Optional)

```bash
# If you have a seed script
railway run python backend/scripts/seed_data.py
```

### Step 5: Test Database Connection

```bash
# Test connection
railway run python -c "
from app.core.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text('SELECT 1'))
    print('Database connection successful')
"
```

---

## Custom Domain Configuration

### Step 1: Add Custom Domain in Railway

1. In Railway dashboard, select your backend service
2. Go to "Settings" tab
3. Scroll to "Domains"
4. Click "Add Custom Domain"
5. Enter your domain (e.g., `api.yourdomain.com`)
6. Click "Add"

### Step 2: Configure DNS Records

Railway will provide DNS configuration:

1. Copy the provided DNS record
2. Go to your domain registrar (GoDaddy, Namecheap, etc.)
3. Add CNAME record:
   - **Name**: `api` (or your subdomain)
   - **Type**: `CNAME`
   - **Value**: `<railway-provided-domain>`
4. Save DNS changes
5. Wait for DNS propagation (5-30 minutes)

### Step 3: Verify Custom Domain

```bash
# Test custom domain
curl https://api.yourdomain.com/health

# Should return:
# {"status":"healthy","app":"AI SEO Agent SaaS","version":"1.0.0"}
```

### Step 4: Configure SSL/TLS

Railway automatically provides SSL/TLS:

1. Verify SSL certificate is active
2. Test HTTPS connection
3. Check certificate details

```bash
# Check SSL certificate
openssl s_client -connect api.yourdomain.com:443
```

### Step 5: Update CORS Configuration

Update CORS_ORIGINS variable to include custom domain:

```
CORS_ORIGINS=["https://api.yourdomain.com","https://yourdomain.com"]
```

---

## Monitoring and Logging Setup

### Step 1: Configure Health Checks

1. In Railway dashboard, go to "Settings"
2. Configure health check:
   - **Health Check URL**: `/health`
   - **Interval**: 30 seconds
   - **Timeout**: 10 seconds
   - **Healthy Threshold**: 2
   - **Unhealthy Threshold**: 3

### Step 2: Test Health Endpoints

```bash
# Basic health check
curl https://api.yourdomain.com/health

# Database health check
curl https://api.yourdomain.com/health/db

# Full health check
curl https://api.yourdomain.com/health/full

# Tables check
curl https://api.yourdomain.com/health/db/tables

# Records check
curl https://api.yourdomain.com/health/db/records
```

### Step 3: View Application Logs

1. In Railway dashboard, select your service
2. Go to "Logs" tab
3. View real-time logs
4. Filter by log level (INFO, ERROR, WARNING)
5. Search for specific keywords

### Step 4: Configure Log Retention

1. Go to "Settings" tab
2. Set log retention period:
   - Development: 7 days
   - Production: 30 days
3. Save settings

### Step 5: Set Up Monitoring Metrics

1. Go to "Monitoring" tab
2. Enable monitoring for:
   - CPU usage
   - Memory usage
   - Network I/O
   - Deployment status
   - Request count
   - Error rate

### Step 6: Configure Alerts

1. Go to "Alerts" tab
2. Create alerts for:
   - High CPU usage (>80%)
   - High memory usage (>80%)
   - Deployment failures
   - Health check failures
   - Error rate (>5%)
3. Configure notification channels

### Step 7: Integrate with External Monitoring

For advanced monitoring, integrate with:

- **Datadog**: https://docs.railway.app/integrations/datadog
- **New Relic**: https://docs.railway.app/integrations/newrelic
- **Sentry**: https://docs.railway.app/integrations/sentry

---

## Auto-Scaling Configuration

### Step 1: Configure Auto-Scaling Rules

1. In Railway dashboard, go to "Settings"
2. Configure scaling:
   - **Min Instances**: 1
   - **Max Instances**: 3
   - **CPU Threshold**: 70%
   - **Memory Threshold**: 80%
   - **Scale Up Cooldown**: 60 seconds
   - **Scale Down Cooldown**: 300 seconds

### Step 2: Monitor Scaling Events

1. Go to "Deployments" tab
2. View scaling history
3. Check scaling metrics
4. Verify scaling is working correctly

### Step 3: Test Auto-Scaling

```bash
# Generate load to trigger scaling
for i in {1..1000}; do
  curl https://api.yourdomain.com/health &
done
wait

# Monitor scaling in Railway dashboard
# Should see instances increase as load increases
```

### Step 4: Configure Resource Limits

1. Go to "Settings"
2. Set resource limits:
   - **CPU**: 1000m (1 CPU)
   - **Memory**: 512Mi (512MB)
3. Adjust based on performance testing

### Step 5: Monitor Resource Usage

```bash
# Check current resource usage
railway logs --service backend --tail 100

# Monitor database connections
curl https://api.yourdomain.com/health/db/connections

# Check database size
curl https://api.yourdomain.com/health/db/sizes
```

---

## Deployment Pipeline Testing

### Step 1: Test Local Deployment

```bash
# Build Docker image locally
docker build -t ai-seo-agent-saas:latest .

# Run container locally
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql://..." \
  -e ENVIRONMENT="development" \
  --name test-container \
  ai-seo-agent-saas:latest

# Test health endpoint
curl http://localhost:8000/health

# Stop container
docker stop test-container
docker rm test-container
```

### Step 2: Test Staging Deployment

1. Create staging environment in Railway
2. Deploy to staging
3. Run smoke tests
4. Verify all endpoints
5. Check database connectivity
6. Test external integrations

### Step 3: Test Production Deployment

1. Deploy to production
2. Run health checks
3. Verify custom domain
4. Test API endpoints
5. Monitor logs and metrics
6. Verify auto-scaling

### Step 4: Test Rollback Procedure

1. Deploy a test version
2. Verify deployment
3. Rollback to previous version
4. Verify rollback successful
5. Document rollback time

### Step 5: Test Disaster Recovery

1. Simulate database failure
2. Verify failover works
3. Test backup restoration
4. Verify data integrity
5. Document recovery time

---

## Troubleshooting

### Deployment Fails

**Problem**: Deployment fails during build

**Solution**:
1. Check build logs in Railway dashboard
2. Verify `Dockerfile` is correct
3. Check for syntax errors in code
4. Verify all dependencies in `pyproject.toml`
5. Test build locally: `docker build -t test .`

### Database Connection Error

**Problem**: `psql: error: could not connect to server`

**Solution**:
1. Verify DATABASE_URL is correct
2. Check Neon project status
3. Verify SSL mode is set to `require`
4. Test connection locally
5. Check firewall/network settings

### Health Check Fails

**Problem**: Health check endpoint returns error

**Solution**:
1. Check database connection
2. Verify all tables exist
3. Check application logs
4. Verify environment variables
5. Test endpoint locally

### High Memory Usage

**Problem**: Service uses too much memory

**Solution**:
1. Check for memory leaks in code
2. Reduce connection pool size
3. Enable caching
4. Optimize database queries
5. Increase memory limit

### Slow API Response

**Problem**: API responses are slow

**Solution**:
1. Check database query performance
2. Enable caching
3. Optimize database indexes
4. Check network latency
5. Monitor CPU usage

### Custom Domain Not Working

**Problem**: Custom domain returns 404 or connection error

**Solution**:
1. Verify DNS records are correct
2. Wait for DNS propagation
3. Check SSL certificate
4. Verify domain in Railway settings
5. Test with Railway-provided domain first

---

## Rollback Procedures

### Step 1: Identify Previous Deployment

1. Go to "Deployments" tab
2. Find previous successful deployment
3. Note deployment ID and timestamp

### Step 2: Rollback to Previous Version

```bash
# Via Railway CLI
railway rollback <deployment-id>

# Or via dashboard:
# 1. Go to "Deployments" tab
# 2. Select previous deployment
# 3. Click "Rollback"
# 4. Confirm rollback
```

### Step 3: Verify Rollback

1. Check deployment status
2. Test health endpoints
3. Verify API functionality
4. Monitor logs for errors
5. Check metrics

### Step 4: Investigate Issue

1. Review deployment logs
2. Check code changes
3. Identify root cause
4. Fix issue
5. Test locally before redeploying

### Step 5: Redeploy Fixed Version

1. Fix code issue
2. Push to GitHub
3. Verify deployment
4. Test all endpoints
5. Monitor for errors

---

## Deployment Checklist

Before deploying to production:

- [ ] All environment variables configured
- [ ] Database migrations tested locally
- [ ] Health check endpoints working
- [ ] SSL/TLS configured
- [ ] Custom domain configured
- [ ] Backups configured
- [ ] Monitoring enabled
- [ ] Alerts configured
- [ ] Rollback procedure documented
- [ ] Team trained on deployment process
- [ ] Disaster recovery plan in place
- [ ] Load testing completed
- [ ] Security audit passed
- [ ] Performance benchmarks met
- [ ] Documentation updated

---

## Post-Deployment Tasks

### Step 1: Monitor Initial Deployment

1. Watch logs for errors
2. Monitor metrics
3. Test all endpoints
4. Verify database connectivity
5. Check external integrations

### Step 2: Performance Baseline

1. Record baseline metrics
2. Document response times
3. Note resource usage
4. Establish performance targets
5. Set up performance alerts

### Step 3: Security Verification

1. Verify SSL/TLS working
2. Check authentication
3. Test authorization
4. Verify secrets are secure
5. Run security scan

### Step 4: Team Communication

1. Notify team of deployment
2. Share deployment details
3. Provide access information
4. Document known issues
5. Schedule follow-up review

### Step 5: Documentation Update

1. Update deployment guide
2. Document configuration
3. Record lessons learned
4. Update runbooks
5. Share with team

---

## References

- [Railway Documentation](https://docs.railway.app)
- [Railway CLI Reference](https://docs.railway.app/cli/commands)
- [Neon Documentation](https://neon.tech/docs)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [PostgreSQL Connection Pooling](https://www.postgresql.org/docs/current/runtime-config-connection.html)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)

---

## Support and Escalation

### Getting Help

1. Check Railway documentation
2. Review application logs
3. Test locally with Docker
4. Check GitHub issues
5. Contact Railway support

### Escalation Path

1. **Level 1**: Check logs and documentation
2. **Level 2**: Test locally and verify configuration
3. **Level 3**: Contact Railway support
4. **Level 4**: Contact Neon support (for database issues)
5. **Level 5**: Contact Cloudflare support (for R2 issues)

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready
