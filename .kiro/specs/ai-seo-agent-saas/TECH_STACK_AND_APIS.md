# Technology Stack and API Requirements
## AI SEO Agent SaaS Platform

---

## 1. Backend Technology Stack

### Core Framework & Language

#### Option A: Python (Recommended for AI/ML)
```
Language: Python 3.11+
Framework: FastAPI 0.104+
Async Runtime: asyncio + uvicorn
Type Checking: Pydantic v2
```

**Advantages**:
- Excellent AI/ML library ecosystem
- Native async/await support
- Strong data science libraries
- Easier LLM integration

**Disadvantages**:
- Slightly slower than Node.js
- GIL limitations for CPU-bound tasks

#### Option B: Node.js/TypeScript (Alternative for Performance)
```
Language: TypeScript 5.2+
Framework: NestJS 10+
Runtime: Node.js 20 LTS
Package Manager: pnpm
```

**Advantages**:
- Better performance for I/O operations
- Unified JavaScript ecosystem
- Excellent for real-time features
- Strong async support

**Disadvantages**:
- More complex AI/ML integration
- Requires more external services

### Recommendation
**Use Python + FastAPI** for the core platform due to superior AI/ML capabilities, then use Node.js for real-time features (WebSocket server, real-time dashboards).

---

## 2. Frontend Technology Stack

### Web Application
```
Framework: React 18.2+
Language: TypeScript 5.2+
State Management: Redux Toolkit 1.9+ or Zustand 4.4+
UI Framework: Material-UI (MUI) 5.14+ or Tailwind CSS 3.3+
Build Tool: Vite 5.0+
Package Manager: pnpm
```

**Key Libraries**:
- **Data Visualization**: Recharts 2.10+, Chart.js 4.4+
- **Tables**: TanStack React Table 8.10+
- **Forms**: React Hook Form 7.48+, Zod 3.22+
- **HTTP Client**: Axios 1.6+ or TanStack Query 5.28+
- **Real-time**: Socket.io-client 4.7+
- **Date/Time**: Day.js 1.11+
- **Notifications**: React Toastify 9.1+

### Mobile Application
```
Framework: React Native 0.72+ or Flutter 3.13+
Language: TypeScript (React Native) or Dart (Flutter)
State Management: Redux or Provider (Flutter)
Navigation: React Navigation or Flutter Navigator
```

**Recommendation**: React Native for code sharing with web, or Flutter for native performance.

### UI/UX Components
```
Component Library: Storybook 7.5+
Design System: Custom or Material Design
Accessibility: WCAG 2.1 AA compliance
```

---

## 3. Database Technology Stack

### Primary Database
```
Database: PostgreSQL 15+
Connection Pooling: PgBouncer 1.21+
ORM: SQLAlchemy 2.0+ (Python) or TypeORM 0.3+ (Node.js)
Migrations: Alembic (Python) or TypeORM migrations
```

**PostgreSQL Extensions**:
- `PostGIS 3.3+` - Geographic data and location-based queries
- `pg_trgm` - Full-text search optimization
- `uuid-ossp` - UUID generation
- `hstore` - Key-value storage
- `json` - JSON data type support

### Cache Layer
```
Cache: Redis 7.2+
Client: redis-py 5.0+ (Python) or ioredis 5.3+ (Node.js)
Cache Strategy: Redis Cluster for high availability
```

**Redis Use Cases**:
- Session management
- Real-time ranking data
- Frequently accessed metrics
- Agent task queues
- Rate limiting counters
- Pub/Sub for real-time updates

### Time-Series Database
```
Database: TimescaleDB 2.13+ (PostgreSQL extension) or InfluxDB 2.7+
Purpose: Store ranking history, traffic metrics, visibility scores
Retention: 2 years of data
```

**Recommendation**: TimescaleDB (built on PostgreSQL) for easier integration.

### Search & Analytics
```
Search Engine: Elasticsearch 8.10+
Purpose: Full-text search, competitor analysis, content indexing
Client: elasticsearch-py 8.10+ (Python)
```

### Document Store (Optional)
```
Database: MongoDB 7.0+ (optional, for unstructured data)
Purpose: Store AI-generated recommendations, execution reports
Client: pymongo 4.5+ (Python)
```

---

## 4. Message Queue & Task Processing

### Message Queue
```
Message Broker: RabbitMQ 3.12+ or Apache Kafka 3.6+
Purpose: Agent communication, task distribution, event streaming
```

**Recommendation**: RabbitMQ for simpler setup, Kafka for high-volume event streaming.

### Task Queue
```
Task Queue: Celery 5.3+ (Python) or Bull 4.11+ (Node.js)
Broker: Redis or RabbitMQ
Purpose: Async task execution, agent job scheduling
```

**Task Types**:
- Ranking data collection
- Content generation
- Backlink analysis
- Competitor monitoring
- Report generation
- Email notifications

### Scheduling
```
Scheduler: APScheduler 3.10+ (Python) or node-cron 3.0+ (Node.js)
Purpose: Scheduled tasks (daily, weekly, monthly)
```

---

## 5. AI/ML Technology Stack

### LLM Integration
```
Primary LLM: OpenAI GPT-4 Turbo or Claude 3 Opus
Fallback: Open-source models (Llama 2, Mistral)
LLM Framework: LangChain 0.1+ or LlamaIndex 0.9+
```

**LLM Use Cases**:
- Content generation and optimization
- Keyword research and analysis
- Competitor intelligence
- Recommendation generation
- Brand voice learning

### NLP & Text Processing
```
NLP Library: spaCy 3.7+ or NLTK 3.8+
Tokenization: Hugging Face Transformers 4.35+
Semantic Analysis: Sentence Transformers 2.2+
```

### Vector Database (for Embeddings)
```
Vector DB: Pinecone 2.2+ or Weaviate 1.21+
Purpose: Store and retrieve content embeddings
Use Cases: Semantic search, content similarity, topic clustering
```

### Machine Learning
```
ML Framework: TensorFlow 2.14+ or PyTorch 2.1+
Purpose: Predictive analytics, ranking forecasting
Scikit-learn 1.3+ for traditional ML algorithms
```

### Data Processing
```
Data Processing: Pandas 2.1+, NumPy 1.26+
Data Validation: Great Expectations 0.17+
```

---

## 6. Infrastructure & DevOps

### Container Orchestration
```
Container Runtime: Docker 24.0+
Orchestration: Kubernetes 1.28+ (EKS, GKE, or AKS)
Container Registry: Docker Hub, ECR, or GCR
```

### CI/CD Pipeline
```
Version Control: Git (GitHub, GitLab, or Bitbucket)
CI/CD: GitHub Actions, GitLab CI, or Jenkins
Artifact Repository: Docker Registry or Artifactory
```

### Cloud Providers (Choose One)
```
Primary: AWS (recommended for scale)
- EC2 for compute
- RDS for PostgreSQL
- ElastiCache for Redis
- S3 for file storage
- CloudFront for CDN
- Lambda for serverless tasks
- SQS/SNS for messaging

Alternative: Google Cloud Platform
- Compute Engine
- Cloud SQL
- Memorystore
- Cloud Storage
- Cloud CDN
- Cloud Functions
- Pub/Sub

Alternative: Microsoft Azure
- Virtual Machines
- Azure Database for PostgreSQL
- Azure Cache for Redis
- Blob Storage
- CDN
- Functions
- Service Bus
```

### Monitoring & Logging
```
Application Performance Monitoring (APM):
- New Relic 7.10+ or Datadog 1.18+
- Purpose: Performance tracking, error monitoring

Logging:
- ELK Stack (Elasticsearch, Logstash, Kibana) 8.10+
- Alternative: Datadog, Splunk, or CloudWatch

Metrics:
- Prometheus 2.48+ for metrics collection
- Grafana 10.2+ for visualization

Distributed Tracing:
- Jaeger 1.50+ or Datadog APM
- Purpose: Request tracing across services
```

### Security & Secrets Management
```
Secrets Management: HashiCorp Vault 1.15+ or AWS Secrets Manager
SSL/TLS: Let's Encrypt with auto-renewal
DDoS Protection: CloudFlare or AWS Shield
Web Application Firewall: AWS WAF or CloudFlare WAF
```

---

## 7. External Services & APIs

### Search Engine APIs

#### Google APIs
```
1. Google Search Console API
   - Endpoint: https://www.googleapis.com/webmasters/v3/
   - Purpose: Fetch rankings, impressions, clicks, CTR
   - Rate Limit: 600 queries/minute
   - Authentication: OAuth 2.0
   - Python Client: google-api-python-client 2.100+

2. Google Analytics 4 API
   - Endpoint: https://analyticsreporting.googleapis.com/v4/
   - Purpose: Fetch traffic, user behavior, conversions
   - Rate Limit: 50,000 requests/day
   - Authentication: OAuth 2.0
   - Python Client: google-analytics-python-client

3. Google Ads API
   - Endpoint: https://googleads.googleapis.com/
   - Purpose: Manage Google Ads campaigns
   - Rate Limit: Varies by operation
   - Authentication: OAuth 2.0
   - Python Client: google-ads 22.1+

4. Google Business Profile API
   - Endpoint: https://mybusinessbusinessinformation.googleapis.com/
   - Purpose: Manage local business listings
   - Authentication: OAuth 2.0
```

#### Bing/Microsoft APIs
```
1. Bing Webmaster Tools API
   - Endpoint: https://www.bing.com/webmaster/api/
   - Purpose: Fetch Bing rankings and data
   - Authentication: API Key
   - Rate Limit: 100 requests/minute

2. Microsoft Advertising API
   - Endpoint: https://api.ads.microsoft.com/
   - Purpose: Manage Bing Ads campaigns
   - Authentication: OAuth 2.0
```

#### Baidu API (Chinese Market)
```
Baidu Webmaster Tools API
- Endpoint: https://api.baidu.com/
- Purpose: Fetch Baidu rankings and data
- Authentication: API Key
- Rate Limit: Varies
```

#### Yandex API (Russian Market)
```
Yandex Webmaster API
- Endpoint: https://api.webmaster.yandex.net/
- Purpose: Fetch Yandex rankings and data
- Authentication: OAuth 2.0
```

### Content Management System APIs

#### WordPress
```
REST API: https://developer.wordpress.org/rest-api/
- Endpoint: /wp-json/wp/v2/
- Purpose: Create, update, publish posts
- Authentication: JWT or OAuth 2.0
- Rate Limit: Varies by host
- Python Client: wordpress-api 0.1.2+
```

#### Shopify
```
REST API: https://shopify.dev/api/admin-rest/
- Endpoint: https://{shop}.myshopify.com/admin/api/
- Purpose: Manage products, collections, content
- Authentication: OAuth 2.0 or API Key
- Rate Limit: 2 requests/second
- Python Client: shopify-python-api 15.0+
```

#### Medium
```
REST API: https://github.com/Medium/medium-api-docs
- Endpoint: https://api.medium.com/v1/
- Purpose: Publish articles
- Authentication: Bearer Token
- Rate Limit: 100 requests/hour
```

#### Webflow
```
REST API: https://developers.webflow.com/
- Endpoint: https://api.webflow.com/v1/
- Purpose: Manage collections and items
- Authentication: Bearer Token
- Rate Limit: 60 requests/minute
```

#### Wix
```
REST API: https://www.wix.com/velo/reference/wix-data
- Endpoint: https://www.wixapis.com/
- Purpose: Manage content and data
- Authentication: OAuth 2.0
```

### Social Media APIs

#### Twitter/X
```
API v2: https://developer.twitter.com/en/docs/twitter-api
- Endpoint: https://api.twitter.com/2/
- Purpose: Post content, track engagement
- Authentication: Bearer Token or OAuth 2.0
- Rate Limit: Varies by endpoint
- Python Client: tweepy 4.14+
```

#### LinkedIn
```
REST API: https://docs.microsoft.com/en-us/linkedin/
- Endpoint: https://api.linkedin.com/v2/
- Purpose: Post content, track engagement
- Authentication: OAuth 2.0
- Rate Limit: Varies by endpoint
- Python Client: linkedin-api 2.0+
```

#### Facebook
```
Graph API: https://developers.facebook.com/docs/graph-api
- Endpoint: https://graph.facebook.com/
- Purpose: Post content, track engagement
- Authentication: Access Token
- Rate Limit: Varies by endpoint
- Python Client: facebook-sdk 3.0+
```

#### Instagram
```
Graph API: https://developers.facebook.com/docs/instagram-api
- Endpoint: https://graph.instagram.com/
- Purpose: Post content, track engagement
- Authentication: Access Token
- Rate Limit: Varies by endpoint
```

#### TikTok
```
Business API: https://developers.tiktok.com/doc/business-api
- Endpoint: https://business-api.tiktok.com/
- Purpose: Post content, track engagement
- Authentication: Access Token
- Rate Limit: Varies by endpoint
```

### Email & Communication APIs

#### SendGrid
```
REST API: https://docs.sendgrid.com/api-reference/
- Endpoint: https://api.sendgrid.com/v3/
- Purpose: Send emails, manage templates
- Authentication: API Key
- Rate Limit: 100 requests/second
- Python Client: sendgrid 6.10+
```

#### Twilio
```
REST API: https://www.twilio.com/docs/usage/api
- Endpoint: https://api.twilio.com/
- Purpose: Send SMS, make calls
- Authentication: Account SID + Auth Token
- Rate Limit: Varies by service
- Python Client: twilio 8.10+
```

### Payment & Subscription APIs

#### Stripe
```
REST API: https://stripe.com/docs/api
- Endpoint: https://api.stripe.com/v1/
- Purpose: Process payments, manage subscriptions
- Authentication: API Key
- Rate Limit: 100 requests/second
- Python Client: stripe 7.4+
```

#### Paddle
```
REST API: https://developer.paddle.com/
- Endpoint: https://api.paddle.com/
- Purpose: Process payments, manage subscriptions
- Authentication: API Key
- Rate Limit: Varies
- Python Client: paddle-sdk 1.0+
```

### Data & Analytics APIs

#### SEO Tool APIs

**Ahrefs API**
```
REST API: https://ahrefs.com/api/
- Endpoint: https://api.ahrefs.com/
- Purpose: Backlink data, keyword research, competitor analysis
- Authentication: API Key
- Rate Limit: Varies by plan
- Python Client: ahrefs-api 1.0+
```

**SEMrush API**
```
REST API: https://developer.semrush.com/
- Endpoint: https://api.semrush.com/
- Purpose: Keyword research, competitor analysis, backlinks
- Authentication: API Key
- Rate Limit: Varies by plan
- Python Client: semrush-api 1.0+
```

**Moz API**
```
REST API: https://moz.com/help/guides/moz-api
- Endpoint: https://api.moz.com/
- Purpose: Domain authority, backlinks, keywords
- Authentication: API Key
- Rate Limit: Varies by plan
- Python Client: moz-api 1.0+
```

### AI Search Engine APIs

#### OpenAI API
```
REST API: https://platform.openai.com/docs/api-reference
- Endpoint: https://api.openai.com/v1/
- Purpose: Content generation, analysis, recommendations
- Authentication: API Key
- Rate Limit: Varies by plan
- Python Client: openai 1.3+
- Models: GPT-4 Turbo, GPT-3.5 Turbo
```

#### Anthropic Claude API
```
REST API: https://docs.anthropic.com/
- Endpoint: https://api.anthropic.com/
- Purpose: Content generation, analysis
- Authentication: API Key
- Rate Limit: Varies by plan
- Python Client: anthropic 0.7+
- Models: Claude 3 Opus, Claude 3 Sonnet
```

#### Google Gemini API
```
REST API: https://ai.google.dev/
- Endpoint: https://generativelanguage.googleapis.com/
- Purpose: Content generation, analysis
- Authentication: API Key
- Rate Limit: Varies by plan
- Python Client: google-generativeai 0.3+
```

#### Perplexity API
```
REST API: https://docs.perplexity.ai/
- Endpoint: https://api.perplexity.ai/
- Purpose: AI search results, citations
- Authentication: API Key
- Rate Limit: Varies by plan
```

### News & Content Monitoring APIs

#### NewsAPI
```
REST API: https://newsapi.org/
- Endpoint: https://newsapi.org/v2/
- Purpose: Monitor news mentions, brand mentions
- Authentication: API Key
- Rate Limit: 100 requests/day (free), more for paid
- Python Client: newsapi-python 0.1+
```

#### Mention API
```
REST API: https://mention.com/en/api/
- Endpoint: https://api.mention.com/
- Purpose: Monitor brand mentions across web
- Authentication: OAuth 2.0
- Rate Limit: Varies by plan
```

#### Brandwatch API
```
REST API: https://www.brandwatch.com/api/
- Endpoint: https://api.brandwatch.com/
- Purpose: Monitor brand mentions, sentiment analysis
- Authentication: API Key
- Rate Limit: Varies by plan
```

---

## 8. Development Tools & Libraries

### Python Ecosystem
```
Web Framework: FastAPI 0.104+
Async: asyncio, aiohttp 3.9+
Database ORM: SQLAlchemy 2.0+
Validation: Pydantic 2.5+
Testing: pytest 7.4+, pytest-asyncio 0.21+
Code Quality: Black 23.12+, Flake8 6.1+, mypy 1.7+
Logging: Python logging + structlog 23.2+
Environment: python-dotenv 1.0+
```

### Node.js Ecosystem (for Real-time Features)
```
Framework: Express 4.18+ or NestJS 10+
Async: async/await, Promise
Database: TypeORM 0.3+
Validation: class-validator 0.14+
Testing: Jest 29.7+
Code Quality: ESLint 8.55+, Prettier 3.1+
Logging: Winston 3.11+
Environment: dotenv 16.3+
```

### Testing & Quality Assurance
```
Unit Testing: pytest (Python), Jest (Node.js)
Integration Testing: pytest, Postman
Load Testing: Apache JMeter, Locust
Security Testing: OWASP ZAP, Bandit (Python)
Code Coverage: Coverage.py (Python), Istanbul (Node.js)
```

---

## 9. API Design Specifications

### REST API Standards
```
Base URL: https://api.platform.com/v1/
Content-Type: application/json
Authentication: Bearer Token (JWT)
Rate Limiting: X-RateLimit-* headers
Versioning: URL-based (/v1/, /v2/)
```

### API Response Format
```json
{
  "success": true,
  "data": {},
  "error": null,
  "meta": {
    "timestamp": "2024-01-01T00:00:00Z",
    "request_id": "uuid",
    "version": "1.0"
  }
}
```

### Error Response Format
```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {}
  },
  "meta": {
    "timestamp": "2024-01-01T00:00:00Z",
    "request_id": "uuid"
  }
}
```

### GraphQL Schema
```graphql
schema {
  query: Query
  mutation: Mutation
  subscription: Subscription
}

type Query {
  goal(id: ID!): Goal
  goals(filter: GoalFilter, limit: Int, offset: Int): [Goal]
  rankings(goalId: ID!): [Ranking]
  metrics(goalId: ID!): [Metric]
  # ... more queries
}

type Mutation {
  createGoal(input: CreateGoalInput!): Goal
  updateGoal(id: ID!, input: UpdateGoalInput!): Goal
  # ... more mutations
}

type Subscription {
  rankingUpdated(goalId: ID!): Ranking
  trafficAlert(goalId: ID!): Alert
  # ... more subscriptions
}
```

### Webhook Events
```
Webhook Format: POST to user-provided URL
Headers: X-Signature (HMAC-SHA256), X-Event-Type, X-Timestamp
Retry Policy: Exponential backoff (1s, 2s, 4s, 8s, 16s)
Timeout: 30 seconds
```

---

## 10. Security & Compliance

### Authentication
```
Method: OAuth 2.0 + JWT
Token Type: Bearer Token
Token Expiry: 1 hour (access), 7 days (refresh)
MFA: TOTP (Time-based One-Time Password)
```

### Encryption
```
At Rest: AES-256-GCM
In Transit: TLS 1.3
Key Management: AWS KMS or HashiCorp Vault
```

### Compliance
```
GDPR: Data privacy, right to be forgotten
CCPA: California Consumer Privacy Act
SOC 2 Type II: Security and availability
HIPAA: If handling health data
PCI DSS: If handling payment data
```

---

## 11. Deployment Architecture

### Development Environment
```
Local: Docker Compose
Database: PostgreSQL (local)
Cache: Redis (local)
Message Queue: RabbitMQ (local)
```

### Staging Environment
```
Kubernetes: 2-3 nodes
Database: RDS PostgreSQL (multi-AZ)
Cache: ElastiCache Redis
Message Queue: RabbitMQ or SQS
CDN: CloudFront
```

### Production Environment
```
Kubernetes: 5+ nodes (auto-scaling)
Database: RDS PostgreSQL (multi-AZ, read replicas)
Cache: ElastiCache Redis Cluster
Message Queue: SQS/SNS or Kafka
CDN: CloudFront
Load Balancer: Application Load Balancer
```

---

## 12. Recommended Tech Stack Summary

### Backend
- **Language**: Python 3.11+
- **Framework**: FastAPI 0.104+
- **Async**: asyncio + uvicorn
- **ORM**: SQLAlchemy 2.0+

### Frontend
- **Framework**: React 18.2+
- **Language**: TypeScript 5.2+
- **State**: Redux Toolkit or Zustand
- **UI**: Material-UI or Tailwind CSS
- **Build**: Vite 5.0+

### Databases
- **Primary**: PostgreSQL 15+
- **Cache**: Redis 7.2+
- **Time-Series**: TimescaleDB 2.13+
- **Search**: Elasticsearch 8.10+

### Message Queue
- **Broker**: RabbitMQ 3.12+
- **Task Queue**: Celery 5.3+

### AI/ML
- **LLM**: OpenAI GPT-4 or Claude 3
- **Framework**: LangChain 0.1+
- **NLP**: spaCy 3.7+
- **Embeddings**: Pinecone or Weaviate

### Infrastructure
- **Container**: Docker 24.0+
- **Orchestration**: Kubernetes 1.28+
- **Cloud**: AWS (recommended)
- **CI/CD**: GitHub Actions

### Monitoring
- **APM**: New Relic or Datadog
- **Logging**: ELK Stack
- **Metrics**: Prometheus + Grafana
- **Tracing**: Jaeger

---

## 13. API Integration Priority

### Phase 1 (MVP)
1. Google Search Console API
2. Google Analytics 4 API
3. WordPress REST API
4. OpenAI API
5. Stripe API

### Phase 2 (Core Features)
1. Bing Webmaster Tools API
2. Shopify API
3. Twitter/X API
4. LinkedIn API
5. Ahrefs API

### Phase 3 (Advanced Features)
1. Baidu API
2. Yandex API
3. SEMrush API
4. Moz API
5. Perplexity API

### Phase 4 (Enterprise)
1. Webflow API
2. Wix API
3. Medium API
4. Brandwatch API
5. Custom integrations

---

## 14. Cost Estimation (Monthly)

### Infrastructure
- AWS EC2 (Kubernetes): $2,000-$5,000
- RDS PostgreSQL: $500-$2,000
- ElastiCache Redis: $200-$500
- S3 + CloudFront: $100-$500
- **Subtotal**: $2,800-$8,000

### External APIs
- OpenAI API: $500-$2,000
- Google APIs: $100-$500
- Ahrefs API: $200-$1,000
- SEMrush API: $200-$1,000
- SendGrid: $50-$200
- **Subtotal**: $1,050-$4,700

### Services & Tools
- Datadog/New Relic: $300-$1,000
- GitHub Enterprise: $100-$300
- Slack: $50-$150
- Monitoring & Security: $200-$500
- **Subtotal**: $650-$1,950

### Total Monthly Cost: $4,500-$14,650

---

## 15. Implementation Timeline

### Week 1-2: Setup & Infrastructure
- Set up AWS account and Kubernetes cluster
- Configure CI/CD pipeline
- Set up monitoring and logging

### Week 3-4: Backend Foundation
- Implement FastAPI application structure
- Set up database schema and migrations
- Implement authentication and authorization

### Week 5-6: Core APIs
- Implement Google Search Console integration
- Implement Google Analytics integration
- Implement WordPress integration

### Week 7-8: Frontend Foundation
- Set up React application
- Implement authentication UI
- Implement dashboard layout

### Week 9-10: AI Agent Framework
- Implement agent orchestration system
- Implement LLM integration
- Implement task queue system

### Week 11-12: Core Features
- Implement goal management
- Implement ranking tracking
- Implement basic reporting

### Week 13-14: Testing & Optimization
- Unit and integration testing
- Performance optimization
- Security audit

### Week 15-16: Deployment & Launch
- Deploy to production
- User acceptance testing
- Launch MVP

---

## Conclusion

This tech stack provides:
- ✓ Scalability for enterprise deployments
- ✓ Strong AI/ML capabilities
- ✓ Real-time features and monitoring
- ✓ Comprehensive API integrations
- ✓ Security and compliance
- ✓ Cost-effective infrastructure
- ✓ Developer-friendly tools and libraries

The recommended stack balances performance, scalability, developer experience, and cost.
