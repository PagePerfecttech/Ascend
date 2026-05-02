# Task 2.1: Google APIs Integration - Complete Guide

## Overview

This guide provides comprehensive instructions for implementing Google APIs integration for the AI SEO Agent SaaS Platform. The integration enables the platform to retrieve organic traffic data, real-time ranking data, and campaign insights from Google Search Console, Google Analytics 4, and Google Ads APIs.

## Architecture

### Component Structure

```
app/services/
├── google_apis/
│   ├── __init__.py
│   ├── base_client.py          # Base Google API client with retry logic
│   ├── search_console.py       # Search Console API integration
│   ├── analytics.py            # Google Analytics 4 API integration
│   ├── ads.py                  # Google Ads API integration
│   └── cache_manager.py        # Redis caching layer
└── google_service.py           # Unified service interface

app/routers/
└── google_apis.py              # API endpoints

app/schemas/
└── google_apis.py              # Request/response schemas
```

### Data Flow

```
Client Request
    ↓
API Endpoint (google_apis.py)
    ↓
GoogleService (unified interface)
    ↓
Cache Check (CacheManager)
    ↓
If Cache Miss:
    ↓
Specific API Client (SearchConsole/Analytics/Ads)
    ↓
Base Client (error handling + retry logic)
    ↓
Google API
    ↓
Response → Cache → Client
```

## Setup Instructions

### Step 1: Google Cloud Project Setup

#### 1.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the following APIs:
   - Google Search Console API
   - Google Analytics Admin API
   - Google Analytics Data API
   - Google Ads API

#### 1.2 Create Service Account

1. Go to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Fill in the details:
   - Service account name: `ai-seo-agent-backend`
   - Service account ID: `ai-seo-agent-backend`
4. Click **Create and Continue**
5. Grant the following roles:
   - Search Console Editor
   - Analytics Editor
   - Google Ads Admin

#### 1.3 Create Service Account Key

1. Go to the service account details
2. Click **Keys** tab
3. Click **Add Key** → **Create new key**
4. Choose **JSON** format
5. Download the JSON file
6. Store securely (never commit to Git)

### Step 2: Environment Configuration

#### 2.1 Set Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# Google APIs Configuration
# Option 1: Use JSON credentials string (recommended for production)
GOOGLE_CREDENTIALS_JSON={"type":"service_account","project_id":"your-project-id",...}

# Option 2: Use credentials file path (for development)
# GOOGLE_CREDENTIALS_PATH=/path/to/credentials.json

# Google Search Console
GOOGLE_SEARCH_CONSOLE_SITE_URL=https://example.com

# Redis for caching
REDIS_URL=redis://localhost:6379

# API Caching TTLs (in seconds)
CACHE_TTL_RANKING_DATA=3600        # 1 hour
CACHE_TTL_TRAFFIC_DATA=21600       # 6 hours
CACHE_TTL_CAMPAIGN_DATA=86400      # 24 hours

# Retry Configuration
MAX_RETRIES=5
INITIAL_RETRY_DELAY=1.0
MAX_RETRY_DELAY=16.0
```

#### 2.2 Convert Credentials to JSON String

For production, convert the JSON credentials file to a single-line JSON string:

```bash
# On macOS/Linux
cat credentials.json | jq -c . | tr -d '\n'

# On Windows PowerShell
Get-Content credentials.json | ConvertFrom-Json | ConvertTo-Json -Compress
```

Then set as environment variable:

```bash
export GOOGLE_CREDENTIALS_JSON='{"type":"service_account",...}'
```

### Step 3: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
# or with Poetry
poetry install
```

### Step 4: Start Redis (for caching)

```bash
# Using Docker
docker run -d -p 6379:6379 redis:latest

# Or install locally
# macOS: brew install redis
# Linux: sudo apt-get install redis-server
# Windows: Download from https://github.com/microsoftarchive/redis/releases

# Start Redis
redis-server
```

## API Endpoints

### Search Console Endpoints

#### Get Search Analytics

**Endpoint**: `POST /api/v1/google/search-console/analytics`

**Request**:
```json
{
  "site_url": "https://example.com",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "dimensions": ["query", "page"]
}
```

**Response**:
```json
{
  "site_url": "https://example.com",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "dimensions": ["query", "page"],
  "rows": [
    {
      "keys": ["keyword", "https://example.com/page"],
      "impressions": 100,
      "clicks": 10,
      "ctr": 0.1,
      "position": 5.0
    }
  ],
  "total_rows": 1
}
```

#### Get Ranking Data

**Endpoint**: `POST /api/v1/google/search-console/rankings`

**Request**:
```json
{
  "site_url": "https://example.com",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response**:
```json
{
  "site_url": "https://example.com",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "ranking_data": [
    {
      "keyword": "test keyword",
      "page": "https://example.com/page",
      "impressions": 100,
      "clicks": 10,
      "ctr": 0.1,
      "position": 5.0
    }
  ],
  "total_keywords": 1
}
```

#### Get Crawl Statistics

**Endpoint**: `GET /api/v1/google/search-console/crawl-statistics?site_url=https://example.com`

**Response**:
```json
{
  "site_url": "https://example.com",
  "crawl_statistics": [
    {
      "type": "notFound",
      "count": 5
    },
    {
      "type": "serverError",
      "count": 2
    }
  ]
}
```

### Analytics Endpoints

#### Get Traffic Metrics

**Endpoint**: `POST /api/v1/google/analytics/traffic-metrics`

**Request**:
```json
{
  "property_id": "123456789",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "dimensions": ["date"],
  "metrics": ["activeUsers", "sessions", "screenPageViews"]
}
```

**Response**:
```json
{
  "property_id": "123456789",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "dimensions": ["date"],
  "metrics": ["activeUsers", "sessions", "screenPageViews"],
  "rows": [
    {
      "dimensionValues": ["2024-01-01"],
      "metricValues": [
        {"value": "100"},
        {"value": "50"},
        {"value": "200"}
      ]
    }
  ],
  "total_rows": 1
}
```

#### Get Organic Traffic

**Endpoint**: `POST /api/v1/google/analytics/organic-traffic`

**Request**:
```json
{
  "property_id": "123456789",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response**:
```json
{
  "property_id": "123456789",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "organic_traffic": [
    {
      "dimensionValues": ["2024-01-01", "google", "organic"],
      "metricValues": [
        {"value": "100"},
        {"value": "50"},
        {"value": "200"}
      ]
    }
  ],
  "total_rows": 1
}
```

#### Get Conversion Data

**Endpoint**: `POST /api/v1/google/analytics/conversions`

**Request**:
```json
{
  "property_id": "123456789",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response**:
```json
{
  "property_id": "123456789",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "conversion_data": [
    {
      "dimensionValues": ["2024-01-01", "purchase"],
      "metricValues": [
        {"value": "10"},
        {"value": "1000"}
      ]
    }
  ],
  "total_rows": 1
}
```

### Google Ads Endpoints

#### Get Campaign Data

**Endpoint**: `POST /api/v1/google/ads/campaigns`

**Request**:
```json
{
  "customer_id": "1234567890",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response**:
```json
{
  "customer_id": "1234567890",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "campaigns": [
    {
      "campaign_id": "123",
      "campaign_name": "Test Campaign",
      "campaign_status": "ENABLED",
      "impressions": 1000,
      "clicks": 100,
      "cost": 50.0,
      "conversions": 10,
      "conversion_value": 1000
    }
  ],
  "total_campaigns": 1
}
```

#### Get Keyword Data

**Endpoint**: `POST /api/v1/google/ads/keywords`

**Request**:
```json
{
  "customer_id": "1234567890",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31"
}
```

**Response**:
```json
{
  "customer_id": "1234567890",
  "start_date": "2024-01-01",
  "end_date": "2024-01-31",
  "keywords": [
    {
      "ad_group_id": "456",
      "ad_group_name": "Test Ad Group",
      "keyword": "test keyword",
      "match_type": "EXACT",
      "impressions": 100,
      "clicks": 10,
      "cost": 5.0,
      "conversions": 1,
      "conversion_value": 100
    }
  ],
  "total_keywords": 1
}
```

### Cache Management

#### Clear Cache

**Endpoint**: `DELETE /api/v1/google/cache?api_type=search_console`

**Parameters**:
- `api_type` (optional): `search_console`, `analytics`, `ads`, or omit for all

**Response**:
```json
{
  "message": "Cache cleared successfully",
  "deleted_keys": 5
}
```

## Error Handling

### Error Response Format

```json
{
  "error": "GoogleAPIError",
  "message": "Failed to fetch search analytics",
  "status_code": 400,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Common Errors

| Status Code | Error | Cause | Solution |
|-------------|-------|-------|----------|
| 400 | Bad Request | Invalid parameters | Check request format |
| 401 | Unauthorized | Invalid credentials | Verify Google credentials |
| 403 | Forbidden | Insufficient permissions | Check service account roles |
| 429 | Rate Limited | Too many requests | Retry with exponential backoff |
| 500 | Server Error | Google API error | Check Google API status |

### Retry Logic

The client automatically retries failed requests with exponential backoff:

- Initial delay: 1 second
- Max delay: 16 seconds
- Max retries: 5
- Backoff formula: `delay = min(initial_delay * 2^attempt, max_delay)`

## Caching Strategy

### Cache TTLs

- **Ranking Data**: 1 hour (3600 seconds)
- **Traffic Data**: 6 hours (21600 seconds)
- **Campaign Data**: 24 hours (86400 seconds)

### Cache Keys

Cache keys are generated from API type, method, and parameters:

```
search_console:search_analytics:end_date=2024-01-31:site_url=https://example.com:start_date=2024-01-01
```

### Cache Invalidation

Clear cache for specific API:

```python
service.clear_cache(api_type="search_console")
```

Clear all cache:

```python
service.clear_cache()
```

## Usage Examples

### Python

```python
from app.services.google_service import GoogleService

# Initialize service
service = GoogleService()

# Get search analytics
analytics = service.get_search_analytics(
    site_url="https://example.com",
    start_date="2024-01-01",
    end_date="2024-01-31",
    use_cache=True
)

# Get ranking data
rankings = service.get_ranking_data(
    site_url="https://example.com",
    use_cache=True
)

# Get traffic metrics
traffic = service.get_traffic_metrics(
    property_id="123456789",
    use_cache=True
)

# Get campaign data
campaigns = service.get_campaign_data(
    customer_id="1234567890",
    use_cache=True
)

# Clear cache
service.clear_cache(api_type="search_console")

# Close service
service.close()
```

### cURL

```bash
# Get search analytics
curl -X POST http://localhost:8000/api/v1/google/search-console/analytics \
  -H "Content-Type: application/json" \
  -d '{
    "site_url": "https://example.com",
    "start_date": "2024-01-01",
    "end_date": "2024-01-31"
  }'

# Get ranking data
curl -X POST http://localhost:8000/api/v1/google/search-console/rankings \
  -H "Content-Type: application/json" \
  -d '{
    "site_url": "https://example.com",
    "start_date": "2024-01-01",
    "end_date": "2024-01-31"
  }'

# Get traffic metrics
curl -X POST http://localhost:8000/api/v1/google/analytics/traffic-metrics \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "123456789",
    "start_date": "2024-01-01",
    "end_date": "2024-01-31"
  }'

# Get campaign data
curl -X POST http://localhost:8000/api/v1/google/ads/campaigns \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "1234567890",
    "start_date": "2024-01-01",
    "end_date": "2024-01-31"
  }'

# Clear cache
curl -X DELETE http://localhost:8000/api/v1/google/cache?api_type=search_console
```

## Testing

### Run Unit Tests

```bash
cd backend
pytest tests/unit/test_google_apis.py -v
```

### Run Integration Tests

```bash
pytest tests/integration/ -v
```

### Run All Tests with Coverage

```bash
pytest --cov=app tests/ -v
```

## Troubleshooting

### Issue: "Google credentials not configured"

**Solution**: Set either `GOOGLE_CREDENTIALS_JSON` or `GOOGLE_CREDENTIALS_PATH` environment variable.

### Issue: "Rate limited by Google API"

**Solution**: The client automatically retries with exponential backoff. If still failing, increase `MAX_RETRIES` or `MAX_RETRY_DELAY`.

### Issue: "Redis connection failed"

**Solution**: Ensure Redis is running. If not using Redis, set `REDIS_URL` to empty string to disable caching.

### Issue: "Insufficient permissions"

**Solution**: Verify the service account has the required roles:
- Search Console Editor
- Analytics Editor
- Google Ads Admin

### Issue: "Invalid site URL"

**Solution**: Ensure the site URL is verified in Google Search Console and matches the format: `https://example.com`

## Performance Optimization

### Caching Best Practices

1. **Use caching for frequently accessed data**: Set `use_cache=True` for repeated queries
2. **Adjust TTLs based on data freshness requirements**: Shorter TTLs for real-time data
3. **Clear cache when data changes**: Call `clear_cache()` after updates
4. **Monitor cache hit rate**: Track cache effectiveness

### API Rate Limiting

1. **Batch requests**: Combine multiple queries into single requests
2. **Use pagination**: Limit rows returned per request
3. **Implement request queuing**: Queue requests to avoid rate limits
4. **Monitor quota usage**: Track API quota consumption

## Security Considerations

1. **Never commit credentials**: Use environment variables or secrets manager
2. **Rotate credentials regularly**: Update service account keys periodically
3. **Use HTTPS**: Always use HTTPS for API communication
4. **Validate input**: Sanitize all user inputs
5. **Log securely**: Never log sensitive data like credentials

## Monitoring and Logging

### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General information about API calls
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for failed operations

### Example Logs

```
INFO - Google API credentials initialized for webmasters
INFO - Search Console client initialized
DEBUG - Fetching search analytics for https://example.com from 2024-01-01 to 2024-01-31
DEBUG - Retrieved 100 search analytics rows
DEBUG - Cache hit for key: search_console:search_analytics:...
INFO - Google service closed
```

## Acceptance Criteria Validation

- ✅ Google Search Console data is retrievable
- ✅ Google Analytics 4 data is retrievable
- ✅ Google Ads data is retrievable
- ✅ API responses are cached
- ✅ Error handling and retries work

## Next Steps

1. **Task 2.2**: Build LLM Integration Layer
2. **Task 2.3**: Create AI Agent Framework
3. **Task 2.4**: Implement SEO Analysis Engine

## Support and Resources

- [Google Search Console API Documentation](https://developers.google.com/webmaster-tools)
- [Google Analytics Data API Documentation](https://developers.google.com/analytics/devguides/reporting/data/v1)
- [Google Ads API Documentation](https://developers.google.com/google-ads/api)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Redis Documentation](https://redis.io/documentation)

---

**Status**: ✅ Complete
**Last Updated**: 2024
**Maintained By**: Development Team
