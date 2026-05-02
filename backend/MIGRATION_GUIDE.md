# Database Migration Guide

## Overview

This guide provides comprehensive instructions for managing database migrations in the AI SEO Agent SaaS Platform. The project uses **Alembic** for version-controlled database migrations.

## Quick Start

### Prerequisites

1. PostgreSQL database running
2. Python dependencies installed: `pip install -r requirements.txt`
3. Environment variables configured in `.env`

### Initial Setup

```bash
# 1. Create database
createdb seo_agent_db

# 2. Apply all migrations
alembic upgrade head

# 3. Seed sample data (optional)
python scripts/seed_data.py
```

## Migration Commands

### Viewing Migrations

```bash
# Show current migration version
alembic current

# Show migration history
alembic history

# Show migration details
alembic history --verbose
```

### Applying Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific number of migrations
alembic upgrade +2

# Apply to specific revision
alembic upgrade 001

# Apply to specific revision by name
alembic upgrade 001_initial_migration
```

### Rolling Back Migrations

```bash
# Rollback one migration
alembic downgrade -1

# Rollback multiple migrations
alembic downgrade -2

# Rollback to specific revision
alembic downgrade 001

# Rollback all migrations
alembic downgrade base
```

## Creating New Migrations

### Auto-Generate Migration

When you modify SQLAlchemy models, auto-generate a migration:

```bash
# Auto-generate migration based on model changes
alembic revision --autogenerate -m "Add new column to users table"

# This creates a new file in migrations/versions/
```

### Manual Migration

For complex changes, create a manual migration:

```bash
# Create empty migration
alembic revision -m "Custom migration description"

# Edit the generated file in migrations/versions/
# Add upgrade() and downgrade() functions
```

### Migration File Structure

```python
"""Migration description

Revision ID: 002
Revises: 001
Create Date: 2024-01-15 10:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Apply migration."""
    # Add your upgrade logic here
    op.add_column('users', sa.Column('new_column', sa.String(255)))


def downgrade() -> None:
    """Revert migration."""
    # Add your downgrade logic here
    op.drop_column('users', 'new_column')
```

## Database Schema

### Core Entities (10 Tables)

1. **users** - User accounts and authentication
2. **ai_agents** - AI agent definitions
3. **seo_goals** - SEO optimization goals
4. **execution_logs** - Agent execution logs
5. **ranking_records** - Keyword rankings
6. **backlinks** - Backlink tracking
7. **content** - Generated content
8. **competitors** - Competitor analysis
9. **brand_mentions** - Brand mention tracking
10. **analytics_metrics** - SEO metrics

### Relationships

```
User (1) ──┬──→ SEOGoal (N)
           └──→ BrandMention (N)

SEOGoal (1) ──┬──→ RankingRecord (N)
              ├──→ Backlink (N)
              ├──→ Content (N)
              ├──→ Competitor (N)
              ├──→ AnalyticsMetric (N)
              └──→ ExecutionLog (N)

AIAgent (1) ──→ ExecutionLog (N)
```

### Cascade Delete

- Deleting a User cascades to all their goals and mentions
- Deleting a SEOGoal cascades to all related data
- Deleting an AIAgent cascades to all its execution logs

## Testing Migrations

### Run Migration Tests

```bash
# Run all migration tests
pytest tests/test_migrations.py -v

# Run specific test class
pytest tests/test_migrations.py::TestMigrationStructure -v

# Run specific test
pytest tests/test_migrations.py::TestMigrationStructure::test_all_tables_exist -v
```

### Run Relationship Tests

```bash
# Run all relationship tests
pytest tests/test_relationships.py -v

# Run specific relationship test
pytest tests/test_relationships.py::TestUserRelationships -v
```

### Test Coverage

Migration tests verify:
- ✓ All tables are created
- ✓ All columns exist with correct types
- ✓ All indexes are created
- ✓ Foreign key constraints are enforced
- ✓ Cascade delete works correctly
- ✓ Default values are applied
- ✓ Unique constraints are enforced
- ✓ Data integrity is maintained

## Seeding Data

### Run Seed Script

```bash
# From backend directory
python scripts/seed_data.py
```

### Seed Data Includes

- 2 sample users with different roles
- 10 AI agents (all optimization dimensions)
- 2 SEO goals with keywords and locations
- 2 execution logs with various statuses
- 2 ranking records with metrics
- 2 backlinks with authority scores
- 2 content pieces (published and draft)
- 2 competitors with analysis data
- 2 brand mentions with sentiment
- 3 analytics metrics

## Troubleshooting

### Issue: Migration Fails

**Solution:**
1. Check database connection: `psql -U postgres -d seo_agent_db`
2. Review migration file for syntax errors
3. Check for conflicting migrations
4. Rollback and retry: `alembic downgrade -1`

### Issue: Alembic Can't Find Models

**Solution:**
1. Ensure `app/models/base.py` imports all models
2. Check `migrations/env.py` has correct imports
3. Verify `PYTHONPATH` includes backend directory

### Issue: Foreign Key Constraint Violation

**Solution:**
1. Check data integrity before migration
2. Ensure parent records exist before child records
3. Review cascade delete settings

### Issue: Index Already Exists

**Solution:**
1. Check if migration was partially applied
2. Rollback and reapply: `alembic downgrade -1 && alembic upgrade head`
3. Check for duplicate index names

## Best Practices

### When Creating Migrations

1. **Keep migrations small** - One logical change per migration
2. **Test thoroughly** - Run tests before committing
3. **Write clear descriptions** - Use descriptive migration names
4. **Include both upgrade and downgrade** - Always provide rollback logic
5. **Test rollback** - Verify downgrade works correctly

### When Modifying Models

1. **Update models first** - Modify SQLAlchemy models
2. **Generate migration** - Use `alembic revision --autogenerate`
3. **Review migration** - Check generated SQL
4. **Test migration** - Run on test database first
5. **Commit together** - Commit model and migration changes together

### Production Deployments

1. **Backup database** - Always backup before migrations
2. **Test on staging** - Run migrations on staging first
3. **Plan downtime** - Schedule migrations during maintenance windows
4. **Monitor performance** - Watch for slow queries after migration
5. **Have rollback plan** - Know how to rollback if needed

## Configuration

### Alembic Configuration

File: `alembic.ini`

Key settings:
- `script_location` - Location of migration scripts
- `sqlalchemy.url` - Database connection string (set via environment)
- `version_path_separator` - Path separator for version files

### Environment Configuration

File: `migrations/env.py`

Key settings:
- `target_metadata` - SQLAlchemy metadata to track
- `compare_type` - Compare column types
- `compare_server_default` - Compare server defaults

## Advanced Topics

### Branching Migrations

For parallel development:

```bash
# Create branch migration
alembic revision --branch-label feature-branch -m "Feature migration"

# Merge branches
alembic merge -m "Merge feature branch"
```

### Conditional Migrations

For environment-specific changes:

```python
def upgrade() -> None:
    """Apply migration."""
    if op.get_context().dialect.name == 'postgresql':
        # PostgreSQL-specific migration
        op.execute("CREATE EXTENSION IF NOT EXISTS uuid-ossp")
```

### Data Migrations

For data transformations:

```python
def upgrade() -> None:
    """Apply migration."""
    # Add new column
    op.add_column('users', sa.Column('new_field', sa.String(255)))
    
    # Migrate data
    connection = op.get_bind()
    connection.execute("UPDATE users SET new_field = old_field")
```

## References

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/en/20/orm/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Database Schema Documentation](./DATABASE_SCHEMA.md)
