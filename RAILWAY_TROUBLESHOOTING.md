# Railway Deployment Troubleshooting Guide

## Overview

This guide provides solutions for common issues encountered during Railway deployment of the AI SEO Agent SaaS backend.

## Table of Contents

1. [Deployment Issues](#deployment-issues)
2. [Database Issues](#database-issues)
3. [Performance Issues](#performance-issues)
4. [Integration Issues](#integration-issues)
5. [Monitoring and Logging Issues](#monitoring-and-logging-issues)
6. [Security Issues](#security-issues)
7. [Scaling Issues](#scaling-issues)

---

## Deployment Issues

### Issue: Deployment Fails During Build

**Symptoms:**
- Build fails with error message
- Docker image not created
- Deployment stuck in "Building" state

**Diagnosis:**
```bash
# Check build logs
railway logs --service backend

# Check for specific error
railway logs --service backend | grep -i error
```

**Solutions:**

1. **Missing Dependencies**
   ```bash
   # Verify pyproject.toml is correct
   cd backend
   poetry check
   
   # Update lock file
   poetry lock --no-update
   ```

2. **Syntax Errors**
   ```bash
   # Check Python syntax
   python -m py_compile app/**/*.py
   
   # Run linting
   poetry run flake8 app
   ```

3. **Dockerfile Issues**
   ```bash
   # Build locally to test
   docker build -t test .
   
   # Check Dockerfile syntax
   docker run --rm -i hadolint/hadolint < Dockerfile
   ```

4. **Memory Issues**
   - Increase build memory in Railway settings
   - Optimize Docker image size
   - Use multi-stage builds

### Issue: Deployment Succeeds But Service Won't Start

**Symptoms:**
- Deployment shows "Success" but service is "Crashed"
- Health check fails immediately
- No logs appearing

**Diagnosis:**
```bash
# Check service status
railway status

# Check logs
railway logs --service backend --tail 50

# Check for startup errors
railway logs --service backend | grep -i "error\|exception"
```

**Solutions:**

1. **Missing Environment Variables**
   ```bash
   # Verify all required variables are set
   railway variables
   
   # Add missing variables
   railway variables set VARIABLE_NAME value
   ```

2. **Database Connection Error**
   ```bash
   # Test database connection
   railway run python -c "
   from app.core.database import engine
   with engine.connect() as conn:
       print('Database connected')
   "
   ```

3. **Port Binding Issue**
   ```bash
   # Verify PORT environment variable
   railway variables | grep PORT
   
   # Check if port is available
   railway run lsof -i :8000
   ```

4. **Application Startup Error**
   ```bash
   # Run application locally to test
   cd backend
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

### Issue: Deployment Hangs

**Symptoms:**
- Deployment stuck in "Deploying" state
- No progress for extended time
- Service not responding

**Solutions:**

1. **Cancel Deployment**
   ```bash
   # Cancel current deployment
   railway deployments cancel
   ```

2. **Check Resource Limits**
   - Verify CPU and memory limits are sufficient
   - Check if service is out of resources
   - Increase resource limits

3. **Check Network Connectivity**
   - Verify database is accessible
   - Check external service connectivity
   - Review firewall rules

---

## Database Issues

### Issue: Database Connection Error

**Symptoms:**
- `psql: error: could not connect to server`
- Health check fails with database error
- Application crashes on startup

**Diagnosis:**
```bash
# Test database connection
railway run psql $DATABASE_URL -c "SELECT 1"

# Check connection string
railway variables | grep DATABASE_URL

# Test with verbose output
railway run psql -v ON_ERROR_STOP=on $DATABASE_URL -c "SELECT 1"
```

**Solutions:**

1. **Verify Connection String**
   ```bash
   # Check DATABASE_URL format
   # Should be: postgresql://user:password@host:port/database?sslmode=require
   
   railway variables set DATABASE_URL "postgresql://user:password@host:port/database?sslmode=require"
   ```

2. **Check SSL Mode**
   ```bash
   # Ensure SSL mode is set to 'require'
   # For Neon, always use sslmode=require
   
   railway variables set DATABASE_URL "postgresql://...?sslmode=require"
   ```

3. **Verify Neon Project Status**
   - Go to Neon console
   - Check project status
   - Verify database exists
   - Check connection pooling settings

4. **Test Connection Locally**
   ```bash
   # Test connection from local machine
   psql "postgresql://user:password@host:port/database?sslmode=require"
   ```

### Issue: Database Migration Fails

**Symptoms:**
- Migration fails with error
- Tables not created
- Schema mismatch

**Diagnosis:**
```bash
# Check migration status
railway run alembic current

# Check migration history
railway run alembic history

# Check for migration errors
railway run alembic upgrade head --sql
```

**Solutions:**

1. **Run Migration Manually**
   ```bash
   # Connect to database
   railway shell
   cd backend
   
   # Run migration
   alembic upgrade head
   
   # Verify migration
   alembic current
   ```

2. **Check Migration Files**
   ```bash
   # Verify migration files exist
   ls -la backend/migrations/versions/
   
   # Check migration syntax
   python -m py_compile backend/migrations/versions/*.py
   ```

3. **Rollback Migration**
   ```bash
   # Rollback to previous version
   railway run alembic downgrade -1
   
   # Verify rollback
   railway run alembic current
   ```

### Issue: Database Performance Degradation

**Symptoms:**
- Slow queries
- High database CPU usage
- Connection pool exhaustion

**Diagnosis:**
```bash
# Check slow queries
railway run psql $DATABASE_URL -c "
SELECT query, calls, mean_time FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;
"

# Check connection pool usage
railway run psql $DATABASE_URL -c "
SELECT datname, count(*) FROM pg_stat_activity 
GROUP BY datname;
"

# Check table sizes
railway run psql $DATABASE_URL -c "
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) 
FROM pg_tables 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
"
```

**Solutions:**

1. **Optimize Queries**
   - Add database indexes
   - Optimize query logic
   - Use query caching

2. **Increase Connection Pool**
   ```bash
   railway variables set DATABASE_POOL_SIZE 30
   railway variables set DATABASE_MAX_OVERFLOW 20
   ```

3. **Enable Query Logging**
   ```bash
   # Enable slow query logging
   railway run psql $DATABASE_URL -c "
   ALTER SYSTEM SET log_min_duration_statement = 1000;
   SELECT pg_reload_conf();
   "
   ```

---

## Performance Issues

### Issue: High Response Time

**Symptoms:**
- API responses slow (>1000ms)
- Users report slow application
- Performance metrics show high latency

**Diagnosis:**
```bash
# Check response times
curl -w "@curl-format.txt" -o /dev/null -s https://api.yourdomain.com/health

# Monitor metrics
railway logs --service backend | grep "duration"

# Check CPU usage
railway logs --service backend | grep "CPU"
```

**Solutions:**

1. **Enable Caching**
   ```bash
   # Configure Redis
   railway variables set REDIS_URL "redis://..."
   
   # Enable caching in application
   CACHE_TTL_RANKING_DATA=3600
   ```

2. **Optimize Database Queries**
   - Add indexes
   - Use query optimization
   - Implement query caching

3. **Scale Up Resources**
   ```bash
   # Increase CPU
   railway variables set CPU_LIMIT "2000m"
   
   # Increase memory
   railway variables set MEMORY_LIMIT "1024Mi"
   ```

4. **Enable Compression**
   ```python
   # In main.py
   from fastapi.middleware.gzip import GZIPMiddleware
   app.add_middleware(GZIPMiddleware, minimum_size=1000)
   ```

### Issue: High Memory Usage

**Symptoms:**
- Memory usage >80%
- Service crashes due to OOM
- Frequent restarts

**Diagnosis:**
```bash
# Check memory usage
railway logs --service backend | grep "Memory"

# Check for memory leaks
railway run python -m memory_profiler app/main.py

# Monitor memory over time
watch -n 1 'railway logs --service backend | grep Memory | tail -1'
```

**Solutions:**

1. **Reduce Connection Pool Size**
   ```bash
   railway variables set DATABASE_POOL_SIZE 10
   railway variables set DATABASE_MAX_OVERFLOW 5
   ```

2. **Enable Garbage Collection**
   ```python
   # In main.py
   import gc
   gc.enable()
   gc.set_debug(gc.DEBUG_SAVEALL)
   ```

3. **Increase Memory Limit**
   ```bash
   railway variables set MEMORY_LIMIT "2048Mi"
   ```

4. **Profile Memory Usage**
   ```bash
   # Install memory profiler
   pip install memory-profiler
   
   # Profile application
   python -m memory_profiler app/main.py
   ```

### Issue: High CPU Usage

**Symptoms:**
- CPU usage >80%
- Service slow or unresponsive
- Frequent scaling events

**Diagnosis:**
```bash
# Check CPU usage
railway logs --service backend | grep "CPU"

# Check for CPU-intensive operations
railway logs --service backend | grep -i "processing\|calculating"

# Monitor CPU over time
watch -n 1 'railway logs --service backend | grep CPU | tail -1'
```

**Solutions:**

1. **Optimize Code**
   - Profile code to find bottlenecks
   - Optimize algorithms
   - Use async/await for I/O operations

2. **Increase CPU Limit**
   ```bash
   railway variables set CPU_LIMIT "2000m"
   ```

3. **Enable Caching**
   - Cache expensive computations
   - Use Redis for caching
   - Implement query result caching

4. **Distribute Load**
   - Scale horizontally
   - Use load balancing
   - Implement job queues

---

## Integration Issues

### Issue: Google APIs Integration Fails

**Symptoms:**
- Google API calls fail
- Authentication error
- Rate limiting error

**Diagnosis:**
```bash
# Test Google API connection
curl https://api.yourdomain.com/api/v1/google/test

# Check credentials
railway variables | grep GOOGLE

# Check API quota
railway logs --service backend | grep -i "google\|quota"
```

**Solutions:**

1. **Verify Credentials**
   ```bash
   # Check if credentials are set
   railway variables | grep GOOGLE_CREDENTIALS_JSON
   
   # Verify credentials format
   railway run python -c "
   import json
   import os
   creds = json.loads(os.getenv('GOOGLE_CREDENTIALS_JSON'))
   print('Credentials valid')
   "
   ```

2. **Check API Quota**
   - Go to Google Cloud Console
   - Check API quotas
   - Increase quota if needed

3. **Enable APIs**
   - Go to Google Cloud Console
   - Enable required APIs:
     - Google Search Console API
     - Google Analytics API
     - Google Ads API

### Issue: Cloudflare R2 Integration Fails

**Symptoms:**
- R2 upload fails
- Access denied error
- Connection timeout

**Diagnosis:**
```bash
# Test R2 connection
curl https://api.yourdomain.com/api/v1/r2/test

# Check R2 credentials
railway variables | grep R2

# Check R2 bucket
railway logs --service backend | grep -i "r2\|s3"
```

**Solutions:**

1. **Verify R2 Credentials**
   ```bash
   # Check if credentials are set
   railway variables | grep R2_
   
   # Verify credentials format
   railway run python -c "
   import os
   print('R2_ACCOUNT_ID:', os.getenv('R2_ACCOUNT_ID'))
   print('R2_BUCKET_NAME:', os.getenv('R2_BUCKET_NAME'))
   "
   ```

2. **Check R2 Bucket Permissions**
   - Go to Cloudflare Dashboard
   - Select R2
   - Check bucket permissions
   - Verify API token has correct permissions

3. **Test R2 Connection Locally**
   ```bash
   # Install boto3
   pip install boto3
   
   # Test connection
   python -c "
   import boto3
   s3 = boto3.client('s3', endpoint_url='https://<account-id>.r2.cloudflarestorage.com')
   s3.list_buckets()
   print('R2 connection successful')
   "
   ```

### Issue: LLM Integration Fails

**Symptoms:**
- LLM API calls fail
- Authentication error
- Rate limiting error

**Diagnosis:**
```bash
# Test LLM connection
curl https://api.yourdomain.com/api/v1/llm/test

# Check LLM credentials
railway variables | grep -E "OPENAI|ANTHROPIC"

# Check LLM usage
railway logs --service backend | grep -i "llm\|openai\|claude"
```

**Solutions:**

1. **Verify API Keys**
   ```bash
   # Check if API keys are set
   railway variables | grep -E "OPENAI_API_KEY|ANTHROPIC_API_KEY"
   
   # Verify key format
   railway run python -c "
   import os
   openai_key = os.getenv('OPENAI_API_KEY')
   if openai_key and openai_key.startswith('sk-'):
       print('OpenAI key valid')
   "
   ```

2. **Check API Quotas**
   - Go to OpenAI dashboard
   - Check usage and quotas
   - Increase quota if needed

3. **Test LLM Connection Locally**
   ```bash
   # Test OpenAI
   python -c "
   import openai
   openai.api_key = 'sk-...'
   response = openai.ChatCompletion.create(
       model='gpt-4',
       messages=[{'role': 'user', 'content': 'test'}]
   )
   print('OpenAI connection successful')
   "
   ```

---

## Monitoring and Logging Issues

### Issue: Logs Not Appearing

**Symptoms:**
- No logs in Railway dashboard
- Application running but no output
- Logs appear locally but not in Railway

**Diagnosis:**
```bash
# Check if logs are being generated
railway logs --service backend --tail 100

# Check log level
railway variables | grep LOG_LEVEL

# Check for log buffering
railway logs --service backend | head -20
```

**Solutions:**

1. **Verify Logging Configuration**
   ```python
   # In app/monitoring/logger.py
   import logging
   logger = logging.getLogger(__name__)
   logger.info("Test log message")
   ```

2. **Disable Log Buffering**
   ```bash
   # Set PYTHONUNBUFFERED
   railway variables set PYTHONUNBUFFERED "1"
   ```

3. **Check Log Level**
   ```bash
   # Set log level to DEBUG
   railway variables set LOG_LEVEL "DEBUG"
   ```

### Issue: Metrics Not Collecting

**Symptoms:**
- Metrics endpoint returns empty
- Prometheus scrape fails
- No metrics in dashboard

**Diagnosis:**
```bash
# Test metrics endpoint
curl https://api.yourdomain.com/metrics

# Check if metrics are being generated
railway logs --service backend | grep -i "metric"

# Check Prometheus configuration
cat prometheus.yml | grep -A 5 "ai-seo-agent"
```

**Solutions:**

1. **Verify Metrics Endpoint**
   ```python
   # In main.py
   from prometheus_client import generate_latest
   
   @app.get("/metrics")
   async def metrics():
       return generate_latest()
   ```

2. **Enable Metrics Collection**
   ```bash
   railway variables set METRICS_COLLECTION_ENABLED "true"
   ```

3. **Configure Prometheus**
   ```yaml
   # prometheus.yml
   scrape_configs:
     - job_name: 'ai-seo-agent'
       static_configs:
         - targets: ['https://api.yourdomain.com:443']
       metrics_path: '/metrics'
   ```

---

## Security Issues

### Issue: SSL/TLS Certificate Error

**Symptoms:**
- `SSL: CERTIFICATE_VERIFY_FAILED`
- Browser shows certificate warning
- HTTPS connection fails

**Diagnosis:**
```bash
# Check SSL certificate
openssl s_client -connect api.yourdomain.com:443

# Check certificate expiration
echo | openssl s_client -servername api.yourdomain.com -connect api.yourdomain.com:443 2>/dev/null | openssl x509 -noout -dates

# Check certificate chain
openssl s_client -connect api.yourdomain.com:443 -showcerts
```

**Solutions:**

1. **Verify Custom Domain**
   - Go to Railway dashboard
   - Check custom domain configuration
   - Verify DNS records

2. **Wait for Certificate Renewal**
   - Railway uses Let's Encrypt
   - Certificates auto-renew
   - Wait 24 hours for renewal

3. **Reconfigure Custom Domain**
   - Remove custom domain
   - Re-add custom domain
   - Update DNS records

### Issue: Authentication Fails

**Symptoms:**
- Login fails
- JWT token invalid
- Authorization denied

**Diagnosis:**
```bash
# Test authentication
curl -X POST https://api.yourdomain.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password"}'

# Check SECRET_KEY
railway variables | grep SECRET_KEY

# Check token expiration
railway logs --service backend | grep -i "token\|auth"
```

**Solutions:**

1. **Verify SECRET_KEY**
   ```bash
   # Check if SECRET_KEY is set
   railway variables | grep SECRET_KEY
   
   # Generate new SECRET_KEY if needed
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Check Token Expiration**
   ```bash
   # Verify token expiration settings
   railway variables | grep TOKEN_EXPIRE
   ```

3. **Test Authentication Locally**
   ```bash
   # Test locally
   cd backend
   uvicorn main:app --host 0.0.0.0 --port 8000
   
   # Test login
   curl -X POST http://localhost:8000/api/v1/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com","password":"password"}'
   ```

---

## Scaling Issues

### Issue: Scaling Not Triggering

**Symptoms:**
- Auto-scaling not working
- Service not scaling up during high load
- Metrics exceed threshold but no scaling

**Diagnosis:**
```bash
# Check scaling configuration
railway status

# Check scaling history
railway deployments

# Check metrics
railway logs --service backend | grep -i "cpu\|memory"
```

**Solutions:**

1. **Verify Scaling Configuration**
   - Go to Railway dashboard
   - Check scaling settings
   - Verify min/max instances
   - Check threshold values

2. **Check Scaling Cooldown**
   - Verify cooldown period has passed
   - Check scaling history
   - Adjust cooldown if needed

3. **Increase Threshold**
   - Lower threshold values
   - Increase max instances
   - Test with load testing

### Issue: Scaling Too Aggressive

**Symptoms:**
- Frequent scaling up/down
- Wasted resources
- High infrastructure costs

**Solutions:**

1. **Increase Cooldown Period**
   - Increase scale-up cooldown to 120 seconds
   - Increase scale-down cooldown to 600 seconds

2. **Adjust Threshold Values**
   - Increase CPU threshold to 80%
   - Increase memory threshold to 85%

3. **Use Different Metrics**
   - Combine multiple metrics
   - Use request rate instead of CPU
   - Implement predictive scaling

---

## Getting Help

### Resources

1. **Railway Documentation**: https://docs.railway.app
2. **Railway Support**: https://railway.app/support
3. **GitHub Issues**: https://github.com/railwayapp/railway/issues
4. **Community Discord**: https://discord.gg/railway

### Escalation Path

1. Check this troubleshooting guide
2. Review Railway documentation
3. Check application logs
4. Test locally with Docker
5. Contact Railway support

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready
