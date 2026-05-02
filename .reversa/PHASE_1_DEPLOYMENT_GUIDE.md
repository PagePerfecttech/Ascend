# Phase 1 Deployment Guide

**Status:** Ready for Deployment  
**Date:** May 1, 2026

---

## 📋 Pre-Deployment Checklist

### Code Quality
- [ ] All tests passing: `pytest backend/tests/test_phase_1_features.py -v`
- [ ] No linting errors: `flake8 backend/app/services/reporting backend/app/routers/reporting.py`
- [ ] Type checking: `mypy backend/app/services/reporting backend/app/routers/reporting.py`
- [ ] Code review completed

### Database
- [ ] Backup production database
- [ ] Review schema changes
- [ ] Test migrations in staging
- [ ] Verify rollback procedure

### API
- [ ] All endpoints tested
- [ ] Error handling verified
- [ ] Rate limiting configured
- [ ] CORS settings correct

### Documentation
- [ ] API docs updated
- [ ] README updated
- [ ] Deployment notes prepared
- [ ] Rollback procedure documented

---

## 🚀 Deployment Steps

### Step 1: Prepare Environment

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (if not exists)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install reportlab  # For PDF generation
```

### Step 2: Database Migration

```bash
# Create migration for new fields
alembic revision --autogenerate -m "Phase 1: Add composite scoring and reporting fields"

# Review migration file
# Edit alembic/versions/[migration_file].py if needed

# Apply migration to staging
alembic upgrade head

# Verify migration
psql -U postgres -d seo_agent_staging -c "SELECT * FROM seo_goals LIMIT 1;"
```

### Step 3: Run Tests

```bash
# Run Phase 1 tests
pytest tests/test_phase_1_features.py -v

# Run all tests
pytest tests/ -v

# Generate coverage report
pytest tests/ --cov=app --cov-report=html
```

### Step 4: Deploy to Staging

```bash
# Build Docker image (if using Docker)
docker build -t seo-agent:phase1 .

# Push to registry
docker push seo-agent:phase1

# Deploy to staging
kubectl apply -f k8s/staging/deployment.yaml

# Verify deployment
kubectl get pods -n staging
kubectl logs -n staging deployment/seo-agent
```

### Step 5: Smoke Tests

```bash
# Test composite score endpoint
curl -X POST http://staging.api.example.com/api/v1/reports/test-goal/composite-score

# Test report generation
curl -X POST http://staging.api.example.com/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "goal_id": "test-goal",
    "mode": "executive",
    "include_pdf": false
  }'

# Test PDF download
curl -X GET http://staging.api.example.com/api/v1/reports/test-goal/pdf \
  -o test-report.pdf
```

### Step 6: Performance Testing

```bash
# Load testing with Apache Bench
ab -n 1000 -c 10 http://staging.api.example.com/api/v1/reports/test-goal

# Monitor performance
# Check CPU, memory, database connections
```

### Step 7: Deploy to Production

```bash
# Tag release
git tag -a v1.1.0-phase1 -m "Phase 1: Composite Scoring, Output Modes, Prioritized Actions, PDF Reports"
git push origin v1.1.0-phase1

# Deploy to production
kubectl apply -f k8s/production/deployment.yaml

# Verify deployment
kubectl get pods -n production
kubectl logs -n production deployment/seo-agent

# Monitor metrics
# Check error rates, response times, database performance
```

---

## 🔄 Rollback Procedure

### If Issues Occur

```bash
# Rollback deployment
kubectl rollout undo deployment/seo-agent -n production

# Rollback database
alembic downgrade -1

# Verify rollback
kubectl get pods -n production
psql -U postgres -d seo_agent -c "SELECT * FROM seo_goals LIMIT 1;"
```

---

## 📊 Monitoring

### Key Metrics to Monitor

1. **API Performance**
   - Response time for `/api/v1/reports/generate`
   - Response time for `/api/v1/reports/{goal_id}/pdf`
   - Error rate

2. **Database**
   - Query performance for composite score calculation
   - Connection pool usage
   - Disk space

3. **System**
   - CPU usage
   - Memory usage
   - Disk I/O

### Monitoring Commands

```bash
# Check API response times
kubectl logs -n production deployment/seo-agent | grep "response_time"

# Check database performance
psql -U postgres -d seo_agent -c "SELECT * FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# Check system resources
kubectl top nodes
kubectl top pods -n production
```

---

## 🧪 Post-Deployment Verification

### Functional Tests

```bash
# Test 1: Composite Score Calculation
curl -X POST http://api.example.com/api/v1/reports/goal-123/composite-score

# Test 2: Executive Report
curl -X POST http://api.example.com/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "goal_id": "goal-123",
    "mode": "executive",
    "include_pdf": false
  }'

# Test 3: Operator Report
curl -X POST http://api.example.com/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "goal_id": "goal-123",
    "mode": "operator",
    "include_pdf": false
  }'

# Test 4: Specialist Report
curl -X POST http://api.example.com/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -d '{
    "goal_id": "goal-123",
    "mode": "specialist",
    "include_pdf": false
  }'

# Test 5: PDF Generation
curl -X GET http://api.example.com/api/v1/reports/goal-123/pdf \
  -o report.pdf
```

### Performance Tests

```bash
# Response time should be < 2 seconds
time curl -X POST http://api.example.com/api/v1/reports/generate \
  -H "Content-Type: application/json" \
  -d '{"goal_id": "goal-123", "mode": "executive"}'

# PDF generation should be < 5 seconds
time curl -X GET http://api.example.com/api/v1/reports/goal-123/pdf \
  -o report.pdf
```

---

## 📝 Deployment Notes

### Configuration Changes
- No configuration changes required
- All settings in `scoring_config.py`
- Can be updated without redeployment

### Environment Variables
- No new environment variables required
- Existing database connection used
- Optional: `REPORTLAB_AVAILABLE` (auto-detected)

### Dependencies
- New: `reportlab` (optional, for PDF generation)
- Existing: FastAPI, SQLAlchemy, Pydantic

### Breaking Changes
- None - fully backward compatible
- New fields added to SEOGoal model
- Existing endpoints unchanged

---

## 🆘 Troubleshooting

### Issue: PDF Generation Fails

**Solution:**
```bash
# Install reportlab
pip install reportlab

# Verify installation
python -c "import reportlab; print(reportlab.__version__)"

# Check logs
kubectl logs -n production deployment/seo-agent | grep "PDF"
```

### Issue: Composite Score Not Calculating

**Solution:**
```bash
# Check if all component scores are present
psql -U postgres -d seo_agent -c "SELECT id, technical_score, on_page_score, keyword_score, content_score, backlink_score, competitor_score FROM seo_goals WHERE id = 'goal-123';"

# Manually trigger calculation
curl -X POST http://api.example.com/api/v1/reports/goal-123/composite-score
```

### Issue: Report Generation Timeout

**Solution:**
```bash
# Increase timeout in nginx/load balancer
# Default: 30 seconds
# Recommended: 60 seconds

# Check database performance
psql -U postgres -d seo_agent -c "EXPLAIN ANALYZE SELECT * FROM seo_goals WHERE id = 'goal-123';"

# Add indexes if needed
psql -U postgres -d seo_agent -c "CREATE INDEX idx_seo_goal_composite_score ON seo_goals(composite_score);"
```

---

## 📞 Support

### Deployment Issues
- Check logs: `kubectl logs -n production deployment/seo-agent`
- Check metrics: `kubectl top pods -n production`
- Check database: `psql -U postgres -d seo_agent`

### API Issues
- Check endpoint: `curl -X GET http://api.example.com/api/v1/reports/goal-123`
- Check response: Look for error messages in response body
- Check logs: `kubectl logs -n production deployment/seo-agent | grep "error"`

### Database Issues
- Check connection: `psql -U postgres -d seo_agent -c "SELECT 1;"`
- Check tables: `psql -U postgres -d seo_agent -c "\dt"`
- Check indexes: `psql -U postgres -d seo_agent -c "\di"`

---

## ✅ Deployment Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Code review completed
- [ ] Database backup created
- [ ] Rollback procedure tested

### Deployment
- [ ] Environment prepared
- [ ] Database migration applied
- [ ] Tests run successfully
- [ ] Deployed to staging
- [ ] Smoke tests passed
- [ ] Performance tests passed
- [ ] Deployed to production

### Post-Deployment
- [ ] Functional tests passed
- [ ] Performance verified
- [ ] Monitoring configured
- [ ] Team notified
- [ ] Documentation updated

---

**Deployment Ready | Phase 1 Complete | Awaiting Phase 2**
