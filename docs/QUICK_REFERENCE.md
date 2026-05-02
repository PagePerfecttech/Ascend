# Database Quick Reference Guide

## Connection Strings

### Development (Direct Connection)
```
postgresql://[username]:[password]@[host]/[database]?sslmode=require
```

### Production (Pooled Connection)
```
postgresql://[username]:[password]@[host]-pooler/[database]?sslmode=require
```

## Common Commands

### Connect to Database
```bash
# Direct connection
psql "postgresql://user:password@host/database?sslmode=require"

# Pooled connection
psql "postgresql://user:password@host-pooler/database?sslmode=require"
```

### Test Connection
```bash
python scripts/test_db_connection.py
```

### Create Backup
```bash
python scripts/backup_database.py
python scripts/backup_database.py --upload-r2
python scripts/backup_database.py --upload-s3
```

### Restore from Backup
```bash
python scripts/backup_database.py --restore backup_20240101_120000.sql.gz
```

### List Backups
```bash
python scripts/backup_database.py --list
```

## Database Entities

| Entity | Purpose | Key Fields |
|--------|---------|-----------|
| **users** | User accounts | id, email, password_hash, role, subscription_tier |
| **seo_goals** | SEO goals | id, user_id, target_keywords, target_locations, status |
| **ai_agents** | AI agents | id, agent_type, status, assigned_goals |
| **execution_logs** | Agent execution | id, agent_id, goal_id, status, results |
| **ranking_records** | Keyword rankings | id, goal_id, keyword, ranking_position |
| **backlinks** | Backlink tracking | id, goal_id, source_url, status, quality_score |
| **content** | Generated content | id, goal_id, title, status, seo_score |
| **competitors** | Competitor data | id, goal_id, domain, keywords_ranking |
| **brand_mentions** | Brand mentions | id, user_id, mention_text, sentiment |
| **analytics_metrics** | Performance metrics | id, goal_id, metric_type, metric_value |

## Useful Queries

### Get User's Goals
```sql
SELECT id, name, status, created_at 
FROM seo_goals 
WHERE user_id = 'user-uuid' 
ORDER BY created_at DESC;
```

### Get Current Rankings
```sql
SELECT keyword, location, ranking_position, recorded_at
FROM ranking_records
WHERE goal_id = 'goal-uuid'
ORDER BY recorded_at DESC
LIMIT 1;
```

### Get Active Backlinks
```sql
SELECT source_url, domain_authority, quality_score
FROM backlinks
WHERE goal_id = 'goal-uuid' AND status = 'active'
ORDER BY quality_score DESC;
```

### Get Content Performance
```sql
SELECT title, status, seo_score, published_at
FROM content
WHERE goal_id = 'goal-uuid'
ORDER BY published_at DESC;
```

### Get Agent Execution History
```sql
SELECT task_type, status, start_time, end_time, duration_seconds
FROM execution_logs
WHERE agent_id = 'agent-uuid'
ORDER BY start_time DESC
LIMIT 10;
```

### Get Analytics Metrics
```sql
SELECT metric_type, metric_value, recorded_at
FROM analytics_metrics
WHERE goal_id = 'goal-uuid'
ORDER BY recorded_at DESC;
```

## Alembic Commands

### Create Migration
```bash
alembic revision --autogenerate -m "Description"
```

### Apply Migrations
```bash
alembic upgrade head
```

### Rollback Migration
```bash
alembic downgrade -1
```

### Check Current Revision
```bash
alembic current
```

### View Migration History
```bash
alembic history
```

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@host/database?sslmode=require
DATABASE_POOL_URL=postgresql://user:password@host-pooler/database?sslmode=require

# Neon
NEON_PROJECT_ID=your_project_id
NEON_API_KEY=your_api_key

# Backup
BACKUP_ENABLED=true
BACKUP_STORAGE_TYPE=r2  # or s3
R2_BUCKET_NAME=your-bucket
```

## Performance Tips

### Query Optimization
1. Always use indexes on WHERE clauses
2. Use EXPLAIN ANALYZE to check query plans
3. Avoid SELECT * - specify needed columns
4. Use LIMIT for large result sets

### Connection Pooling
1. Use pooled connection string for production
2. Set appropriate pool size (default: 20)
3. Monitor connection count
4. Close connections properly

### Backup Strategy
1. Enable automatic backups in Neon
2. Test restore procedures regularly
3. Upload backups to R2/S3 for redundancy
4. Monitor backup completion

## Troubleshooting

### Connection Refused
```bash
# Check connection string
echo $DATABASE_URL

# Test with psql
psql "postgresql://user:password@host/database?sslmode=require"

# Check Neon console for IP whitelist
```

### Slow Queries
```sql
-- Check query plan
EXPLAIN ANALYZE SELECT ...;

-- Check index usage
SELECT * FROM pg_stat_user_indexes;

-- Analyze table
ANALYZE table_name;
```

### Connection Pool Exhausted
```bash
# Use pooled connection string
DATABASE_POOL_URL=postgresql://user:password@host-pooler/database?sslmode=require

# Reduce pool size in application
pool_size=10
max_overflow=5
```

### Backup Issues
```bash
# Check backup status
python scripts/test_db_connection.py

# Create manual backup
python scripts/backup_database.py

# Verify backup file
ls -lh backups/
```

## Documentation Links

- [Full Setup Guide](./NEON_DB_SETUP.md)
- [Migration Guide](./ALEMBIC_MIGRATION_GUIDE.md)
- [Database README](./DATABASE_README.md)
- [Verification Checklist](./SETUP_VERIFICATION_CHECKLIST.md)
- [Completion Summary](./TASK_1_1_COMPLETION_SUMMARY.md)

## External Resources

- [Neon Documentation](https://neon.tech/docs)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [PgBouncer Documentation](https://www.pgbouncer.org/)

## Support

For issues:
1. Check troubleshooting sections in documentation
2. Review Neon console for error messages
3. Check application logs
4. Contact Neon support if needed

---

**Last Updated**: 2024
**Version**: 1.0
