# Database Schema Documentation

## Overview

The AI SEO Agent SaaS Platform uses PostgreSQL as its primary database with SQLAlchemy ORM for data access. The schema consists of 10 core entities that support the complete SEO optimization workflow.

## Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  User (1) ──────────────────┬──────────────────────────────┐   │
│   - id (PK)                 │                              │   │
│   - email (UNIQUE)          │                              │   │
│   - password_hash           │                              │   │
│   - first_name              │                              │   │
│   - last_name               │                              │   │
│   - company_name            │                              │   │
│   - role                    │                              │   │
│   - subscription_tier       │                              │   │
│   - is_active               │                              │   │
│   - preferences (JSON)      │                              │   │
│   - created_at              │                              │   │
│   - updated_at              │                              │   │
│                             │                              │   │
│                             ▼                              ▼   │
│                    SEOGoal (N)              BrandMention (N)   │
│                    - id (PK)                - id (PK)          │
│                    - user_id (FK)           - user_id (FK)     │
│                    - name                   - mention_text     │
│                    - description            - source_url       │
│                    - target_keywords        - source_type      │
│                    - target_locations       - sentiment        │
│                    - desired_ranking_pos    - has_link         │
│                    - optimization_dims      - discovered_at    │
│                    - status                 - status           │
│                    - target_website_url     - created_at       │
│                    - baseline_metrics       - updated_at       │
│                    - current_metrics                           │
│                    - assigned_agents                           │
│                    - created_at                                │
│                    - updated_at                                │
│                    │                                           │
│                    ├─────────────────────────────────────┐     │
│                    │                                     │     │
│                    ▼                                     ▼     │
│            RankingRecord (N)                    ExecutionLog   │
│            - id (PK)                           - id (PK)       │
│            - goal_id (FK)                      - agent_id (FK) │
│            - keyword                          - goal_id (FK)   │
│            - location                         - task_type      │
│            - search_engine                    - status         │
│            - ranking_position                 - start_time     │
│            - search_volume                    - end_time       │
│            - keyword_difficulty               - actions_taken  │
│            - recorded_at                      - results        │
│            - url_ranking                      - errors         │
│            - traffic_estimate                 - metrics_impact │
│            - created_at                       - created_at     │
│            - updated_at                       - updated_at     │
│                                                                 │
│            Backlink (N)                                        │
│            - id (PK)                                           │
│            - goal_id (FK)                                      │
│            - source_url                                        │
│            - target_url                                        │
│            - anchor_text                                       │
│            - domain_authority                                  │
│            - page_authority                                    │
│            - link_type                                         │
│            - status                                            │
│            - discovered_at                                     │
│            - lost_at                                           │
│            - quality_score                                     │
│            - created_at                                        │
│            - updated_at                                        │
│                                                                 │
│            Content (N)                                         │
│            - id (PK)                                           │
│            - goal_id (FK)                                      │
│            - title                                             │
│            - content                                           │
│            - content_type                                      │
│            - target_keywords                                   │
│            - status                                            │
│            - seo_score                                         │
│            - performance_metrics                               │
│            - published_at                                      │
│            - variations                                        │
│            - created_at                                        │
│            - updated_at                                        │
│                                                                 │
│            Competitor (N)                                      │
│            - id (PK)                                           │
│            - goal_id (FK)                                      │
│            - domain                                            │
│            - keywords_ranking                                  │
│            - backlink_count                                    │
│            - estimated_traffic                                │
│            - content_strategy                                  │
│            - last_analyzed_at                                  │
│            - analysis_frequency                                │
│            - created_at                                        │
│            - updated_at                                        │
│                                                                 │
│            AnalyticsMetric (N)                                 │
│            - id (PK)                                           │
│            - goal_id (FK)                                      │
│            - metric_type                                       │
│            - metric_value                                      │
│            - recorded_at                                       │
│            - dimension                                         │
│            - comparison_value                                  │
│            - created_at                                        │
│            - updated_at                                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘

AIAgent (Independent)
- id (PK)
- agent_type
- status
- assigned_goals
- current_task
- performance_metrics
- configuration
- created_at
- updated_at
  │
  └─── ExecutionLog (N) [references both AIAgent and SEOGoal]
```

## Core Entities

### 1. User
Stores user account information and authentication credentials.

**Table:** `users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | User's email address |
| password_hash | VARCHAR(255) | NOT NULL | Hashed password |
| first_name | VARCHAR(100) | | User's first name |
| last_name | VARCHAR(100) | | User's last name |
| company_name | VARCHAR(255) | | User's company |
| role | VARCHAR(50) | NOT NULL, DEFAULT='analyst' | User role (admin, manager, analyst, viewer) |
| subscription_tier | VARCHAR(50) | NOT NULL, DEFAULT='starter' | Subscription level |
| is_active | BOOLEAN | NOT NULL, DEFAULT=true | Account active status |
| preferences | JSON | NOT NULL, DEFAULT='{}' | User preferences |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_user_email_active` (email, is_active)
- `idx_user_subscription_tier` (subscription_tier)
- `idx_user_role` (role)

**Relationships:**
- One-to-Many: User → SEOGoal
- One-to-Many: User → BrandMention

---

### 2. SEO Goal
Stores SEO optimization goals with target keywords, locations, and desired rankings.

**Table:** `seo_goals`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| user_id | UUID | FK(users.id), NOT NULL | Reference to user |
| name | VARCHAR(255) | NOT NULL | Goal name |
| description | TEXT | | Goal description |
| target_keywords | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Target keywords |
| target_locations | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Target locations |
| desired_ranking_positions | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Desired positions |
| optimization_dimensions | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Optimization types |
| status | VARCHAR(50) | NOT NULL, DEFAULT='active' | Goal status |
| target_website_url | VARCHAR(500) | | Website URL |
| baseline_metrics | JSON | NOT NULL, DEFAULT='{}' | Baseline metrics |
| current_metrics | JSON | NOT NULL, DEFAULT='{}' | Current metrics |
| assigned_agents | ARRAY(UUID) | NOT NULL, DEFAULT='{}' | Assigned agent IDs |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_seo_goal_user_id_status` (user_id, status)
- `idx_seo_goal_status` (status)
- `idx_seo_goal_user_id` (user_id)

**Relationships:**
- Many-to-One: SEOGoal → User
- One-to-Many: SEOGoal → RankingRecord
- One-to-Many: SEOGoal → Backlink
- One-to-Many: SEOGoal → Content
- One-to-Many: SEOGoal → Competitor
- One-to-Many: SEOGoal → AnalyticsMetric
- One-to-Many: SEOGoal → ExecutionLog

---

### 3. AI Agent
Stores information about specialized AI agents that execute SEO strategies.

**Table:** `ai_agents`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| agent_type | VARCHAR(50) | NOT NULL | Agent type (GSO, ASO, NLP, LLM, AEO, GEO, SXO, LEO, AIO, Quantum) |
| status | VARCHAR(50) | NOT NULL, DEFAULT='idle' | Agent status (idle, executing, paused, error) |
| assigned_goals | ARRAY(UUID) | NOT NULL, DEFAULT='{}' | Assigned goal IDs |
| current_task | JSON | NOT NULL, DEFAULT='{}' | Current task info |
| performance_metrics | JSON | NOT NULL, DEFAULT='{}' | Performance data |
| configuration | JSON | NOT NULL, DEFAULT='{}' | Agent configuration |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_ai_agent_type_status` (agent_type, status)
- `idx_ai_agent_status` (status)
- `idx_ai_agent_type` (agent_type)

**Relationships:**
- One-to-Many: AIAgent → ExecutionLog

---

### 4. Execution Log
Stores detailed logs of AI agent task execution.

**Table:** `execution_logs`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| agent_id | UUID | FK(ai_agents.id), NOT NULL | Reference to agent |
| goal_id | UUID | FK(seo_goals.id), NOT NULL | Reference to goal |
| task_type | VARCHAR(100) | NOT NULL | Type of task |
| status | VARCHAR(50) | NOT NULL, DEFAULT='pending' | Task status |
| start_time | DATETIME | | Task start time |
| end_time | DATETIME | | Task end time |
| actions_taken | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Actions performed |
| results | JSON | NOT NULL, DEFAULT='{}' | Task results |
| errors | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Error messages |
| metrics_impact | JSON | NOT NULL, DEFAULT='{}' | Impact on metrics |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_execution_log_agent_id_status` (agent_id, status)
- `idx_execution_log_goal_id_status` (goal_id, status)
- `idx_execution_log_status` (status)
- `idx_execution_log_task_type` (task_type)
- `idx_execution_log_created_at` (created_at)

**Relationships:**
- Many-to-One: ExecutionLog → AIAgent
- Many-to-One: ExecutionLog → SEOGoal

---

### 5. Ranking Record
Stores keyword ranking data for each keyword-location combination.

**Table:** `ranking_records`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| goal_id | UUID | FK(seo_goals.id), NOT NULL | Reference to goal |
| keyword | VARCHAR(500) | NOT NULL | Target keyword |
| location | VARCHAR(255) | NOT NULL | Target location |
| search_engine | VARCHAR(50) | NOT NULL, DEFAULT='google' | Search engine |
| ranking_position | INTEGER | | Current ranking position |
| search_volume | INTEGER | | Monthly search volume |
| keyword_difficulty | FLOAT | | Keyword difficulty score |
| recorded_at | DATETIME | NOT NULL | Recording timestamp |
| url_ranking | VARCHAR(500) | | URL that is ranking |
| traffic_estimate | INTEGER | | Estimated monthly traffic |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_ranking_record_goal_id_keyword_location` (goal_id, keyword, location)
- `idx_ranking_record_goal_id_recorded_at` (goal_id, recorded_at)
- `idx_ranking_record_keyword_location` (keyword, location)
- `idx_ranking_record_recorded_at` (recorded_at)

**Relationships:**
- Many-to-One: RankingRecord → SEOGoal

---

### 6. Backlink
Stores information about backlinks pointing to the user's website.

**Table:** `backlinks`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| goal_id | UUID | FK(seo_goals.id), NOT NULL | Reference to goal |
| source_url | VARCHAR(500) | NOT NULL | Source URL |
| target_url | VARCHAR(500) | NOT NULL | Target URL |
| anchor_text | VARCHAR(500) | | Anchor text |
| domain_authority | FLOAT | | Domain authority score |
| page_authority | FLOAT | | Page authority score |
| link_type | VARCHAR(50) | NOT NULL, DEFAULT='dofollow' | Link type |
| status | VARCHAR(50) | NOT NULL, DEFAULT='active' | Link status |
| discovered_at | DATETIME | NOT NULL | Discovery timestamp |
| lost_at | DATETIME | | Loss timestamp |
| quality_score | FLOAT | | Quality score (0-100) |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_backlink_goal_id_status` (goal_id, status)
- `idx_backlink_source_url` (source_url)
- `idx_backlink_status` (status)
- `idx_backlink_discovered_at` (discovered_at)

**Relationships:**
- Many-to-One: Backlink → SEOGoal

---

### 7. Content
Stores blog posts, landing pages, guides, and other generated content.

**Table:** `content`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| goal_id | UUID | FK(seo_goals.id), NOT NULL | Reference to goal |
| title | VARCHAR(500) | NOT NULL | Content title |
| content | TEXT | NOT NULL | Content body |
| content_type | VARCHAR(100) | NOT NULL, DEFAULT='blog_post' | Type of content |
| target_keywords | ARRAY(VARCHAR) | NOT NULL, DEFAULT='{}' | Target keywords |
| status | VARCHAR(50) | NOT NULL, DEFAULT='draft' | Content status |
| seo_score | FLOAT | | SEO score (0-100) |
| performance_metrics | JSON | NOT NULL, DEFAULT='{}' | Performance data |
| published_at | DATETIME | | Publication timestamp |
| variations | JSON | NOT NULL, DEFAULT='[]' | Content variations |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_content_goal_id_status` (goal_id, status)
- `idx_content_status` (status)
- `idx_content_content_type` (content_type)
- `idx_content_published_at` (published_at)

**Relationships:**
- Many-to-One: Content → SEOGoal

---

### 8. Competitor
Stores competitor analysis data.

**Table:** `competitors`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| goal_id | UUID | FK(seo_goals.id), NOT NULL | Reference to goal |
| domain | VARCHAR(255) | NOT NULL | Competitor domain |
| keywords_ranking | JSON | NOT NULL, DEFAULT='[]' | Keywords they rank for |
| backlink_count | INTEGER | | Number of backlinks |
| estimated_traffic | INTEGER | | Estimated monthly traffic |
| content_strategy | JSON | NOT NULL, DEFAULT='{}' | Content strategy analysis |
| last_analyzed_at | DATETIME | | Last analysis timestamp |
| analysis_frequency | VARCHAR(50) | NOT NULL, DEFAULT='weekly' | Analysis frequency |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_competitor_goal_id_domain` (goal_id, domain)
- `idx_competitor_domain` (domain)
- `idx_competitor_last_analyzed_at` (last_analyzed_at)

**Relationships:**
- Many-to-One: Competitor → SEOGoal

---

### 9. Brand Mention
Stores brand mentions across websites, blogs, news, and social media.

**Table:** `brand_mentions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| user_id | UUID | FK(users.id), NOT NULL | Reference to user |
| mention_text | VARCHAR(1000) | NOT NULL | Mention text |
| source_url | VARCHAR(500) | NOT NULL | Source URL |
| source_type | VARCHAR(50) | NOT NULL, DEFAULT='website' | Source type |
| sentiment | VARCHAR(50) | NOT NULL, DEFAULT='neutral' | Sentiment |
| has_link | BOOLEAN | NOT NULL, DEFAULT=false | Has link flag |
| discovered_at | DATETIME | NOT NULL | Discovery timestamp |
| status | VARCHAR(50) | NOT NULL, DEFAULT='new' | Mention status |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_brand_mention_user_id_status` (user_id, status)
- `idx_brand_mention_user_id_has_link` (user_id, has_link)
- `idx_brand_mention_sentiment` (sentiment)
- `idx_brand_mention_discovered_at` (discovered_at)

**Relationships:**
- Many-to-One: BrandMention → User

---

### 10. Analytics Metric
Stores time-series SEO metrics and analytics data.

**Table:** `analytics_metrics`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PK | Unique identifier |
| goal_id | UUID | FK(seo_goals.id), NOT NULL | Reference to goal |
| metric_type | VARCHAR(100) | NOT NULL | Type of metric |
| metric_value | FLOAT | NOT NULL | Metric value |
| recorded_at | DATETIME | NOT NULL | Recording timestamp |
| dimension | VARCHAR(255) | | Metric dimension |
| comparison_value | FLOAT | | Previous period value |
| created_at | DATETIME | NOT NULL | Creation timestamp |
| updated_at | DATETIME | NOT NULL | Last update timestamp |

**Indexes:**
- `idx_analytics_metric_goal_id_metric_type` (goal_id, metric_type)
- `idx_analytics_metric_goal_id_recorded_at` (goal_id, recorded_at)
- `idx_analytics_metric_metric_type_recorded_at` (metric_type, recorded_at)
- `idx_analytics_metric_recorded_at` (recorded_at)

**Relationships:**
- Many-to-One: AnalyticsMetric → SEOGoal

---

## Database Migrations

### Migration Framework

The project uses **Alembic** for database migrations. All migrations are version-controlled and can be applied or rolled back consistently across environments.

**Configuration Files:**
- `alembic.ini` - Alembic configuration
- `migrations/env.py` - Migration environment setup
- `migrations/versions/` - Migration files directory

### Running Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade 001

# Rollback to previous migration
alembic downgrade -1

# Rollback all migrations
alembic downgrade base

# Show current migration version
alembic current

# Show migration history
alembic history
```

### Creating New Migrations

```bash
# Auto-generate migration based on model changes
alembic revision --autogenerate -m "Description of changes"

# Create empty migration
alembic revision -m "Description of changes"
```

### Initial Migration

The initial migration (`001_initial_migration.py`) creates all 10 core entities with:
- All required columns and data types
- Primary key constraints
- Foreign key constraints with CASCADE delete
- Unique constraints (e.g., user email)
- Default values for status fields
- All performance indexes

**Tables Created:**
1. `users` - User accounts and authentication
2. `ai_agents` - AI agent definitions
3. `seo_goals` - SEO optimization goals
4. `execution_logs` - Agent execution logs
5. `ranking_records` - Keyword rankings
6. `backlinks` - Backlink tracking
7. `content` - Generated content
8. `competitors` - Competitor analysis
9. `brand_mentions` - Brand mention tracking
10. `analytics_metrics` - SEO metrics

### Migration Testing

Comprehensive migration tests are included in `tests/test_migrations.py`:

**Test Coverage:**
- Table structure validation
- Column presence and types
- Index creation
- Foreign key constraints
- Cascade delete behavior
- Default values
- Data integrity
- Constraint enforcement

**Running Migration Tests:**
```bash
# Run all migration tests
pytest tests/test_migrations.py -v

# Run specific test class
pytest tests/test_migrations.py::TestMigrationStructure -v

# Run specific test
pytest tests/test_migrations.py::TestMigrationStructure::test_all_tables_exist -v
```

### Relationship Testing

Relationship tests are included in `tests/test_relationships.py`:

**Test Coverage:**
- One-to-Many relationships
- Foreign key references
- Cascade delete behavior
- Relationship loading
- Data integrity across relationships

**Running Relationship Tests:**
```bash
# Run all relationship tests
pytest tests/test_relationships.py -v

# Run specific relationship test
pytest tests/test_relationships.py::TestUserRelationships -v
```

## Seeding Data

To populate the database with sample data for testing:

```bash
python scripts/seed_data.py
```

This will create:
- 2 sample users
- 10 AI agents (one for each optimization dimension)
- 2 SEO goals
- 2 execution logs
- 2 ranking records
- 2 backlinks
- 2 content pieces
- 2 competitors
- 2 brand mentions
- 3 analytics metrics

## Performance Considerations

### Indexes
All frequently queried columns have indexes to optimize query performance:
- User lookups by email and active status
- Goal lookups by user and status
- Ranking records by goal and keyword-location combination
- Execution logs by agent, goal, and status
- Analytics metrics by goal and metric type

### Query Optimization Tips
1. Always filter by `goal_id` when querying goal-related entities
2. Use `recorded_at` index for time-range queries on metrics and rankings
3. Batch insert operations when possible
4. Use connection pooling for concurrent access

### Scaling Considerations
- For large datasets, consider partitioning `ranking_records` and `analytics_metrics` by date
- Use read replicas for analytics queries
- Implement caching for frequently accessed metrics
- Archive old execution logs periodically

## Data Integrity

### Foreign Key Constraints
- All foreign keys have `ON DELETE CASCADE` to maintain referential integrity
- Deleting a user cascades to all their goals, mentions, and related data
- Deleting a goal cascades to all related rankings, backlinks, content, etc.

### Unique Constraints
- User email addresses are unique
- Combination of goal_id, keyword, and location is unique for ranking records

## Backup and Recovery

### Backup Strategy
- Daily full backups
- Hourly incremental backups
- Backups stored in geographically distributed locations

### Recovery Procedures
- RTO (Recovery Time Objective): 1 hour
- RPO (Recovery Point Objective): 15 minutes
- Monthly disaster recovery drills

## Monitoring and Maintenance

### Key Metrics to Monitor
- Query performance (p95 latency)
- Index usage and fragmentation
- Table size and growth rate
- Connection pool utilization
- Replication lag (if using replicas)

### Maintenance Tasks
- Analyze tables weekly
- Reindex fragmented indexes monthly
- Vacuum tables to reclaim space
- Update table statistics regularly


## Relationship Documentation

### User Relationships

**User → SEOGoal (One-to-Many)**
- A user can have multiple SEO goals
- Cascade delete: Deleting a user deletes all their goals
- Lazy loading: Goals are loaded on demand

**User → BrandMention (One-to-Many)**
- A user can have multiple brand mentions
- Cascade delete: Deleting a user deletes all their mentions
- Lazy loading: Mentions are loaded on demand

### SEOGoal Relationships

**SEOGoal → RankingRecord (One-to-Many)**
- A goal can have multiple ranking records (one per keyword-location combination)
- Cascade delete: Deleting a goal deletes all its ranking records
- Used for tracking keyword rankings over time

**SEOGoal → Backlink (One-to-Many)**
- A goal can have multiple backlinks
- Cascade delete: Deleting a goal deletes all its backlinks
- Used for link building and backlink tracking

**SEOGoal → Content (One-to-Many)**
- A goal can have multiple content pieces
- Cascade delete: Deleting a goal deletes all its content
- Used for content management and performance tracking

**SEOGoal → Competitor (One-to-Many)**
- A goal can have multiple competitors
- Cascade delete: Deleting a goal deletes all its competitors
- Used for competitor analysis and intelligence

**SEOGoal → AnalyticsMetric (One-to-Many)**
- A goal can have multiple analytics metrics
- Cascade delete: Deleting a goal deletes all its metrics
- Used for time-series metric tracking

**SEOGoal → ExecutionLog (One-to-Many)**
- A goal can have multiple execution logs
- Cascade delete: Deleting a goal deletes all its logs
- Used for tracking agent execution history

### AIAgent Relationships

**AIAgent → ExecutionLog (One-to-Many)**
- An agent can have multiple execution logs
- Cascade delete: Deleting an agent deletes all its logs
- Used for tracking agent task execution

### ExecutionLog Relationships

**ExecutionLog → AIAgent (Many-to-One)**
- Each execution log references one agent
- Foreign key constraint enforced

**ExecutionLog → SEOGoal (Many-to-One)**
- Each execution log references one goal
- Foreign key constraint enforced

### Cascade Delete Behavior

The database implements cascade delete for data integrity:

1. **Delete User** → Deletes:
   - All SEOGoals
   - All BrandMentions
   - All related RankingRecords, Backlinks, Content, Competitors, AnalyticsMetrics, ExecutionLogs

2. **Delete SEOGoal** → Deletes:
   - All RankingRecords
   - All Backlinks
   - All Content
   - All Competitors
   - All AnalyticsMetrics
   - All ExecutionLogs

3. **Delete AIAgent** → Deletes:
   - All ExecutionLogs

This ensures referential integrity and prevents orphaned records.

## Seeding Data

To populate the database with sample data for testing:

```bash
python scripts/seed_data.py
```

This will create:
- 2 sample users
- 10 AI agents (one for each optimization dimension)
- 2 SEO goals
- 2 execution logs
- 2 ranking records
- 2 backlinks
- 2 content pieces
- 2 competitors
- 2 brand mentions
- 3 analytics metrics

### Seed Data Features

The seed script creates realistic test data including:
- User accounts with different roles and subscription tiers
- All 10 AI agent types (GSO, ASO, NLP, LLM, AEO, GEO, SXO, LEO, AIO, Quantum)
- SEO goals with multiple keywords and locations
- Execution logs with various task types and statuses
- Ranking records with realistic metrics
- Backlinks with domain and page authority scores
- Published and draft content with variations
- Competitor analysis data
- Brand mentions with sentiment analysis
- Analytics metrics for tracking performance

### Running Seed Script

```bash
# From backend directory
python scripts/seed_data.py

# Output:
# ✓ Database tables created successfully
# ✓ Created 2 sample users
# ✓ Created 10 AI agents
# ✓ Created 2 sample SEO goals
# ✓ Created 2 sample execution logs
# ✓ Created 2 sample ranking records
# ✓ Created 2 sample backlinks
# ✓ Created 2 sample content pieces
# ✓ Created 2 sample competitors
# ✓ Created 2 sample brand mentions
# ✓ Created 3 sample analytics metrics
# ✓ All seed data committed successfully!
```

## Testing

### Model Tests

Basic model tests are in `tests/test_models_basic.py`:
- Model attribute validation
- Default value verification
- Table name verification
- All 10 agent types creation

### Migration Tests

Comprehensive migration tests are in `tests/test_migrations.py`:

**Test Coverage:**
- Table structure validation
- Column presence and types
- Index creation
- Foreign key constraints
- Cascade delete behavior
- Default values
- Data integrity
- Constraint enforcement

**Running Migration Tests:**
```bash
# Run all migration tests
pytest tests/test_migrations.py -v

# Run specific test class
pytest tests/test_migrations.py::TestMigrationStructure -v

# Run specific test
pytest tests/test_migrations.py::TestMigrationStructure::test_all_tables_exist -v
```

### Relationship Tests

Relationship tests are in `tests/test_relationships.py`:

**Test Coverage:**
- One-to-Many relationships
- Foreign key references
- Cascade delete behavior
- Relationship loading
- Data integrity across relationships

**Running Relationship Tests:**
```bash
# Run all relationship tests
pytest tests/test_relationships.py -v

# Run specific relationship test
pytest tests/test_relationships.py::TestUserRelationships -v
```

### Running All Tests

```bash
# Run all database tests
pytest tests/test_models_basic.py tests/test_migrations.py tests/test_relationships.py -v

# Run with coverage
pytest tests/test_models_basic.py tests/test_migrations.py tests/test_relationships.py --cov=app.models --cov-report=html
```

## Performance Considerations
