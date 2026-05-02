# Alembic Database Migration Guide

## Overview

Alembic is a lightweight database migration tool for SQLAlchemy. It allows you to manage database schema changes in a version-controlled, reproducible way.

## Installation

```bash
pip install alembic sqlalchemy psycopg2-binary
```

## Initial Setup

### 1. Initialize Alembic

```bash
alembic init alembic
```

This creates the following structure:

```
alembic/
├── versions/          # Migration scripts
├── env.py            # Migration environment configuration
├── script.py.mako    # Migration template
└── README
alembic.ini           # Alembic configuration file
```

### 2. Configure Alembic

Edit `alembic.ini`:

```ini
# Database connection string
sqlalchemy.url = driver://user:pass@localhost/dbname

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

### 3. Configure `env.py`

Edit `alembic/env.py` to use SQLAlchemy models:

```python
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
from app.models import Base  # Import your SQLAlchemy models

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/seo_platform")

config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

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

## Creating Migrations

### 1. Auto-Generate Migration

Alembic can automatically detect changes in your SQLAlchemy models:

```bash
alembic revision --autogenerate -m "Add users table"
```

This creates a new migration file in `alembic/versions/`.

### 2. Manual Migration

For complex changes, create a manual migration:

```bash
alembic revision -m "Add custom index"
```

Edit the generated file in `alembic/versions/`:

```python
"""Add custom index

Revision ID: 001
Revises: 
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    """Apply migration"""
    op.create_index('idx_users_email', 'users', ['email'])

def downgrade() -> None:
    """Revert migration"""
    op.drop_index('idx_users_email', table_name='users')
```

## Migration Workflow

### 1. Create Migration

```bash
# After modifying SQLAlchemy models
alembic revision --autogenerate -m "Descriptive message"
```

### 2. Review Migration

```bash
# Check the generated migration file
cat alembic/versions/001_descriptive_message.py
```

### 3. Apply Migration

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade 001

# Apply N migrations
alembic upgrade +2
```

### 4. Verify Migration

```bash
# Check current revision
alembic current

# View migration history
alembic history

# View migration details
alembic show 001
```

### 5. Rollback Migration

```bash
# Rollback to previous revision
alembic downgrade -1

# Rollback to specific revision
alembic downgrade 000

# Rollback all migrations
alembic downgrade base
```

## Migration Best Practices

### 1. Naming Conventions

Use descriptive names for migrations:

```bash
# Good
alembic revision --autogenerate -m "Add ranking_records table"
alembic revision --autogenerate -m "Add indexes to seo_goals"
alembic revision --autogenerate -m "Add status column to content"

# Bad
alembic revision --autogenerate -m "Update schema"
alembic revision --autogenerate -m "Fix"
```

### 2. One Change Per Migration

Keep migrations focused on a single change:

```python
# Good - One migration per change
# Migration 1: Create table
# Migration 2: Add index
# Migration 3: Add constraint

# Bad - Multiple unrelated changes
def upgrade():
    op.create_table('users', ...)
    op.create_table('goals', ...)
    op.create_index('idx_users_email', ...)
    op.add_column('users', 'new_column', ...)
```

### 3. Test Migrations

Always test migrations before deploying:

```bash
# Test upgrade
alembic upgrade head

# Test downgrade
alembic downgrade -1

# Test upgrade again
alembic upgrade head
```

### 4. Handle Data Migrations

For data migrations, use raw SQL:

```python
def upgrade() -> None:
    """Migrate data"""
    op.execute("""
        UPDATE users 
        SET role = 'analyst' 
        WHERE role IS NULL
    """)

def downgrade() -> None:
    """Revert data migration"""
    op.execute("""
        UPDATE users 
        SET role = NULL 
        WHERE role = 'analyst'
    """)
```

### 5. Use Transactions

Alembic wraps migrations in transactions by default. For operations that don't support transactions:

```python
def upgrade() -> None:
    # This operation doesn't support transactions
    with op.get_context().autocommit.context():
        op.execute("CREATE INDEX CONCURRENTLY idx_name ON table(column)")
```

## Common Migration Patterns

### Create Table

```python
def upgrade() -> None:
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('email')
    )

def downgrade() -> None:
    op.drop_table('users')
```

### Add Column

```python
def upgrade() -> None:
    op.add_column('users', sa.Column('phone', sa.String(20)))

def downgrade() -> None:
    op.drop_column('users', 'phone')
```

### Add Index

```python
def upgrade() -> None:
    op.create_index('idx_users_email', 'users', ['email'])

def downgrade() -> None:
    op.drop_index('idx_users_email', table_name='users')
```

### Add Foreign Key

```python
def upgrade() -> None:
    op.create_foreign_key(
        'fk_goals_user_id',
        'seo_goals',
        'users',
        ['user_id'],
        ['id'],
        ondelete='CASCADE'
    )

def downgrade() -> None:
    op.drop_constraint('fk_goals_user_id', 'seo_goals', type_='foreignkey')
```

### Rename Column

```python
def upgrade() -> None:
    op.alter_column('users', 'name', new_column_name='full_name')

def downgrade() -> None:
    op.alter_column('users', 'full_name', new_column_name='name')
```

### Modify Column Type

```python
def upgrade() -> None:
    op.alter_column(
        'users',
        'age',
        existing_type=sa.Integer(),
        type_=sa.String(50)
    )

def downgrade() -> None:
    op.alter_column(
        'users',
        'age',
        existing_type=sa.String(50),
        type_=sa.Integer()
    )
```

## Deployment Workflow

### 1. Development

```bash
# Create migration
alembic revision --autogenerate -m "Add new feature"

# Test locally
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```

### 2. Staging

```bash
# Deploy to staging
git push origin feature-branch

# Run migrations on staging
alembic upgrade head

# Test feature on staging
# ...

# Verify rollback works
alembic downgrade -1
alembic upgrade head
```

### 3. Production

```bash
# Merge to main
git merge feature-branch

# Deploy to production
# (via CI/CD pipeline)

# Run migrations
alembic upgrade head

# Verify
alembic current
```

## Troubleshooting

### Migration Conflicts

If multiple developers create migrations simultaneously:

```bash
# Check migration history
alembic history

# Resolve conflicts manually
# Edit migration files to ensure proper ordering
# Update down_revision in conflicting migrations
```

### Failed Migration

If a migration fails:

```bash
# Check current state
alembic current

# Rollback to previous state
alembic downgrade -1

# Fix migration file
# ...

# Re-apply
alembic upgrade head
```

### Sync Database with Models

If database is out of sync with models:

```bash
# Generate migration to sync
alembic revision --autogenerate -m "Sync database with models"

# Review and apply
alembic upgrade head
```

## Integration with FastAPI

### 1. Create Migration on Startup

```python
# app/main.py
from alembic.config import Config
from alembic.script import ScriptDirectory
from alembic.runtime.migration import MigrationContext
from sqlalchemy import create_engine

def run_migrations():
    """Run pending migrations on startup"""
    alembic_cfg = Config("alembic.ini")
    engine = create_engine(DATABASE_URL)
    
    with engine.begin() as connection:
        context = MigrationContext.configure(connection)
        script = ScriptDirectory.from_config(alembic_cfg)
        
        # Get current revision
        current_rev = context.get_current_revision()
        
        # Get head revision
        head_rev = script.get_current_head()
        
        # Run migrations if needed
        if current_rev != head_rev:
            from alembic.command import upgrade
            upgrade(alembic_cfg, 'head')

@app.on_event("startup")
async def startup_event():
    run_migrations()
```

### 2. Create Migration Endpoint

```python
# app/routers/admin.py
from fastapi import APIRouter, Depends
from alembic.config import Config
from alembic.command import upgrade, downgrade

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/migrations/upgrade")
async def run_upgrade(current_user = Depends(get_admin_user)):
    """Run pending migrations"""
    alembic_cfg = Config("alembic.ini")
    upgrade(alembic_cfg, 'head')
    return {"status": "success", "message": "Migrations applied"}

@router.post("/migrations/downgrade")
async def run_downgrade(current_user = Depends(get_admin_user)):
    """Rollback last migration"""
    alembic_cfg = Config("alembic.ini")
    downgrade(alembic_cfg, '-1')
    return {"status": "success", "message": "Migration rolled back"}
```

## References

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
