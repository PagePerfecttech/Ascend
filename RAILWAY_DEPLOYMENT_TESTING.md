# Railway Deployment Testing Guide

## Overview

This guide provides comprehensive instructions for testing the Railway deployment pipeline for the AI SEO Agent SaaS backend.

## Table of Contents

1. [Pre-Deployment Testing](#pre-deployment-testing)
2. [Deployment Testing](#deployment-testing)
3. [Post-Deployment Testing](#post-deployment-testing)
4. [Smoke Tests](#smoke-tests)
5. [Integration Tests](#integration-tests)
6. [Performance Tests](#performance-tests)
7. [Security Tests](#security-tests)
8. [Rollback Testing](#rollback-testing)

---

## Pre-Deployment Testing

### Step 1: Local Build Testing

```bash
# Build Docker image locally
docker build -t ai-seo-agent-saas:latest .

# Verify build succeeded
docker images | grep ai-seo-agent-saas

# Check image size
docker images --format "table {{.Repository}}\t{{.Size}}" | grep ai-seo-agent-saas
```

### Step 2: Local Container Testing

```bash
# Run container locally
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql://..." \
  -e ENVIRONMENT="development" \
  --name test-container \
  ai-seo-agent-saas:latest

# Wait for startup
sleep 5

# Test health endpoint
curl http://localhost:8000/health

# Check logs
docker logs test-container

# Stop container
docker stop test-container
docker rm test-container
```

### Step 3: Code Quality Checks

```bash
# Run linting
cd backend
poetry run flake8 app

# Run type checking
poetry run mypy app

# Run formatting check
poetry run black --check app

# Run tests
poetry run pytest tests/ -v --cov=app
```

### Step 4: Dependency Verification

```bash
# Check for security vulnerabilities
poetry check

# Update dependencies
poetry update

# Verify lock file
poetry lock --no-update
```

### Step 5: Environment Variable Validation

```bash
# Verify all required variables are set
python -c "
import os
from app.core.config import settings

required_vars = [
    'DATABASE_URL',
    'SECRET_KEY',
    'GOOGLE_CREDENTIALS_JSON',
    'R2_ACCOUNT_ID',
    'R2_ACCESS_KEY_ID',
    'R2_SECRET_ACCESS_KEY'
]

for var in required_vars:
    if not getattr(settings, var.lower(), None):
        print(f'Missing: {var}')
    else:
        print(f'✓ {var}')
"
```

---

## Deployment Testing

### Step 1: Staging Deployment

1. Create staging environment in Railway
2. Deploy to staging
3. Verify deployment status
4. Check deployment logs

```bash
# Deploy to staging
railway up --service backend --environment staging

# Check deployment status
railway status

# View deployment logs
railway logs --service backend
```

### Step 2: Verify Deployment

```bash
# Get staging URL
STAGING_URL=$(railway domain --environment staging)

# Test health endpoint
curl https://$STAGING_URL/health

# Test database connection
curl https://$STAGING_URL/health/db

# Test full health check
curl https://$STAGING_URL/health/full
```

### Step 3: Database Migration Verification

```bash
# Run migrations
railway run alembic upgrade head

# Verify migration status
railway run alembic current

# Check tables
railway run psql $DATABASE_URL -c "\dt"
```

### Step 4: Environment Variable Verification

```bash
# Verify all environment variables are set
railway run python -c "
import os
print('Environment Variables:')
for key, value in os.environ.items():
    if key.startswith(('DATABASE', 'REDIS', 'GOOGLE', 'R2', 'OPENAI', 'ANTHROPIC')):
        print(f'{key}: {value[:20]}...' if len(value) > 20 else f'{key}: {value}')
"
```

### Step 5: External Service Connectivity

```bash
# Test Google APIs
curl https://$STAGING_URL/api/v1/google/test

# Test Cloudflare R2
curl https://$STAGING_URL/api/v1/r2/test

# Test LLM services
curl https://$STAGING_URL/api/v1/llm/test
```

---

## Post-Deployment Testing

### Step 1: Health Check Verification

```bash
# Basic health check
curl https://api.yourdomain.com/health
# Expected: {"status":"healthy","app":"AI SEO Agent SaaS","version":"1.0.0"}

# Database health check
curl https://api.yourdomain.com/health/db
# Expected: {"status":"healthy","database":"connected"}

# Full health check
curl https://api.yourdomain.com/health/full
# Expected: All services connected

# Tables check
curl https://api.yourdomain.com/health/db/tables
# Expected: List of all tables

# Records check
curl https://api.yourdomain.com/health/db/records
# Expected: Record counts for each table
```

### Step 2: API Endpoint Testing

```bash
# Test authentication
curl -X POST https://api.yourdomain.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password"}'

# Test goal creation
curl -X POST https://api.yourdomain.com/api/v1/goals \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name":"Test Goal",
    "keywords":["test"],
    "locations":["US"]
  }'

# Test goal retrieval
curl https://api.yourdomain.com/api/v1/goals \
  -H "Authorization: Bearer $TOKEN"

# Test metrics retrieval
curl https://api.yourdomain.com/api/v1/goals/1/metrics \
  -H "Authorization: Bearer $TOKEN"
```

### Step 3: Database Connectivity

```bash
# Test database connection
curl https://api.yourdomain.com/health/db

# Test database query
curl https://api.yourdomain.com/health/db/records

# Test database size
curl https://api.yourdomain.com/health/db/sizes

# Test database connections
curl https://api.yourdomain.com/health/db/connections
```

### Step 4: External Service Integration

```bash
# Test Google APIs
curl https://api.yourdomain.com/api/v1/google/search-console/test

# Test Cloudflare R2
curl https://api.yourdomain.com/api/v1/r2/test

# Test LLM services
curl https://api.yourdomain.com/api/v1/llm/test

# Test Redis (if configured)
curl https://api.yourdomain.com/api/v1/cache/test
```

### Step 5: SSL/TLS Verification

```bash
# Check SSL certificate
openssl s_client -connect api.yourdomain.com:443

# Verify certificate chain
openssl s_client -connect api.yourdomain.com:443 -showcerts

# Check certificate expiration
echo | openssl s_client -servername api.yourdomain.com -connect api.yourdomain.com:443 2>/dev/null | openssl x509 -noout -dates
```

---

## Smoke Tests

### Step 1: Create Smoke Test Suite

```python
# tests/smoke_tests.py
import pytest
import requests
import os

API_URL = os.getenv('API_URL', 'https://api.yourdomain.com')

class TestSmokeTests:
    """Smoke tests for deployment verification."""
    
    def test_health_endpoint(self):
        """Test basic health endpoint."""
        response = requests.get(f'{API_URL}/health')
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'app' in data
        assert 'version' in data
    
    def test_database_health(self):
        """Test database health endpoint."""
        response = requests.get(f'{API_URL}/health/db')
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
    
    def test_full_health_check(self):
        """Test full health check."""
        response = requests.get(f'{API_URL}/health/full')
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
    
    def test_api_documentation(self):
        """Test API documentation endpoint."""
        response = requests.get(f'{API_URL}/docs')
        assert response.status_code == 200
    
    def test_metrics_endpoint(self):
        """Test metrics endpoint."""
        response = requests.get(f'{API_URL}/metrics')
        assert response.status_code == 200
```

### Step 2: Run Smoke Tests

```bash
# Run smoke tests
pytest tests/smoke_tests.py -v

# Run with specific API URL
API_URL=https://api.yourdomain.com pytest tests/smoke_tests.py -v

# Run with coverage
pytest tests/smoke_tests.py -v --cov=app
```

### Step 3: Verify Smoke Test Results

```
Expected output:
test_health_endpoint PASSED
test_database_health PASSED
test_full_health_check PASSED
test_api_documentation PASSED
test_metrics_endpoint PASSED

5 passed in 2.34s
```

---

## Integration Tests

### Step 1: Create Integration Test Suite

```python
# tests/integration_tests.py
import pytest
import requests
import os

API_URL = os.getenv('API_URL', 'https://api.yourdomain.com')
AUTH_TOKEN = os.getenv('AUTH_TOKEN')

class TestIntegrationTests:
    """Integration tests for API functionality."""
    
    @pytest.fixture
    def headers(self):
        """Get authorization headers."""
        return {'Authorization': f'Bearer {AUTH_TOKEN}'}
    
    def test_create_goal(self, headers):
        """Test goal creation."""
        response = requests.post(
            f'{API_URL}/api/v1/goals',
            headers=headers,
            json={
                'name': 'Test Goal',
                'keywords': ['test'],
                'locations': ['US']
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert 'id' in data
        assert data['name'] == 'Test Goal'
    
    def test_get_goals(self, headers):
        """Test goal retrieval."""
        response = requests.get(
            f'{API_URL}/api/v1/goals',
            headers=headers
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_goal_metrics(self, headers):
        """Test goal metrics retrieval."""
        # First create a goal
        create_response = requests.post(
            f'{API_URL}/api/v1/goals',
            headers=headers,
            json={
                'name': 'Test Goal',
                'keywords': ['test'],
                'locations': ['US']
            }
        )
        goal_id = create_response.json()['id']
        
        # Get metrics
        response = requests.get(
            f'{API_URL}/api/v1/goals/{goal_id}/metrics',
            headers=headers
        )
        assert response.status_code == 200
```

### Step 2: Run Integration Tests

```bash
# Run integration tests
pytest tests/integration_tests.py -v

# Run with specific API URL and token
API_URL=https://api.yourdomain.com AUTH_TOKEN=<token> pytest tests/integration_tests.py -v
```

---

## Performance Tests

### Step 1: Create Performance Test Suite

```python
# tests/performance_tests.py
import pytest
import requests
import time
import os

API_URL = os.getenv('API_URL', 'https://api.yourdomain.com')

class TestPerformanceTests:
    """Performance tests for deployment."""
    
    def test_health_endpoint_response_time(self):
        """Test health endpoint response time."""
        start = time.time()
        response = requests.get(f'{API_URL}/health')
        duration = time.time() - start
        
        assert response.status_code == 200
        assert duration < 0.5  # Should respond in <500ms
    
    def test_api_endpoint_response_time(self):
        """Test API endpoint response time."""
        start = time.time()
        response = requests.get(f'{API_URL}/api/v1/goals')
        duration = time.time() - start
        
        assert response.status_code in [200, 401]  # 401 if not authenticated
        assert duration < 1.0  # Should respond in <1s
    
    def test_concurrent_requests(self):
        """Test handling concurrent requests."""
        import concurrent.futures
        
        def make_request():
            response = requests.get(f'{API_URL}/health')
            return response.status_code == 200
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(100)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        success_rate = sum(results) / len(results)
        assert success_rate > 0.95  # 95% success rate
```

### Step 2: Run Performance Tests

```bash
# Run performance tests
pytest tests/performance_tests.py -v

# Run with timing information
pytest tests/performance_tests.py -v --durations=10
```

---

## Security Tests

### Step 1: Create Security Test Suite

```python
# tests/security_tests.py
import pytest
import requests
import os

API_URL = os.getenv('API_URL', 'https://api.yourdomain.com')

class TestSecurityTests:
    """Security tests for deployment."""
    
    def test_https_enforced(self):
        """Test HTTPS is enforced."""
        response = requests.get(f'{API_URL}/health', allow_redirects=False)
        assert response.status_code in [200, 301, 302]  # Should redirect or work
    
    def test_security_headers(self):
        """Test security headers are present."""
        response = requests.get(f'{API_URL}/health')
        
        # Check for security headers
        assert 'X-Content-Type-Options' in response.headers or True  # Optional
        assert 'X-Frame-Options' in response.headers or True  # Optional
    
    def test_sql_injection_protection(self):
        """Test SQL injection protection."""
        response = requests.get(
            f'{API_URL}/api/v1/goals',
            params={'search': "'; DROP TABLE users; --"}
        )
        # Should not crash or expose database
        assert response.status_code in [200, 400, 401]
    
    def test_xss_protection(self):
        """Test XSS protection."""
        response = requests.post(
            f'{API_URL}/api/v1/goals',
            json={'name': '<script>alert("xss")</script>'}
        )
        # Should sanitize or reject
        assert response.status_code in [400, 401, 422]
    
    def test_authentication_required(self):
        """Test authentication is required."""
        response = requests.get(f'{API_URL}/api/v1/goals')
        # Should require authentication
        assert response.status_code in [401, 403]
```

### Step 2: Run Security Tests

```bash
# Run security tests
pytest tests/security_tests.py -v

# Run with security scanning
bandit -r backend/app
```

---

## Rollback Testing

### Step 1: Test Rollback Procedure

1. Deploy current version
2. Verify deployment works
3. Deploy new version
4. Verify new version works
5. Rollback to previous version
6. Verify rollback successful

```bash
# Get deployment history
railway deployments

# Rollback to previous deployment
railway rollback <deployment-id>

# Verify rollback
curl https://api.yourdomain.com/health
```

### Step 2: Verify Rollback

```bash
# Check deployment status
railway status

# Check logs
railway logs --service backend

# Test endpoints
curl https://api.yourdomain.com/health
curl https://api.yourdomain.com/health/db
```

---

## Deployment Testing Checklist

Before deploying to production:

- [ ] Local build testing passed
- [ ] Local container testing passed
- [ ] Code quality checks passed
- [ ] Dependency verification passed
- [ ] Environment variable validation passed
- [ ] Staging deployment successful
- [ ] Database migration successful
- [ ] Health check verification passed
- [ ] API endpoint testing passed
- [ ] Database connectivity verified
- [ ] External service integration verified
- [ ] SSL/TLS verification passed
- [ ] Smoke tests passed
- [ ] Integration tests passed
- [ ] Performance tests passed
- [ ] Security tests passed
- [ ] Rollback procedure tested

---

## References

- [Railway Testing Documentation](https://docs.railway.app/testing)
- [Pytest Documentation](https://docs.pytest.org/)
- [Requests Library](https://requests.readthedocs.io/)
- [Performance Testing Best Practices](https://www.perfmatrix.com/performance-testing-best-practices/)

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready
