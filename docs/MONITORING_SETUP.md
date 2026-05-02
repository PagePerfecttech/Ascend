# Monitoring and Logging Setup Guide

## Overview

The AI SEO Agent SaaS Platform includes a comprehensive monitoring and logging infrastructure with:

- **Centralized Logging**: ELK Stack (Elasticsearch, Logstash, Kibana) for log aggregation and analysis
- **Application Performance Monitoring (APM)**: Prometheus for metrics collection
- **Distributed Tracing**: Custom tracing implementation for request tracking
- **Alerting**: AlertManager for alert management and routing
- **Dashboards**: Grafana for metrics visualization
- **Health Checks**: Built-in health check endpoints for component monitoring

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                      │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Monitoring Middleware                               │  │
│  │ - Request tracking                                  │  │
│  │ - Distributed tracing                              │  │
│  │ - Metrics collection                               │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────┬─────────────────────────────────────────────┘
                 │
        ┌────────┴────────┬──────────────┬──────────────┐
        │                 │              │              │
        ▼                 ▼              ▼              ▼
   ┌─────────┐      ┌──────────┐  ┌──────────┐  ┌──────────┐
   │ Logs    │      │ Metrics  │  │ Traces   │  │ Alerts   │
   │ (JSON)  │      │(Prometheus)│ │(Custom)  │  │(Rules)   │
   └────┬────┘      └────┬─────┘  └────┬─────┘  └────┬─────┘
        │                │             │             │
        ▼                ▼             ▼             ▼
   ┌─────────────────────────────────────────────────────┐
   │         Monitoring Stack (Docker Compose)          │
   │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
   │  │Elasticsearch│ Prometheus│  │ AlertManager    │ │
   │  └────┬─────┘  └────┬─────┘  └────┬─────────────┘ │
   │       │             │             │               │
   │       ▼             ▼             ▼               │
   │  ┌──────────────────────────────────────────────┐ │
   │  │         Grafana & Kibana Dashboards         │ │
   │  └──────────────────────────────────────────────┘ │
   └─────────────────────────────────────────────────────┘
```

## Components

### 1. Centralized Logging (ELK Stack)

#### Elasticsearch
- **Purpose**: Stores and indexes logs for fast searching
- **Port**: 9200
- **Configuration**: Single-node cluster for development
- **Data Retention**: Configurable via index lifecycle policies

#### Logstash
- **Purpose**: Processes and transforms logs before storage
- **Port**: 5000
- **Configuration**: Receives JSON logs from application

#### Kibana
- **Purpose**: Visualizes and analyzes logs
- **Port**: 5601
- **Features**:
  - Log search and filtering
  - Log pattern analysis
  - Custom dashboards
  - Alerting on log patterns

### 2. Application Performance Monitoring (APM)

#### Prometheus
- **Purpose**: Collects and stores metrics
- **Port**: 9090
- **Scrape Interval**: 15 seconds (configurable)
- **Data Retention**: 30 days (configurable)
- **Metrics Collected**:
  - HTTP request metrics (count, duration, status)
  - Database query metrics
  - Agent task metrics
  - Goal and ranking metrics
  - Traffic and backlink metrics
  - Cache hit/miss rates
  - System metrics (CPU, memory, disk)

#### Grafana
- **Purpose**: Visualizes metrics and creates dashboards
- **Port**: 3001
- **Default Credentials**: admin/admin
- **Features**:
  - Real-time dashboards
  - Custom alerts
  - Multi-datasource support
  - Export capabilities

### 3. Distributed Tracing

#### Custom Tracer
- **Purpose**: Tracks requests across services
- **Features**:
  - Trace ID generation
  - Span creation and tracking
  - Parent-child span relationships
  - Span tagging and logging
  - Trace duration calculation

#### Trace Endpoints
- `GET /api/v1/monitoring/traces/{trace_id}` - Get trace details

### 4. Alerting System

#### AlertManager
- **Purpose**: Manages and routes alerts
- **Port**: 9093
- **Features**:
  - Alert grouping and deduplication
  - Severity-based routing
  - Slack/PagerDuty integration
  - Alert inhibition rules
  - Custom receivers

#### Alert Rules
Pre-configured alerts for:
- High error rates (>5%)
- High response times (P95 > 1s)
- Database connection pool exhaustion
- Agent task failures
- Ranking drops
- Traffic drops
- Backlink loss
- Low cache hit rates
- High CPU/memory usage
- Disk space issues

### 5. Health Checks

#### Health Check Endpoints
- `GET /health` - Overall application health
- `GET /api/v1/monitoring/health` - Detailed health report
- `GET /api/v1/monitoring/health/components` - Component health status
- `GET /api/v1/monitoring/health/components/{component_name}` - Specific component health

#### Components Monitored
- Database connectivity
- Redis connectivity
- Agent orchestration
- API availability

## Setup Instructions

### Prerequisites
- Docker and Docker Compose
- Python 3.11+
- Poetry (for Python dependency management)

### 1. Install Dependencies

```bash
cd backend
poetry install
```

### 2. Start Monitoring Stack

```bash
# Start all monitoring services
docker-compose -f docker-compose.monitoring.yml up -d

# Verify services are running
docker-compose -f docker-compose.monitoring.yml ps
```

### 3. Configure Application

Update `backend/.env`:

```env
# Logging
LOG_LEVEL=INFO

# Monitoring
PROMETHEUS_ENABLED=true
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200
```

### 4. Start FastAPI Application

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Access Dashboards

- **Kibana** (Logs): http://localhost:5601
- **Grafana** (Metrics): http://localhost:3001 (admin/admin)
- **Prometheus** (Metrics UI): http://localhost:9090
- **AlertManager**: http://localhost:9093

## Monitoring Endpoints

### Metrics
- `GET /api/v1/monitoring/metrics` - Prometheus metrics in text format

### Health
- `GET /health` - Quick health check
- `GET /api/v1/monitoring/health` - Detailed health report
- `GET /api/v1/monitoring/health/components` - All components
- `GET /api/v1/monitoring/health/components/{name}` - Specific component

### Alerts
- `GET /api/v1/monitoring/alerts` - Active alerts
- `GET /api/v1/monitoring/alerts/history` - Alert history
- `GET /api/v1/monitoring/alerts/severity/{severity}` - Alerts by severity
- `POST /api/v1/monitoring/alerts/{alert_id}/acknowledge` - Acknowledge alert
- `POST /api/v1/monitoring/alerts/{alert_id}/resolve` - Resolve alert

### Traces
- `GET /api/v1/monitoring/traces/{trace_id}` - Get trace details

## Logging Configuration

### Log Levels
- `DEBUG`: Detailed information for debugging
- `INFO`: General informational messages
- `WARNING`: Warning messages for potentially harmful situations
- `ERROR`: Error messages for serious problems
- `CRITICAL`: Critical messages for very serious problems

### Log Format
Logs are output in JSON format for easy parsing and ingestion:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456",
  "level": "INFO",
  "logger": "app.routers.goals",
  "message": "Goal created successfully",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user_123",
  "goal_id": "goal_456",
  "environment": "production",
  "app_version": "1.0.0"
}
```

### Log Retention Policies

#### Elasticsearch
- **Hot Phase**: 7 days (active writes)
- **Warm Phase**: 14 days (read-only)
- **Cold Phase**: 30 days (archived)
- **Delete Phase**: 90 days (deleted)

Configure in Kibana:
1. Go to Stack Management > Index Lifecycle Policies
2. Create policy with above phases
3. Apply to log indices

## Metrics Collection

### HTTP Request Metrics
- `http_requests_total` - Total requests by method, endpoint, status
- `http_request_duration_seconds` - Request duration histogram

### Database Metrics
- `db_query_duration_seconds` - Query duration by type and table
- `db_connections_active` - Active database connections

### Agent Metrics
- `agent_tasks_total` - Total tasks by agent type and status
- `agent_task_duration_seconds` - Task duration by agent type
- `agent_errors_total` - Total errors by agent type and error type

### Business Metrics
- `goals_total` - Total active goals
- `goals_completed_total` - Total completed goals
- `rankings_tracked_total` - Total tracked rankings
- `ranking_changes_total` - Ranking changes by direction
- `organic_traffic_total` - Total organic traffic
- `backlinks_total` - Total backlinks
- `backlinks_acquired_total` - Total acquired backlinks
- `backlinks_lost_total` - Total lost backlinks
- `content_generated_total` - Content generated by type
- `content_published_total` - Content published by platform

### Cache Metrics
- `cache_hits_total` - Cache hits by type
- `cache_misses_total` - Cache misses by type

## Alerting Configuration

### Alert Severity Levels
- **CRITICAL**: Immediate action required (e.g., service down, data loss risk)
- **WARNING**: Attention needed (e.g., high error rate, performance degradation)
- **INFO**: Informational (e.g., goal completed, new backlink acquired)

### Alert Routing
Alerts are routed based on severity:
- **Critical**: Immediate Slack notification + PagerDuty
- **Warning**: Batched Slack notification (5-minute window)
- **Info**: Daily digest

### Custom Alert Rules

To add custom alert rules, edit `alert_rules.yml`:

```yaml
- alert: CustomAlert
  expr: |
    metric_name > threshold
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "Custom alert summary"
    description: "Custom alert description"
```

Then reload AlertManager:

```bash
curl -X POST http://localhost:9093/-/reload
```

## Distributed Tracing

### Trace Context
Each request is assigned a unique trace ID that flows through the system:

```
Request → Middleware → Service → Database
   ↓         ↓           ↓         ↓
trace_id: 550e8400-e29b-41d4-a716-446655440000
```

### Trace Headers
- `X-Request-ID`: Unique request identifier
- `X-Trace-ID`: Trace identifier for distributed tracing

### Accessing Traces
Traces are available via the API:

```bash
curl http://localhost:8000/api/v1/monitoring/traces/550e8400-e29b-41d4-a716-446655440000
```

Response:
```json
{
  "traceID": "550e8400-e29b-41d4-a716-446655440000",
  "spans": [
    {
      "spanID": "span_123",
      "operationName": "POST /api/v1/goals",
      "startTime": "2024-01-15T10:30:45.123456",
      "endTime": "2024-01-15T10:30:45.234567",
      "duration": 111.111,
      "status": "OK",
      "tags": {
        "http.method": "POST",
        "http.status_code": 201
      }
    }
  ]
}
```

## Performance Optimization

### Metrics Scraping
- Adjust scrape interval in `prometheus.yml` (default: 15s)
- Increase for less frequent updates, decrease for more frequent

### Log Retention
- Configure Elasticsearch index lifecycle policies
- Archive old logs to cold storage
- Delete logs after retention period

### Database Optimization
- Use connection pooling (PgBouncer)
- Index frequently queried columns
- Archive old metrics data

## Troubleshooting

### Elasticsearch Issues
```bash
# Check cluster health
curl http://localhost:9200/_cluster/health

# Check indices
curl http://localhost:9200/_cat/indices

# Delete old indices
curl -X DELETE http://localhost:9200/logs-*
```

### Prometheus Issues
```bash
# Check targets
curl http://localhost:9090/api/v1/targets

# Check alerts
curl http://localhost:9090/api/v1/alerts
```

### Grafana Issues
```bash
# Check datasources
curl http://localhost:3001/api/datasources

# Check dashboards
curl http://localhost:3001/api/search
```

## Best Practices

1. **Log Levels**: Use appropriate log levels to avoid log spam
2. **Metrics Naming**: Follow Prometheus naming conventions
3. **Alert Tuning**: Adjust alert thresholds based on baseline metrics
4. **Retention Policies**: Balance storage costs with data retention needs
5. **Dashboard Organization**: Group related metrics in dashboards
6. **Alert Routing**: Route alerts to appropriate teams/channels
7. **Regular Reviews**: Review monitoring setup quarterly

## Scaling Considerations

### For Production
1. **Multi-node Elasticsearch**: Use cluster for high availability
2. **Prometheus Federation**: Use federation for multi-cluster monitoring
3. **Dedicated Monitoring Infrastructure**: Separate monitoring from application
4. **Backup Strategy**: Regular backups of Elasticsearch and Prometheus data
5. **Alerting Redundancy**: Multiple AlertManager instances
6. **Log Archival**: Archive old logs to S3/GCS for long-term storage

### For High Volume
1. **Increase Prometheus retention**: Adjust `--storage.tsdb.retention.time`
2. **Elasticsearch sharding**: Configure appropriate shard count
3. **Logstash pipelines**: Use multiple pipelines for parallel processing
4. **Grafana caching**: Enable query caching for frequently used dashboards

## Integration with External Services

### Slack Integration
1. Create Slack webhook: https://api.slack.com/messaging/webhooks
2. Set `SLACK_WEBHOOK_URL` in `alertmanager.yml`
3. Configure channel in alert routes

### PagerDuty Integration
1. Create PagerDuty service key
2. Set `PAGERDUTY_SERVICE_KEY` in `alertmanager.yml`
3. Configure in critical alert routes

### Email Integration
1. Configure SMTP settings in AlertManager
2. Add email receiver in `alertmanager.yml`
3. Configure in alert routes

## References

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Elasticsearch Documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [AlertManager Documentation](https://prometheus.io/docs/alerting/latest/alertmanager/)
- [Kibana Documentation](https://www.elastic.co/guide/en/kibana/current/index.html)
