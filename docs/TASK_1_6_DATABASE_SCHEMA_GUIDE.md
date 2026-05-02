# Task 1.6: Implement Database Schema and Migrations - Complete Guide

## Overview

This guide provides step-by-step instructions for implementing the database schema and migrations for the AI SEO Agent SaaS Platform using SQLAlchemy ORM and Alembic migration framework.

## Prerequisites

- FastAPI project structure created (Task 1.5)
- PostgreSQL database configured (Task 1.1)
- SQLAlchemy and Alembic installed
- Neon DB connection string available

## Step 1: Set Up Alembic Migration Framework

### 1.1 Initialize Alembic

```bash
# Navigate to project root
cd ai-seo-agent-backend

# Initialize Alembic
alembic init migrations
```

### 1.2 Configure Alembic

Edit `migrations/alembic.ini`:

```ini
# Database connection string
sqlalchemy.url = driver://user:password@localhost/dbname

# Logging configuration
[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
```

### 1.3 Configure Alembic Environment

Edit `migrations/env.py`:

```python
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
from app.core.config import settings
from app.models import Base

# this is the Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set sqlalchemy.url from environment
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Model's MetaData object for 'autogenerate' support
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

## Step 2: Create Base Model Class

### 2.1 Create Base Model

Create `app/models/base.py`:

```python
from sqlalchemy import Column, DateTime, func
from sqlalchemy.orm import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class BaseModel(Base):
    """Base model with common fields."""
    
    __abstract__ = True
    
    id = Column(
        "id",
        type_=uuid.UUID,
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    
    created_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )
    
    updated_at = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    
    def __repr__(self):
        return f"<{self.__class__.__name__}(id={self.id})>"
```

## Step 3: Create SQLAlchemy Models

### 3.1 User Model

Create `app/models/user.py`:

```python
from sqlalchemy import Column, String, Boolean, Enum, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    ANALYST = "analyst"
    VIEWER = "viewer"

class SubscriptionTier(str, enum.Enum):
    STARTER = "starter"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"

class User(BaseModel):
    """User model."""
    
    __tablename__ = "users"
    
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    company_name = Column(String(255), nullable=True)
    role = Column(Enum(UserRole), default=UserRole.ANALYST, nullable=False)
    subscription_tier = Column(Enum(SubscriptionTier), default=SubscriptionTier.STARTER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    preferences = Column(JSON, default={}, nullable=False)
    
    # Relationships
    goals = relationship("Goal", back_populates="user", cascade="all, delete-orphan")
    brand_mentions = relationship("BrandMention", back_populates="user", cascade="all, delete-orphan")
```

### 3.2 Goal Model

Create `app/models/goal.py`:

```python
from sqlalchemy import Column, String, Text, JSON, Enum, ForeignKey, ARRAY
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class GoalStatus(str, enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"

class Goal(BaseModel):
    """SEO Goal model."""
    
    __tablename__ = "goals"
    
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    target_keywords = Column(ARRAY(String), nullable=False)
    target_locations = Column(ARRAY(String), nullable=False)
    desired_ranking_positions = Column(ARRAY(Integer), nullable=False)
    optimization_dimensions = Column(ARRAY(String), nullable=False)
    status = Column(Enum(GoalStatus), default=GoalStatus.ACTIVE, nullable=False, index=True)
    target_website_url = Column(String(500), nullable=False)
    baseline_metrics = Column(JSON, default={}, nullable=False)
    current_metrics = Column(JSON, default={}, nullable=False)
    assigned_agents = Column(ARRAY(String), default=[], nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="goals")
    rankings = relationship("Ranking", back_populates="goal", cascade="all, delete-orphan")
    backlinks = relationship("Backlink", back_populates="goal", cascade="all, delete-orphan")
    content = relationship("Content", back_populates="goal", cascade="all, delete-orphan")
    competitors = relationship("Competitor", back_populates="goal", cascade="all, delete-orphan")
    analytics_metrics = relationship("AnalyticsMetric", back_populates="goal", cascade="all, delete-orphan")
    execution_logs = relationship("ExecutionLog", back_populates="goal", cascade="all, delete-orphan")
```

### 3.3 Agent Model

Create `app/models/agent.py`:

```python
from sqlalchemy import Column, String, Enum, JSON, ARRAY
from app.models.base import BaseModel
import enum

class AgentType(str, enum.Enum):
    GSO = "GSO"
    ASO = "ASO"
    NLP = "NLP"
    LLM = "LLM"
    AEO = "AEO"
    GEO = "GEO"
    SXO = "SXO"
    LEO = "LEO"
    AIO = "AIO"
    QUANTUM = "QUANTUM"

class AgentStatus(str, enum.Enum):
    IDLE = "idle"
    EXECUTING = "executing"
    PAUSED = "paused"
    ERROR = "error"

class Agent(BaseModel):
    """AI Agent model."""
    
    __tablename__ = "agents"
    
    agent_type = Column(Enum(AgentType), nullable=False, index=True)
    status = Column(Enum(AgentStatus), default=AgentStatus.IDLE, nullable=False, index=True)
    assigned_goals = Column(ARRAY(String), default=[], nullable=False)
    current_task = Column(JSON, default={}, nullable=False)
    performance_metrics = Column(JSON, default={}, nullable=False)
    configuration = Column(JSON, default={}, nullable=False)
```

### 3.4 Ranking Model

Create `app/models/ranking.py`:

```python
from sqlalchemy import Column, String, Integer, Float, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class SearchEngine(str, enum.Enum):
    GOOGLE = "google"
    BING = "bing"
    BAIDU = "baidu"
    YANDEX = "yandex"

class Ranking(BaseModel):
    """Ranking record model."""
    
    __tablename__ = "rankings"
    
    goal_id = Column(String(36), ForeignKey("goals.id"), nullable=False, index=True)
    keyword = Column(String(500), nullable=False, index=True)
    location = Column(String(255), nullable=False, index=True)
    search_engine = Column(Enum(SearchEngine), default=SearchEngine.GOOGLE, nullable=False)
    ranking_position = Column(Integer, nullable=False)
    search_volume = Column(Integer, nullable=True)
    keyword_difficulty = Column(Float, nullable=True)
    url_ranking = Column(String(500), nullable=True)
    traffic_estimate = Column(Integer, nullable=True)
    recorded_at = Column(DateTime, nullable=False, index=True)
    
    # Relationships
    goal = relationship("Goal", back_populates="rankings")
```

### 3.5 Backlink Model

Create `app/models/backlink.py`:

```python
from sqlalchemy import Column, String, Float, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class LinkType(str, enum.Enum):
    DOFOLLOW = "dofollow"
    NOFOLLOW = "nofollow"

class BacklinkStatus(str, enum.Enum):
    ACTIVE = "active"
    LOST = "lost"
    PENDING = "pending"

class Backlink(BaseModel):
    """Backlink model."""
    
    __tablename__ = "backlinks"
    
    goal_id = Column(String(36), ForeignKey("goals.id"), nullable=False, index=True)
    source_url = Column(String(500), nullable=False, index=True)
    target_url = Column(String(500), nullable=False)
    anchor_text = Column(String(500), nullable=True)
    domain_authority = Column(Float, nullable=True)
    page_authority = Column(Float, nullable=True)
    link_type = Column(Enum(LinkType), default=LinkType.DOFOLLOW, nullable=False)
    status = Column(Enum(BacklinkStatus), default=BacklinkStatus.ACTIVE, nullable=False, index=True)
    quality_score = Column(Float, nullable=True)
    discovered_at = Column(DateTime, nullable=False)
    lost_at = Column(DateTime, nullable=True)
    
    # Relationships
    goal = relationship("Goal", back_populates="backlinks")
```

### 3.6 Content Model

Create `app/models/content.py`:

```python
from sqlalchemy import Column, String, Text, Float, ForeignKey, Enum, JSON, ARRAY
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class ContentType(str, enum.Enum):
    BLOG_POST = "blog_post"
    LANDING_PAGE = "landing_page"
    GUIDE = "guide"
    ARTICLE = "article"
    RESOURCE = "resource"

class ContentStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

class Content(BaseModel):
    """Content model."""
    
    __tablename__ = "content"
    
    goal_id = Column(String(36), ForeignKey("goals.id"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    content_type = Column(Enum(ContentType), nullable=False)
    target_keywords = Column(ARRAY(String), default=[], nullable=False)
    status = Column(Enum(ContentStatus), default=ContentStatus.DRAFT, nullable=False, index=True)
    seo_score = Column(Float, nullable=True)
    performance_metrics = Column(JSON, default={}, nullable=False)
    variations = Column(JSON, default=[], nullable=False)
    published_at = Column(DateTime, nullable=True)
    
    # Relationships
    goal = relationship("Goal", back_populates="content")
```

### 3.7 Competitor Model

Create `app/models/competitor.py`:

```python
from sqlalchemy import Column, String, Integer, JSON, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class AnalysisFrequency(str, enum.Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

class Competitor(BaseModel):
    """Competitor model."""
    
    __tablename__ = "competitors"
    
    goal_id = Column(String(36), ForeignKey("goals.id"), nullable=False, index=True)
    domain = Column(String(255), nullable=False, index=True)
    keywords_ranking = Column(JSON, default={}, nullable=False)
    backlink_count = Column(Integer, nullable=True)
    estimated_traffic = Column(Integer, nullable=True)
    content_strategy = Column(JSON, default={}, nullable=False)
    analysis_frequency = Column(Enum(AnalysisFrequency), default=AnalysisFrequency.WEEKLY, nullable=False)
    last_analyzed_at = Column(DateTime, nullable=True)
    
    # Relationships
    goal = relationship("Goal", back_populates="competitors")
```

### 3.8 Brand Mention Model

Create `app/models/brand_mention.py`:

```python
from sqlalchemy import Column, String, Text, ForeignKey, Enum, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class MentionSource(str, enum.Enum):
    WEBSITE = "website"
    BLOG = "blog"
    NEWS = "news"
    SOCIAL_MEDIA = "social_media"

class Sentiment(str, enum.Enum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"

class MentionStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    CONVERTED = "converted"
    IGNORED = "ignored"

class BrandMention(BaseModel):
    """Brand mention model."""
    
    __tablename__ = "brand_mentions"
    
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    mention_text = Column(Text, nullable=False)
    source_url = Column(String(500), nullable=False, index=True)
    source_type = Column(Enum(MentionSource), nullable=False)
    sentiment = Column(Enum(Sentiment), default=Sentiment.NEUTRAL, nullable=False)
    has_link = Column(Boolean, default=False, nullable=False)
    status = Column(Enum(MentionStatus), default=MentionStatus.NEW, nullable=False, index=True)
    discovered_at = Column(DateTime, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="brand_mentions")
```

### 3.9 Analytics Metric Model

Create `app/models/analytics_metric.py`:

```python
from sqlalchemy import Column, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class AnalyticsMetric(BaseModel):
    """Analytics metric model."""
    
    __tablename__ = "analytics_metrics"
    
    goal_id = Column(String(36), ForeignKey("goals.id"), nullable=False, index=True)
    metric_type = Column(String(100), nullable=False, index=True)
    metric_value = Column(Float, nullable=False)
    dimension = Column(String(255), nullable=True)
    comparison_value = Column(Float, nullable=True)
    recorded_at = Column(DateTime, nullable=False, index=True)
    
    # Relationships
    goal = relationship("Goal", back_populates="analytics_metrics")
```

### 3.10 Execution Log Model

Create `app/models/execution_log.py`:

```python
from sqlalchemy import Column, String, JSON, ForeignKey, Enum, DateTime, Text
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class ExecutionStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class ExecutionLog(BaseModel):
    """Execution log model."""
    
    __tablename__ = "execution_logs"
    
    agent_id = Column(String(36), ForeignKey("agents.id"), nullable=False, index=True)
    goal_id = Column(String(36), ForeignKey("goals.id"), nullable=False, index=True)
    task_type = Column(String(100), nullable=False)
    status = Column(Enum(ExecutionStatus), default=ExecutionStatus.PENDING, nullable=False, index=True)
    actions_taken = Column(JSON, default=[], nullable=False)
    results = Column(JSON, default={}, nullable=False)
    errors = Column(JSON, default=[], nullable=False)
    metrics_impact = Column(JSON, default={}, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True)
    
    # Relationships
    goal = relationship("Goal", back_populates="execution_logs")
```

## Step 4: Create Database Indexes

### 4.1 Create Initial Migration

```bash
# Generate initial migration
alembic revision --autogenerate -m "Initial schema"
```

### 4.2 Add Custom Indexes

Edit the generated migration file to add indexes:

```python
def upgrade():
    # Create indexes for frequently queried columns
    op.create_index('idx_users_email', 'users', ['email'])
    op.create_index('idx_goals_user_id', 'goals', ['user_id'])
    op.create_index('idx_goals_status', 'goals', ['status'])
    op.create_index('idx_rankings_goal_id', 'rankings', ['goal_id'])
    op.create_index('idx_rankings_keyword', 'rankings', ['keyword'])
    op.create_index('idx_rankings_location', 'rankings', ['location'])
    op.create_index('idx_backlinks_goal_id', 'backlinks', ['goal_id'])
    op.create_index('idx_backlinks_source_url', 'backlinks', ['source_url'])
    op.create_index('idx_content_goal_id', 'content', ['goal_id'])
    op.create_index('idx_content_status', 'content', ['status'])
    op.create_index('idx_competitors_goal_id', 'competitors', ['goal_id'])
    op.create_index('idx_competitors_domain', 'competitors', ['domain'])
    op.create_index('idx_brand_mentions_user_id', 'brand_mentions', ['user_id'])
    op.create_index('idx_brand_mentions_status', 'brand_mentions', ['status'])
    op.create_index('idx_analytics_metrics_goal_id', 'analytics_metrics', ['goal_id'])
    op.create_index('idx_execution_logs_agent_id', 'execution_logs', ['agent_id'])
    op.create_index('idx_execution_logs_goal_id', 'execution_logs', ['goal_id'])
    op.create_index('idx_execution_logs_status', 'execution_logs', ['status'])

def downgrade():
    # Drop indexes
    op.drop_index('idx_users_email')
    op.drop_index('idx_goals_user_id')
    # ... drop other indexes
```

## Step 5: Create Seed Data

### 5.1 Create Seed Script

Create `scripts/seed_database.py`:

```python
import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models import Base, User, Goal, Agent, AgentType
from app.models.user import UserRole, SubscriptionTier
from app.models.goal import GoalStatus
from app.models.agent import AgentStatus
import uuid
from datetime import datetime

# Create engine
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_database():
    """Seed database with initial data."""
    
    db = SessionLocal()
    
    try:
        # Create test user
        user = User(
            id=uuid.uuid4(),
            email="test@example.com",
            password_hash="hashed_password",
            first_name="Test",
            last_name="User",
            company_name="Test Company",
            role=UserRole.ADMIN,
            subscription_tier=SubscriptionTier.PROFESSIONAL,
            is_active=True,
        )
        db.add(user)
        db.commit()
        
        # Create test goal
        goal = Goal(
            id=uuid.uuid4(),
            user_id=str(user.id),
            name="Test Goal",
            description="Test SEO goal",
            target_keywords=["python", "fastapi"],
            target_locations=["United States"],
            desired_ranking_positions=[1, 2, 3],
            optimization_dimensions=["GSO", "NLP"],
            status=GoalStatus.ACTIVE,
            target_website_url="https://example.com",
        )
        db.add(goal)
        db.commit()
        
        # Create test agents
        for agent_type in AgentType:
            agent = Agent(
                id=uuid.uuid4(),
                agent_type=agent_type,
                status=AgentStatus.IDLE,
            )
            db.add(agent)
        db.commit()
        
        print("Database seeded successfully!")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
```

## Step 6: Run Migrations

### 6.1 Apply Migrations

```bash
# Apply all migrations
alembic upgrade head

# Check migration status
alembic current

# View migration history
alembic history
```

### 6.2 Seed Database

```bash
# Run seed script
python scripts/seed_database.py
```

## Step 7: Document Schema and Relationships

### 7.1 Create Schema Documentation

Create `docs/DATABASE_SCHEMA_DOCUMENTATION.md`:

```markdown
# Database Schema Documentation

## Entity Relationship Diagram

```
User (1) ──── (N) Goal
User (1) ──── (N) BrandMention
Goal (1) ──── (N) Ranking
Goal (1) ──── (N) Backlink
Goal (1) ──── (N) Content
Goal (1) ──── (N) Competitor
Goal (1) ──── (N) AnalyticsMetric
Goal (1) ──── (N) ExecutionLog
Agent (1) ──── (N) ExecutionLog
```

## Table Descriptions

### Users Table
- Stores user account information
- Primary key: id (UUID)
- Unique constraint: email
- Indexes: email, created_at

### Goals Table
- Stores SEO goals
- Primary key: id (UUID)
- Foreign key: user_id
- Indexes: user_id, status, created_at

### Agents Table
- Stores AI agent instances
- Primary key: id (UUID)
- Indexes: agent_type, status

### Rankings Table
- Stores keyword rankings
- Primary key: id (UUID)
- Foreign key: goal_id
- Indexes: goal_id, keyword, location, recorded_at

### Backlinks Table
- Stores backlink data
- Primary key: id (UUID)
- Foreign key: goal_id
- Indexes: goal_id, source_url, status

### Content Table
- Stores generated content
- Primary key: id (UUID)
- Foreign key: goal_id
- Indexes: goal_id, status

### Competitors Table
- Stores competitor data
- Primary key: id (UUID)
- Foreign key: goal_id
- Indexes: goal_id, domain

### BrandMentions Table
- Stores brand mentions
- Primary key: id (UUID)
- Foreign key: user_id
- Indexes: user_id, status, source_url

### AnalyticsMetrics Table
- Stores analytics data
- Primary key: id (UUID)
- Foreign key: goal_id
- Indexes: goal_id, metric_type, recorded_at

### ExecutionLogs Table
- Stores agent execution logs
- Primary key: id (UUID)
- Foreign keys: agent_id, goal_id
- Indexes: agent_id, goal_id, status
```

## Verification Checklist

- [ ] Alembic initialized
- [ ] Alembic environment configured
- [ ] Base model class created
- [ ] All 10 entity models created
- [ ] Relationships defined correctly
- [ ] Foreign keys configured
- [ ] Indexes created
- [ ] Initial migration generated
- [ ] Migrations applied successfully
- [ ] Seed data created
- [ ] Database verified
- [ ] Schema documentation created

## Next Steps

1. **Task 1.7**: Setup Authentication System
2. **Task 1.8**: Create Base API Endpoints

## Support and Resources

- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

**Status**: ✅ Complete
**Last Updated**: 2024
**Maintained By**: Development Team
