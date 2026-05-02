# Neon DB Setup Guide
## AI SEO Agent SaaS Platform

---

## Step 1: Create Neon Account

1. Go to https://console.neon.tech
2. Sign up with email or GitHub
3. Verify your email
4. Create your first project

---

## Step 2: Create Project in Neon

1. Click "Create a project"
2. Choose project name: `ai-seo-agent-saas`
3. Select region closest to you
4. Click "Create project"

---

## Step 3: Get Connection String

After project creation, you'll see:

```
Connection string:
postgresql://user:password@ep-xxx.neon.tech/dbname?sslmode=require
```

**Copy this connection string** - you'll need it for environment variables.

---

## Step 4: Install Neon CLI

```bash
# Install globally
npm install -g neonctl

# Or use npx (no installation needed)
npx neonctl@latest --version
```

---

## Step 5: Authenticate with Neon CLI

### Option A: Interactive Authentication

```bash
npx neonctl@latest auth
```

This will:
1. Open browser to Neon auth page
2. Ask you to authorize the CLI
3. Save your API key locally

### Option B: API Key Authentication

```bash
# Get API key from https://console.neon.tech/app/settings/api-keys
# Create new API key

# Set environment variable
export NEON_API_KEY="your-api-key-here"

# Verify authentication
npx neonctl@latest projects list
```

---

## Step 6: Create Database Schema

### Option A: Using Neon CLI

```bash
# List projects
npx neonctl@latest projects list

# Get project ID from output
# Example: proj_abc123def456

# Create branch (optional - for development)
npx neonctl@latest branches create --project-id proj_abc123def456 --branch-name dev

# Get connection string for branch
npx neonctl@latest connection-string --project-id proj_abc123def456 --branch-name dev
```

### Option B: Using SQL Client

```bash
# Install psql (PostgreSQL client)
# macOS: brew install postgresql
# Ubuntu: sudo apt-get install postgresql-client
# Windows: Download from https://www.postgresql.org/download/windows/

# Connect to Neon database
psql "postgresql://user:password@ep-xxx.neon.tech/dbname?sslmode=require"

# Create tables (see schema below)
```

---

## Step 7: Create Database Schema

### SQL Schema for Your Platform

```sql
-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    company_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'analyst',
    subscription_tier VARCHAR(50) DEFAULT 'starter',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    preferences JSONB DEFAULT '{}'
);

-- SEO Goals table
CREATE TABLE seo_goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    target_keywords TEXT[] NOT NULL,
    target_locations TEXT[] NOT NULL,
    desired_ranking_positions INTEGER[] NOT NULL,
    optimization_dimensions TEXT[] NOT NULL,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    target_website_url VARCHAR(255),
    baseline_metrics JSONB DEFAULT '{}',
    current_metrics JSONB DEFAULT '{}',
    assigned_agents UUID[] DEFAULT '{}'
);

-- AI Agents table
CREATE TABLE ai_agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'idle',
    assigned_goals UUID[] DEFAULT '{}',
    current_task JSONB,
    performance_metrics JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    configuration JSONB DEFAULT '{}'
);

-- Execution Logs table
CREATE TABLE execution_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id UUID NOT NULL REFERENCES ai_agents(id) ON DELETE CASCADE,
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    task_type VARCHAR(100),
    status VARCHAR(50) DEFAULT 'pending',
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    actions_taken TEXT[] DEFAULT '{}',
    results JSONB DEFAULT '{}',
    errors TEXT[] DEFAULT '{}',
    metrics_impact JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Rankings table
CREATE TABLE rankings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    keyword VARCHAR(255) NOT NULL,
    location VARCHAR(100),
    search_engine VARCHAR(50) DEFAULT 'google',
    ranking_position INTEGER,
    search_volume INTEGER,
    keyword_difficulty FLOAT,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    url_ranking VARCHAR(255),
    traffic_estimate INTEGER
);

-- Backlinks table
CREATE TABLE backlinks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    source_url VARCHAR(255) NOT NULL,
    target_url VARCHAR(255) NOT NULL,
    anchor_text VARCHAR(255),
    domain_authority FLOAT,
    page_authority FLOAT,
    link_type VARCHAR(50) DEFAULT 'dofollow',
    status VARCHAR(50) DEFAULT 'active',
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    lost_at TIMESTAMP,
    quality_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Content table
CREATE TABLE content (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    content_type VARCHAR(50),
    target_keywords TEXT[] DEFAULT '{}',
    status VARCHAR(50) DEFAULT 'draft',
    seo_score FLOAT,
    performance_metrics JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    published_at TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    variations JSONB DEFAULT '[]'
);

-- Competitors table
CREATE TABLE competitors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    domain VARCHAR(255) NOT NULL,
    keywords_ranking JSONB DEFAULT '{}',
    backlink_count INTEGER,
    estimated_traffic INTEGER,
    content_strategy JSONB DEFAULT '{}',
    last_analyzed_at TIMESTAMP,
    analysis_frequency VARCHAR(50) DEFAULT 'weekly',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Brand Mentions table
CREATE TABLE brand_mentions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    mention_text TEXT NOT NULL,
    source_url VARCHAR(255),
    source_type VARCHAR(50),
    sentiment VARCHAR(50),
    has_link BOOLEAN DEFAULT false,
    discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'new',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics Metrics table
CREATE TABLE analytics_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id UUID NOT NULL REFERENCES seo_goals(id) ON DELETE CASCADE,
    metric_type VARCHAR(100) NOT NULL,
    metric_value FLOAT NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    dimension VARCHAR(255),
    comparison_value FLOAT
);

-- Create indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_seo_goals_user_id ON seo_goals(user_id);
CREATE INDEX idx_seo_goals_status ON seo_goals(status);
CREATE INDEX idx_execution_logs_agent_id ON execution_logs(agent_id);
CREATE INDEX idx_execution_logs_goal_id ON execution_logs(goal_id);
CREATE INDEX idx_rankings_goal_id ON rankings(goal_id);
CREATE INDEX idx_rankings_keyword ON rankings(keyword);
CREATE INDEX idx_backlinks_goal_id ON backlinks(goal_id);
CREATE INDEX idx_content_goal_id ON content(goal_id);
CREATE INDEX idx_competitors_goal_id ON competitors(goal_id);
CREATE INDEX idx_brand_mentions_user_id ON brand_mentions(user_id);
CREATE INDEX idx_analytics_metrics_goal_id ON analytics_metrics(goal_id);

-- Create timestamp update trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_seo_goals_updated_at BEFORE UPDATE ON seo_goals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_ai_agents_updated_at BEFORE UPDATE ON ai_agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

---

## Step 8: Set Environment Variables

### Create `.env` file

```bash
# Database
DATABASE_URL="postgresql://user:password@ep-xxx.neon.tech/dbname?sslmode=require"

# Neon CLI
NEON_API_KEY="your-api-key-here"

# External APIs
OPENAI_API_KEY="sk-..."
GOOGLE_SERVICE_ACCOUNT='{"type":"service_account",...}'
GOOGLE_PROJECT_ID="your-project-id"
AHREFS_API_KEY="your-ahrefs-key"
SEMRUSH_API_KEY="your-semrush-key"
MOZ_API_KEY="your-moz-key"

# Cloudflare R2
R2_ACCOUNT_ID="your-account-id"
R2_ACCESS_KEY="your-access-key"
R2_SECRET_KEY="your-secret-key"
R2_BUCKET="ai-seo-platform-prod"

# Email
SENDGRID_API_KEY="SG...."

# Stripe
STRIPE_API_KEY="sk_live_..."
STRIPE_WEBHOOK_SECRET="whsec_..."
```

### Create `.env.example` (for version control)

```bash
# Copy .env to .env.example and remove sensitive values
cp .env .env.example

# Edit .env.example to remove actual keys
# Replace with placeholders like:
# DATABASE_URL="postgresql://user:password@ep-xxx.neon.tech/dbname?sslmode=require"
# OPENAI_API_KEY="sk-..."
```

---

## Step 9: Connect from Your Application

### Python (FastAPI)

```python
# main.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Node.js (Express/NestJS)

```typescript
// database.ts
import { Pool } from 'pg';

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: {
    rejectUnauthorized: false,
  },
});

export default pool;
```

---

## Step 10: Run Migrations

### Using Alembic (Python)

```bash
# Install Alembic
pip install alembic

# Initialize Alembic
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial schema"

# Run migration
alembic upgrade head
```

### Using TypeORM (Node.js)

```bash
# Install TypeORM
npm install typeorm

# Run migrations
npx typeorm migration:run
```

---

## Step 11: Test Connection

### Python

```python
# test_connection.py
import os
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        print("✓ Database connection successful!")
        print(result.fetchone())
except Exception as e:
    print(f"✗ Connection failed: {e}")
```

### Node.js

```typescript
// test-connection.ts
import pool from './database';

async function testConnection() {
  try {
    const result = await pool.query('SELECT version()');
    console.log('✓ Database connection successful!');
    console.log(result.rows[0]);
  } catch (error) {
    console.error('✗ Connection failed:', error);
  }
}

testConnection();
```

### Command Line

```bash
# Using psql
psql "postgresql://user:password@ep-xxx.neon.tech/dbname?sslmode=require" -c "SELECT version();"
```

---

## Step 12: Useful Neon CLI Commands

```bash
# List all projects
npx neonctl@latest projects list

# List all branches
npx neonctl@latest branches list --project-id proj_abc123

# Create a new branch
npx neonctl@latest branches create --project-id proj_abc123 --branch-name staging

# Get connection string
npx neonctl@latest connection-string --project-id proj_abc123

# Delete a branch
npx neonctl@latest branches delete --project-id proj_abc123 --branch-name dev

# View database size
npx neonctl@latest databases list --project-id proj_abc123

# View compute usage
npx neonctl@latest projects list --project-id proj_abc123
```

---

## Step 13: Backup Strategy

### Automatic Backups (Neon)

Neon automatically backs up your database:
- Daily backups
- 7-day retention
- Point-in-time recovery available

### Manual Backups to R2

```bash
# Export database to SQL file
pg_dump "postgresql://user:password@ep-xxx.neon.tech/dbname?sslmode=require" > backup_$(date +%Y%m%d).sql

# Compress
gzip backup_$(date +%Y%m%d).sql

# Upload to R2
aws s3 cp backup_$(date +%Y%m%d).sql.gz s3://ai-seo-platform-prod/backups/ \
  --endpoint-url https://$R2_ACCOUNT_ID.r2.cloudflarestorage.com
```

---

## Step 14: Monitoring

### Neon Console

1. Go to https://console.neon.tech
2. Select your project
3. View:
   - Query performance
   - Connection pool status
   - Storage usage
   - Compute hours used

### Application Monitoring

```python
# Add to your FastAPI app
from prometheus_client import Counter, Histogram
import time

db_queries = Counter('db_queries_total', 'Total database queries')
db_query_duration = Histogram('db_query_duration_seconds', 'Database query duration')

@app.middleware("http")
async def track_db_queries(request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    
    db_queries.inc()
    db_query_duration.observe(duration)
    
    return response
```

---

## Troubleshooting

### Connection Timeout

```
Error: connect ECONNREFUSED
```

**Solution**:
1. Check DATABASE_URL is correct
2. Verify IP is whitelisted (Neon allows all IPs by default)
3. Check SSL mode: `?sslmode=require`

### Authentication Failed

```
Error: password authentication failed
```

**Solution**:
1. Verify username and password in connection string
2. Reset password in Neon console
3. Copy new connection string

### Connection Pool Exhausted

```
Error: sorry, too many clients already
```

**Solution**:
1. Increase pool size in connection string
2. Use connection pooling (PgBouncer - built into Neon)
3. Close unused connections

### Slow Queries

**Solution**:
1. Check query performance in Neon console
2. Add indexes to frequently queried columns
3. Use EXPLAIN ANALYZE to optimize queries

---

## Next Steps

1. ✓ Create Neon account
2. ✓ Create project
3. ✓ Get connection string
4. ✓ Install Neon CLI
5. ✓ Authenticate CLI
6. ✓ Create database schema
7. ✓ Set environment variables
8. ✓ Connect from application
9. ✓ Run migrations
10. ✓ Test connection
11. ✓ Set up monitoring
12. ✓ Configure backups

Your Neon DB is ready for development!
