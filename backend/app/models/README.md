# Database Models

This directory contains all SQLAlchemy ORM models for the AI SEO Agent SaaS Platform.

## Overview

The models are organized into 10 core entities that support the complete SEO optimization workflow:

1. **User** - User accounts and authentication
2. **SEOGoal** - SEO optimization goals
3. **AIAgent** - AI agent definitions
4. **ExecutionLog** - Agent execution logs
5. **RankingRecord** - Keyword rankings
6. **Backlink** - Backlink tracking
7. **Content** - Generated content
8. **Competitor** - Competitor analysis
9. **BrandMention** - Brand mention tracking
10. **AnalyticsMetric** - SEO metrics

## File Structure

```
models/
├── __init__.py           # Model exports
├── base.py              # Base model class
├── user.py              # User model
├── seo_goal.py          # SEOGoal model
├── ai_agent.py          # AIAgent model
├── execution_log.py     # ExecutionLog model
├── ranking_record.py    # RankingRecord model
├── backlink.py          # Backlink model
├── content.py           # Content model
├── competitor.py        # Competitor model
├── brand_mention.py     # BrandMention model
├── analytics_metric.py  # AnalyticsMetric model
└── README.md            # This file
```

## Base Model

All models inherit from `BaseModel` which provides:

- **id** (UUID) - Unique identifier
- **created_at** (DateTime) - Creation timestamp
- **updated_at** (DateTime) - Last update timestamp

```python
from app.models import User

user = User(
    email="user@example.com",
    password_hash="hashed_password"
)
# user.id is auto-generated UUID
# user.created_at and user.updated_at are auto-set
```

## Model Relationships

### User Model

```python
from app.models import User, SEOGoal, BrandMention

user = User(email="user@example.com", password_hash="hash")
db.add(user)
db.flush()

# One-to-Many: User → SEOGoal
goal = SEOGoal(user_id=user.id, name="Goal 1")
db.add(goal)

# One-to-Many: User → BrandMention
mention = BrandMention(user_id=user.id, mention_text="Mention")
db.add(mention)

db.commit()

# Access relationships
print(user.seo_goals)        # List of goals
print(user.brand_mentions)   # List of mentions
```

### SEOGoal Model

```python
from app.models import SEOGoal, RankingRecord, Backlink, Content

goal = SEOGoal(
    user_id=user_id,
    name="Rank for Python",
    target_keywords=["python tutorial", "learn python"],
    target_locations=["US", "UK"],
    optimization_dimensions=["GSO", "NLP"]
)
db.add(goal)
db.flush()

# One-to-Many relationships
ranking = RankingRecord(goal_id=goal.id, keyword="python tutorial", location="US")
backlink = Backlink(goal_id=goal.id, source_url="https://source.com", target_url="https://target.com")
content = Content(goal_id=goal.id, title="Python Tutorial", content="...")

db.add_all([ranking, backlink, content])
db.commit()

# Access relationships
print(goal.ranking_records)   # List of rankings
print(goal.backlinks)         # List of backlinks
print(goal.content)           # List of content
print(goal.competitors)       # List of competitors
print(goal.analytics_metrics) # List of metrics
print(goal.execution_logs)    # List of execution logs
```

### AIAgent Model

```python
from app.models import AIAgent, ExecutionLog

agent = AIAgent(
    agent_type="GSO",  # Google Search Optimization
    status="idle"
)
db.add(agent)
db.flush()

# One-to-Many: AIAgent → ExecutionLog
log = ExecutionLog(
    agent_id=agent.id,
    goal_id=goal_id,
    task_type="keyword_research",
    status="completed"
)
db.add(log)
db.commit()

# Access relationships
print(agent.execution_logs)  # List of execution logs
```

## Cascade Delete

The models implement cascade delete for data integrity:

```python
from app.models import User

# Deleting a user cascades to:
# - All their SEOGoals
# - All their BrandMentions
# - All related RankingRecords, Backlinks, Content, etc.
db.delete(user)
db.commit()

# Deleting a goal cascades to:
# - All RankingRecords
# - All Backlinks
# - All Content
# - All Competitors
# - All AnalyticsMetrics
# - All ExecutionLogs
db.delete(goal)
db.commit()
```

## Indexes

All models have optimized indexes for common query patterns:

### User Indexes
- `idx_user_email_active` - (email, is_active)
- `idx_user_subscription_tier` - (subscription_tier)
- `idx_user_role` - (role)

### SEOGoal Indexes
- `idx_seo_goal_user_id_status` - (user_id, status)
- `idx_seo_goal_status` - (status)
- `idx_seo_goal_user_id` - (user_id)

### RankingRecord Indexes
- `idx_ranking_record_goal_id_keyword_location` - (goal_id, keyword, location)
- `idx_ranking_record_goal_id_recorded_at` - (goal_id, recorded_at)
- `idx_ranking_record_keyword_location` - (keyword, location)
- `idx_ranking_record_recorded_at` - (recorded_at)

### ExecutionLog Indexes
- `idx_execution_log_agent_id_status` - (agent_id, status)
- `idx_execution_log_goal_id_status` - (goal_id, status)
- `idx_execution_log_status` - (status)
- `idx_execution_log_task_type` - (task_type)
- `idx_execution_log_created_at` - (created_at)

## Default Values

Models have sensible defaults set at the database level:

```python
# User defaults
user = User(email="user@example.com", password_hash="hash")
# role defaults to "analyst"
# subscription_tier defaults to "starter"
# is_active defaults to True

# SEOGoal defaults
goal = SEOGoal(user_id=user_id, name="Goal")
# status defaults to "active"

# RankingRecord defaults
ranking = RankingRecord(goal_id=goal_id, keyword="test", location="US")
# search_engine defaults to "google"

# Backlink defaults
backlink = Backlink(goal_id=goal_id, source_url="...", target_url="...")
# link_type defaults to "dofollow"
# status defaults to "active"

# Content defaults
content = Content(goal_id=goal_id, title="...", content="...")
# content_type defaults to "blog_post"
# status defaults to "draft"
```

## Usage Examples

### Creating a Complete Goal with Data

```python
from app.models import (
    User, SEOGoal, RankingRecord, Backlink, Content,
    Competitor, AnalyticsMetric, AIAgent, ExecutionLog
)
from datetime import datetime

# Create user
user = User(
    email="seo@example.com",
    password_hash="hashed_password",
    first_name="John",
    company_name="SEO Corp"
)
db.add(user)
db.flush()

# Create goal
goal = SEOGoal(
    user_id=user.id,
    name="Rank for Python Keywords",
    target_keywords=["python tutorial", "learn python", "python for beginners"],
    target_locations=["United States", "United Kingdom"],
    desired_ranking_positions=["1", "2", "3"],
    optimization_dimensions=["GSO", "NLP", "LLM"],
    target_website_url="https://example.com"
)
db.add(goal)
db.flush()

# Create ranking records
rankings = [
    RankingRecord(
        goal_id=goal.id,
        keyword="python tutorial",
        location="United States",
        ranking_position=5,
        search_volume=12000,
        keyword_difficulty=45.5
    ),
    RankingRecord(
        goal_id=goal.id,
        keyword="learn python",
        location="United Kingdom",
        ranking_position=8,
        search_volume=8500,
        keyword_difficulty=42.0
    )
]
db.add_all(rankings)

# Create backlinks
backlinks = [
    Backlink(
        goal_id=goal.id,
        source_url="https://techblog.com/resources",
        target_url="https://example.com",
        anchor_text="Python Tutorial",
        domain_authority=65.0,
        page_authority=58.0
    )
]
db.add_all(backlinks)

# Create content
content = Content(
    goal_id=goal.id,
    title="Complete Python Tutorial",
    content="<h1>Python Tutorial</h1>...",
    content_type="blog_post",
    target_keywords=["python tutorial", "learn python"],
    status="published",
    seo_score=88.5
)
db.add(content)

# Create analytics metrics
metrics = [
    AnalyticsMetric(
        goal_id=goal.id,
        metric_type="organic_traffic",
        metric_value=1200.0,
        dimension="all"
    ),
    AnalyticsMetric(
        goal_id=goal.id,
        metric_type="avg_ranking_position",
        metric_value=6.5,
        dimension="all"
    )
]
db.add_all(metrics)

db.commit()

# Query the data
user_goals = db.query(SEOGoal).filter_by(user_id=user.id).all()
for goal in user_goals:
    print(f"Goal: {goal.name}")
    print(f"  Rankings: {len(goal.ranking_records)}")
    print(f"  Backlinks: {len(goal.backlinks)}")
    print(f"  Content: {len(goal.content)}")
    print(f"  Metrics: {len(goal.analytics_metrics)}")
```

### Querying Models

```python
from app.models import User, SEOGoal, RankingRecord

# Get user by email
user = db.query(User).filter_by(email="user@example.com").first()

# Get active goals for user
active_goals = db.query(SEOGoal).filter_by(
    user_id=user.id,
    status="active"
).all()

# Get rankings for a goal
rankings = db.query(RankingRecord).filter_by(
    goal_id=goal_id
).order_by(RankingRecord.ranking_position).all()

# Get recent rankings
from datetime import datetime, timedelta
recent_rankings = db.query(RankingRecord).filter(
    RankingRecord.goal_id == goal_id,
    RankingRecord.recorded_at >= datetime.utcnow() - timedelta(days=7)
).all()
```

## Testing

Models are tested in:
- `tests/test_models_basic.py` - Model structure and attributes
- `tests/test_migrations.py` - Migration and schema validation
- `tests/test_relationships.py` - Relationship loading and cascading

Run tests:
```bash
pytest tests/test_models_basic.py -v
pytest tests/test_migrations.py -v
pytest tests/test_relationships.py -v
```

## Documentation

- [Database Schema Documentation](../DATABASE_SCHEMA.md)
- [Migration Guide](../MIGRATION_GUIDE.md)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
