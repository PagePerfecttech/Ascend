# Railway Deployment - Quick Reference Guide

## Quick Start (5 Minutes)

### 1. Create Railway Account
```bash
# Go to https://railway.app
# Sign up with GitHub
# Authorize Railway
```

### 2. Connect GitHub Repository
```bash
# In Railway dashboard:
# 1. Click "New Project"
# 2. Select "Deploy from GitHub"
# 3. Select your repository
# 4. Click "Deploy"
```

### 3. Configure Environment Variables
```bash
# In Railway dashboard:
# 1. Select backend service
# 2. Go to "Variables" tab
# 3. Add all required variables from .env.production
# 4. Save
```

### 4. Deploy
```bash
# Automatic: Push to main branch
git push origin main

# Manual: Via Railway CLI
railway up --service backend
```

### 5. Verify
```bash
# Test health endpoint
curl https://api.yourdomain.com/health

# View logs
railway logs --service backend
```

---

## Essential Commands

### Deployment
```bash
# Deploy to production
railway up --service backend

# View deployment status
railway status

# View deployment history
railway deployments

# Rollback to previous version
railway rollback <deployment-id>
```

### Logs & Monitoring
```bash
# View logs (last 100 lines)
railway logs --service backend

# View logs with tail
railway logs --service backend --tail 50

# View logs with grep
railway logs --service backend | grep ERROR

# View real-time logs
railway logs --service backend -f
```

### Database
```bash
# Connect to database
railway run psql $DATABASE_URL

# Run migrations
railway run alembic upgrade head

# Check migration status
railway run alembic current

# Rollback migration
railway run alembic downgrade -1
```

### Variables
```bash
# List all variables
railway variables

# Set variable
railway variables set VARIABLE_NAME value

# Get variable value
railway variables get VARIABLE_NAME
```

### Shell Access
```bash
# Connect to container shell
railway shell

# Run command in container
railway run python -c "print('hello')"

# Run bash command
railway run bash -c "ls -la"
```

---

## Health Check Endpoints

```bash
# Basic health
curl https://api.yourdomain.com/health

# Database health
curl https://api.yourdomain.com/health/db

# Full health check
curl https://api.yourdomain.com/health/full

# Database tables
curl https://api.yourdomain.com/health/db/tables

# Database records
curl https://api.yourdomain.com/health/db/records

# Metrics
curl https://api.yourdomain.com/metrics
```

---

## Common Issues & Solutions

### Deployment Fails
```bash
# Check build logs
railway logs --service backend

# Verify Dockerfile
docker build -t test .

# Check environment variables
railway variables
```

### Database Connection Error
```bash
# Test connection
railway run psql $DATABASE_URL -c "SELECT 1"

# Check connection string
railway variables | grep DATABASE_URL

# Verify Neon project status
# Go to Neon console and check project
```

### Health Check Fails
```bash
# Check logs
railway logs --service backend

# Test health endpoint
curl https://api.yourdomain.com/health

# Check database
railway run psql $DATABASE_URL -c "SELECT COUNT(*) FROM users"
```

### High Memory Usage
```bash
# Check memory usage
railway logs --service backend | grep Memory

# Reduce connection pool
railway variables set DATABASE_POOL_SIZE 10

# Increase memory limit
# Go to Railway dashboard → Settings → Memory Limit
```

### Slow Response Time
```bash
# Check response time
curl -w "@curl-format.txt" -o /dev/null -s https://api.yourdomain.com/health

# Check database queries
railway run psql $DATABASE_URL -c "
SELECT query, calls, mean_time FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;
"

# Enable caching
railway variables set CACHE_TTL_RANKING_DATA 3600
```

---

## Environment Variables Checklist

### Required Variables
- [ ] `DATABASE_URL` - PostgreSQL connection string
- [ ] `SECRET_KEY` - JWT secret key
- [ ] `GOOGLE_CREDENTIALS_JSON` - Google service account
- [ ] `R2_ACCOUNT_ID` - Cloudflare R2 account ID
- [ ] `R2_ACCESS_KEY_ID` - R2 access key
- [ ] `R2_SECRET_ACCESS_KEY` - R2 secret key
- [ ] `R2_BUCKET_NAME` - R2 bucket name
- [ ] `R2_ENDPOINT` - R2 endpoint URL

### Optional Variables
- [ ] `REDIS_URL` - Redis connection string
- [ ] `OPENAI_API_KEY` - OpenAI API key
- [ ] `ANTHROPIC_API_KEY` - Anthropic API key
- [ ] `CORS_ORIGINS` - Allowed CORS origins

---

## Monitoring Checklist

### Health Checks
- [ ] Basic health endpoint responding
- [ ] Database health check passing
- [ ] Full health check passing
- [ ] All external services connected

### Logs
- [ ] Logs appearing in Railway dashboard
- [ ] No ERROR level logs
- [ ] Application startup logs visible

### Metrics
- [ ] Metrics endpoint accessible
- [ ] CPU usage <50%
- [ ] Memory usage <60%
- [ ] Request rate normal

### Alerts
- [ ] High CPU alert configured
- [ ] High memory alert configured
- [ ] Deployment failure alert configured
- [ ] Health check failure alert configured

---

## Scaling Checklist

### Configuration
- [ ] Min instances set to 1
- [ ] Max instances set to 3
- [ ] CPU threshold set to 70%
- [ ] Memory threshold set to 80%
- [ ] Scale-up cooldown set to 60s
- [ ] Scale-down cooldown set to 300s

### Testing
- [ ] Load test completed
- [ ] Scaling triggered correctly
- [ ] Instances scaled up/down
- [ ] Performance maintained

---

## Deployment Checklist

### Pre-Deployment
- [ ] Code committed and pushed
- [ ] Tests passing locally
- [ ] Environment variables configured
- [ ] Database migrations tested
- [ ] Health checks working

### Deployment
- [ ] GitHub Actions pipeline running
- [ ] Build successful
- [ ] Security scan passed
- [ ] Deployment to Railway started

### Post-Deployment
- [ ] Deployment completed
- [ ] Health checks passing
- [ ] API endpoints responding
- [ ] Database connected
- [ ] Logs appearing
- [ ] Metrics collecting
- [ ] Alerts working

---

## Useful Links

### Railway
- Dashboard: https://railway.app
- Documentation: https://docs.railway.app
- CLI Reference: https://docs.railway.app/cli/commands
- Support: https://railway.app/support

### Database
- Neon Console: https://console.neon.tech
- Neon Docs: https://neon.tech/docs
- PostgreSQL Docs: https://www.postgresql.org/docs

### External Services
- Google Cloud Console: https://console.cloud.google.com
- Cloudflare Dashboard: https://dash.cloudflare.com
- OpenAI Dashboard: https://platform.openai.com
- Anthropic Console: https://console.anthropic.com

---

## Troubleshooting Decision Tree

```
Issue: Deployment Failed
├─ Check build logs
│  ├─ Syntax error? → Fix code
│  ├─ Missing dependency? → Update pyproject.toml
│  └─ Docker error? → Test locally
├─ Check environment variables
│  └─ Missing variable? → Add to Railway
└─ Check resource limits
   └─ Out of memory? → Increase limit

Issue: Service Not Starting
├─ Check logs
│  ├─ Database error? → Verify DATABASE_URL
│  ├─ Missing variable? → Add to Railway
│  └─ Port error? → Check PORT variable
├─ Test locally
│  └─ Works locally? → Check Railway config
└─ Check health endpoint
   └─ Failing? → Check dependencies

Issue: Slow Performance
├─ Check response time
│  ├─ >1000ms? → Optimize queries
│  └─ <1000ms? → Check external services
├─ Check resource usage
│  ├─ High CPU? → Optimize code
│  └─ High memory? → Reduce pool size
└─ Check database
   ├─ Slow queries? → Add indexes
   └─ Connection issues? → Check pool size

Issue: High Memory Usage
├─ Check memory usage
│  └─ >80%? → Reduce pool size
├─ Check for leaks
│  └─ Growing over time? → Profile code
└─ Increase limit
   └─ Temporary solution → Optimize code
```

---

## Performance Targets

### Response Time
- p50: <100ms
- p95: <500ms
- p99: <1000ms

### Error Rate
- Target: <1%
- Alert: >5%

### Availability
- Target: >99.9%
- Alert: <99%

### Resource Usage
- CPU: <50% normal, <80% alert
- Memory: <60% normal, <80% alert
- Disk: <70% normal, <90% alert

---

## Deployment Workflow

```
1. Develop & Test Locally
   ↓
2. Commit & Push to GitHub
   ↓
3. GitHub Actions Triggered
   ├─ Lint & Test
   ├─ Build Docker Image
   ├─ Security Scan
   └─ Deploy to Railway
   ↓
4. Post-Deployment Tests
   ├─ Smoke Tests
   ├─ Integration Tests
   └─ Performance Tests
   ↓
5. Verify & Monitor
   ├─ Health Checks
   ├─ Logs
   ├─ Metrics
   └─ Alerts
   ↓
6. Production Ready ✅
```

---

## Emergency Procedures

### Rollback Deployment
```bash
# Get previous deployment ID
railway deployments

# Rollback
railway rollback <deployment-id>

# Verify
curl https://api.yourdomain.com/health
```

### Scale Down During Issues
```bash
# Reduce max instances
railway variables set MAX_INSTANCES 1

# Restart service
railway restart
```

### Emergency Database Connection
```bash
# Connect directly
railway run psql $DATABASE_URL

# Check tables
\dt

# Check records
SELECT COUNT(*) FROM users;
```

### View Real-Time Logs
```bash
# Follow logs
railway logs --service backend -f

# Filter errors
railway logs --service backend -f | grep ERROR
```

---

## Quick Tips

1. **Always test locally first**
   ```bash
   docker build -t test .
   docker run -p 8000:8000 test
   ```

2. **Use environment variables for secrets**
   - Never commit .env files
   - Use Railway's variable management
   - Rotate secrets regularly

3. **Monitor from day one**
   - Set up health checks
   - Configure alerts
   - Review logs regularly

4. **Document everything**
   - Keep runbooks updated
   - Document configuration
   - Record lessons learned

5. **Test scaling regularly**
   - Run load tests monthly
   - Verify auto-scaling works
   - Update benchmarks

6. **Plan for disasters**
   - Test rollback procedures
   - Document recovery steps
   - Maintain backups

---

## Support Contacts

### Internal
- DevOps Team: devops@company.com
- On-Call Engineer: Check schedule
- Team Lead: lead@company.com

### External
- Railway Support: https://railway.app/support
- Neon Support: https://neon.tech/support
- GitHub Support: https://support.github.com

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready

For detailed information, see:
- `RAILWAY_SETUP_GUIDE.md` - Complete setup
- `RAILWAY_MONITORING_SETUP.md` - Monitoring
- `RAILWAY_TROUBLESHOOTING.md` - Troubleshooting
