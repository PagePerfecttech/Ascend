# Railway Monitoring and Logging Setup Guide

## Overview

This guide provides comprehensive instructions for setting up monitoring, logging, and alerting for the AI SEO Agent SaaS backend deployed on Railway.

## Table of Contents

1. [Built-in Railway Monitoring](#built-in-railway-monitoring)
2. [Application Logging](#application-logging)
3. [Health Checks](#health-checks)
4. [Metrics Collection](#metrics-collection)
5. [Alert Configuration](#alert-configuration)
6. [External Monitoring Integration](#external-monitoring-integration)
7. [Performance Monitoring](#performance-monitoring)
8. [Troubleshooting](#troubleshooting)

---

## Built-in Railway Monitoring

### Step 1: Access Railway Dashboard

1. Go to https://railway.app
2. Log in to your account
3. Select your project
4. Select the backend service

### Step 2: View Monitoring Tab

1. Click "Monitoring" tab
2. View available metrics:
   - **CPU Usage**: Current and historical CPU usage
   - **Memory Usage**: Current and historical memory usage
   - **Network I/O**: Incoming and outgoing network traffic
   - **Deployment Status**: Current deployment status
   - **Request Count**: Number of requests processed
   - **Error Rate**: Percentage of failed requests

### Step 3: Configure Monitoring Intervals

1. Go to "Settings" tab
2. Set monitoring interval:
   - Development: 5 minutes
   - Staging: 1 minute
   - Production: 30 seconds
3. Save settings

### Step 4: View Historical Data

1. Click "Monitoring" tab
2. Select time range:
   - Last hour
   - Last 24 hours
   - Last 7 days
   - Last 30 days
3. View historical trends

### Step 5: Export Monitoring Data

1. Click "Monitoring" tab
2. Click "Export" button
3. Select format (CSV, JSON)
4. Download data

---

## Application Logging

### Step 1: Configure Application Logging

The application uses Python's logging module with JSON formatting:

```python
# In app/monitoring/logger.py
import logging
from pythonjsonlogger import jsonlogger

def setup_logging(log_level):
    """Configure centralized logging."""
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # JSON formatter for structured logging
    formatter = jsonlogger.JsonFormatter()
    
    # Console handler
    handler = logging.StreamHandler()
    handler.setFormatter(formatter)
    logger.addHandler(handler)
```

### Step 2: View Application Logs

1. In Railway dashboard, select your service
2. Go to "Logs" tab
3. View real-time logs
4. Logs are displayed in JSON format

### Step 3: Filter Logs

1. Click "Logs" tab
2. Use search box to filter:
   - By log level: `level:ERROR`
   - By service: `service:backend`
   - By keyword: `database connection`
   - By timestamp: `timestamp:2024-01-01`

### Step 4: Configure Log Retention

1. Go to "Settings" tab
2. Set log retention:
   - Development: 7 days
   - Staging: 14 days
   - Production: 30 days
3. Save settings

### Step 5: Export Logs

1. Click "Logs" tab
2. Select time range
3. Click "Export" button
4. Download logs (CSV or JSON)

### Step 6: Log Levels

The application uses standard Python logging levels:

```
DEBUG   - Detailed information for debugging
INFO    - General informational messages
WARNING - Warning messages for potential issues
ERROR   - Error messages for failures
CRITICAL - Critical errors requiring immediate attention
```

### Step 7: Structured Logging

All logs are in JSON format for easy parsing:

```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "logger": "app.services.google_apis",
  "message": "Fetching ranking data",
  "service": "backend",
  "request_id": "abc123",
  "duration_ms": 1234
}
```

---

## Health Checks

### Step 1: Configure Health Check Endpoint

The application provides multiple health check endpoints:

```python
# Basic health check
GET /health
Response: {"status": "healthy", "app": "AI SEO Agent SaaS", "version": "1.0.0"}

# Database health check
GET /health/db
Response: {"status": "healthy", "database": "connected", "tables": 10}

# Full health check
GET /health/full
Response: {
  "status": "healthy",
  "database": "connected",
  "redis": "connected",
  "google_apis": "connected",
  "timestamp": "2024-01-01T12:00:00Z"
}

# Database tables check
GET /health/db/tables
Response: {"tables": ["users", "goals", "agents", ...]}

# Database records check
GET /health/db/records
Response: {"users": 100, "goals": 50, "agents": 10}
```

### Step 2: Configure Railway Health Checks

1. In Railway dashboard, go to "Settings"
2. Configure health check:
   - **Health Check URL**: `/health`
   - **Interval**: 30 seconds
   - **Timeout**: 10 seconds
   - **Healthy Threshold**: 2 consecutive successes
   - **Unhealthy Threshold**: 3 consecutive failures

### Step 3: Test Health Endpoints

```bash
# Test basic health
curl https://api.yourdomain.com/health

# Test database health
curl https://api.yourdomain.com/health/db

# Test full health
curl https://api.yourdomain.com/health/full

# Test with verbose output
curl -v https://api.yourdomain.com/health
```

### Step 4: Monitor Health Check Status

1. Go to "Monitoring" tab
2. View health check status
3. Check for any failures
4. Review failure logs

### Step 5: Configure Health Check Alerts

1. Go to "Alerts" tab
2. Create alert for health check failures
3. Set notification channel
4. Test alert

---

## Metrics Collection

### Step 1: Configure Prometheus Metrics

The application collects Prometheus metrics:

```python
# In app/monitoring/metrics.py
from prometheus_client import Counter, Histogram, Gauge

# Request metrics
request_count = Counter('http_requests_total', 'Total HTTP requests')
request_duration = Histogram('http_request_duration_seconds', 'HTTP request duration')
request_size = Histogram('http_request_size_bytes', 'HTTP request size')
response_size = Histogram('http_response_size_bytes', 'HTTP response size')

# Database metrics
db_query_duration = Histogram('db_query_duration_seconds', 'Database query duration')
db_connection_pool_size = Gauge('db_connection_pool_size', 'Database connection pool size')

# API metrics
api_call_duration = Histogram('api_call_duration_seconds', 'External API call duration')
api_call_errors = Counter('api_call_errors_total', 'Total API call errors')

# Agent metrics
agent_execution_duration = Histogram('agent_execution_duration_seconds', 'Agent execution duration')
agent_execution_errors = Counter('agent_execution_errors_total', 'Total agent execution errors')
```

### Step 2: Expose Metrics Endpoint

```python
# In main.py
from prometheus_client import generate_latest

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return generate_latest()
```

### Step 3: Scrape Metrics

1. Configure Prometheus to scrape metrics:

```yaml
# prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'ai-seo-agent'
    static_configs:
      - targets: ['https://api.yourdomain.com:443']
    metrics_path: '/metrics'
```

### Step 4: View Metrics

1. Access Prometheus dashboard
2. Query metrics:
   - `http_requests_total` - Total requests
   - `http_request_duration_seconds` - Request latency
   - `db_query_duration_seconds` - Database query latency
   - `agent_execution_duration_seconds` - Agent execution time

### Step 5: Create Dashboards

Create Grafana dashboards to visualize metrics:

1. **Request Metrics Dashboard**
   - Request rate (requests/sec)
   - Request latency (p50, p95, p99)
   - Error rate (%)
   - Request size distribution

2. **Database Metrics Dashboard**
   - Query latency (p50, p95, p99)
   - Connection pool usage
   - Query count by type
   - Slow queries

3. **Agent Metrics Dashboard**
   - Agent execution time
   - Agent error rate
   - Agent success rate
   - Agent queue depth

4. **System Metrics Dashboard**
   - CPU usage
   - Memory usage
   - Network I/O
   - Disk usage

---

## Alert Configuration

### Step 1: Create Alert Rules

1. In Railway dashboard, go to "Alerts" tab
2. Click "Create Alert"
3. Configure alert:
   - **Name**: Descriptive alert name
   - **Condition**: Alert trigger condition
   - **Threshold**: Alert threshold value
   - **Duration**: How long condition must persist
   - **Notification**: Where to send alert

### Step 2: Configure Alert Conditions

Create alerts for:

**Performance Alerts:**
- High CPU usage (>80% for 5 minutes)
- High memory usage (>80% for 5 minutes)
- High request latency (p95 > 1000ms for 5 minutes)
- High error rate (>5% for 5 minutes)

**Availability Alerts:**
- Health check failures (3 consecutive failures)
- Database connection errors
- API integration failures
- Deployment failures

**Resource Alerts:**
- Low disk space (<10% remaining)
- Connection pool exhaustion
- Queue depth too high (>1000 items)

**Business Alerts:**
- Goal creation failures
- Agent execution failures
- Content generation failures
- Ranking update failures

### Step 3: Configure Notification Channels

1. Go to "Settings" → "Notifications"
2. Add notification channels:
   - Email
   - Slack
   - PagerDuty
   - Webhook

### Step 4: Test Alerts

1. Create test alert
2. Trigger alert condition
3. Verify notification received
4. Delete test alert

### Step 5: Alert Escalation

Configure escalation policy:

1. **Level 1**: Notify on-call engineer (email)
2. **Level 2**: Escalate to team lead after 15 minutes (Slack)
3. **Level 3**: Escalate to manager after 30 minutes (PagerDuty)
4. **Level 4**: Page on-call director after 60 minutes

---

## External Monitoring Integration

### Step 1: Integrate with Datadog

1. Create Datadog account
2. In Railway dashboard, go to "Integrations"
3. Select "Datadog"
4. Authorize Railway to access Datadog
5. Configure metrics collection

### Step 2: Integrate with New Relic

1. Create New Relic account
2. In Railway dashboard, go to "Integrations"
3. Select "New Relic"
4. Authorize Railway to access New Relic
5. Configure APM

### Step 3: Integrate with Sentry

1. Create Sentry account
2. In Railway dashboard, go to "Integrations"
3. Select "Sentry"
4. Authorize Railway to access Sentry
5. Configure error tracking

### Step 4: Integrate with Grafana

1. Create Grafana Cloud account
2. Configure Prometheus data source
3. Create dashboards
4. Set up alerts

### Step 5: Integrate with PagerDuty

1. Create PagerDuty account
2. Configure escalation policies
3. Set up on-call schedules
4. Configure alert routing

---

## Performance Monitoring

### Step 1: Monitor Request Performance

Track request metrics:

```
Metric                  Target      Alert Threshold
Response Time (p50)     <100ms      >200ms
Response Time (p95)     <500ms      >1000ms
Response Time (p99)     <1000ms     >2000ms
Error Rate              <1%         >5%
Throughput              >100 req/s  <50 req/s
```

### Step 2: Monitor Database Performance

Track database metrics:

```
Metric                  Target      Alert Threshold
Query Time (p50)        <50ms       >100ms
Query Time (p95)        <200ms      >500ms
Query Time (p99)        <500ms      >1000ms
Connection Pool Usage   <80%        >90%
Slow Queries            <5%         >10%
```

### Step 3: Monitor Agent Performance

Track agent metrics:

```
Metric                  Target      Alert Threshold
Execution Time (p50)    <5s         >10s
Execution Time (p95)    <30s        >60s
Success Rate            >95%        <90%
Error Rate              <5%         >10%
Queue Depth             <100        >500
```

### Step 4: Monitor System Resources

Track system metrics:

```
Metric                  Target      Alert Threshold
CPU Usage               <50%        >80%
Memory Usage            <60%        >80%
Disk Usage              <70%        >90%
Network I/O             <100Mbps    >500Mbps
```

### Step 5: Create Performance Baselines

1. Monitor metrics for 1 week
2. Calculate baseline values
3. Set alert thresholds at 2x baseline
4. Adjust thresholds based on experience

---

## Troubleshooting

### Logs Not Appearing

**Problem**: Application logs not showing in Railway dashboard

**Solution**:
1. Verify application is running
2. Check log level is set correctly
3. Verify logging is configured in main.py
4. Check for log buffering issues
5. Restart application

### Health Check Failing

**Problem**: Health check endpoint returns error

**Solution**:
1. Test health endpoint locally
2. Check database connection
3. Verify all required services are running
4. Check application logs for errors
5. Verify environment variables

### Metrics Not Collecting

**Problem**: Prometheus metrics not being collected

**Solution**:
1. Verify /metrics endpoint is accessible
2. Check Prometheus scrape configuration
3. Verify metrics are being generated
4. Check for network connectivity issues
5. Review Prometheus logs

### Alerts Not Firing

**Problem**: Alerts not triggering when conditions are met

**Solution**:
1. Verify alert condition is correct
2. Check alert threshold value
3. Verify notification channel is configured
4. Test alert manually
5. Check alert logs

### High Memory Usage

**Problem**: Application using too much memory

**Solution**:
1. Check for memory leaks in code
2. Monitor memory usage over time
3. Reduce connection pool size
4. Enable caching
5. Optimize database queries

---

## Monitoring Checklist

Before deploying to production:

- [ ] Health check endpoints configured
- [ ] Logging configured and tested
- [ ] Metrics collection enabled
- [ ] Alerts configured for critical metrics
- [ ] Notification channels configured
- [ ] Dashboards created
- [ ] Baseline metrics established
- [ ] Alert thresholds set appropriately
- [ ] Escalation policies defined
- [ ] Team trained on monitoring
- [ ] Runbooks created for common issues
- [ ] On-call schedule established

---

## References

- [Railway Monitoring Documentation](https://docs.railway.app/monitoring)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Python Logging](https://docs.python.org/3/library/logging.html)
- [FastAPI Monitoring](https://fastapi.tiangolo.com/advanced/monitoring/)

---

**Last Updated**: 2024  
**Version**: 1.0  
**Status**: Production Ready
