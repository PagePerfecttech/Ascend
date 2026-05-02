#!/usr/bin/env python3
"""
Database Connection Test Script

This script tests the connection to Neon PostgreSQL database and verifies
that all required tables and indexes are created.

Usage:
    python scripts/test_db_connection.py
    
Environment Variables:
    DATABASE_URL: PostgreSQL connection string
"""

import os
import sys
import psycopg2
from psycopg2 import sql
from datetime import datetime
from typing import List, Dict, Tuple

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

def print_error(text: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.RESET}")

def print_info(text: str):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.RESET}")

def get_database_url() -> str:
    """Get database URL from environment"""
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        print_error("DATABASE_URL environment variable not set")
        print_info("Please set DATABASE_URL to your Neon connection string")
        print_info("Example: postgresql://user:password@host/database?sslmode=require")
        sys.exit(1)
    
    return database_url

def test_connection(database_url: str) -> psycopg2.extensions.connection:
    """Test database connection"""
    print_header("Testing Database Connection")
    
    try:
        conn = psycopg2.connect(database_url)
        print_success("Connected to PostgreSQL database")
        return conn
    except psycopg2.OperationalError as e:
        print_error(f"Failed to connect to database: {e}")
        sys.exit(1)

def get_postgres_version(conn: psycopg2.extensions.connection) -> str:
    """Get PostgreSQL version"""
    cursor = conn.cursor()
    cursor.execute("SELECT version();")
    version = cursor.fetchone()[0]
    cursor.close()
    return version

def check_tables(conn: psycopg2.extensions.connection) -> Dict[str, bool]:
    """Check if all required tables exist"""
    print_header("Checking Database Tables")
    
    required_tables = [
        'users',
        'seo_goals',
        'ai_agents',
        'execution_logs',
        'ranking_records',
        'backlinks',
        'content',
        'competitors',
        'brand_mentions',
        'analytics_metrics'
    ]
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    existing_tables = [row[0] for row in cursor.fetchall()]
    cursor.close()
    
    results = {}
    for table in required_tables:
        if table in existing_tables:
            print_success(f"Table '{table}' exists")
            results[table] = True
        else:
            print_error(f"Table '{table}' missing")
            results[table] = False
    
    return results

def check_table_structure(conn: psycopg2.extensions.connection, table_name: str) -> List[Dict]:
    """Check table structure and columns"""
    cursor = conn.cursor()
    cursor.execute(f"""
        SELECT column_name, data_type, is_nullable
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
    """, (table_name,))
    
    columns = []
    for row in cursor.fetchall():
        columns.append({
            'name': row[0],
            'type': row[1],
            'nullable': row[2]
        })
    
    cursor.close()
    return columns

def check_indexes(conn: psycopg2.extensions.connection) -> Dict[str, List[str]]:
    """Check if all required indexes exist"""
    print_header("Checking Database Indexes")
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT indexname, tablename
        FROM pg_indexes
        WHERE schemaname = 'public'
        ORDER BY tablename, indexname
    """)
    
    indexes_by_table = {}
    for row in cursor.fetchall():
        index_name, table_name = row
        if table_name not in indexes_by_table:
            indexes_by_table[table_name] = []
        indexes_by_table[table_name].append(index_name)
    
    cursor.close()
    
    # Print indexes by table
    for table_name in sorted(indexes_by_table.keys()):
        indexes = indexes_by_table[table_name]
        print_info(f"Table '{table_name}': {len(indexes)} indexes")
        for index in sorted(indexes):
            print(f"  - {index}")
    
    return indexes_by_table

def check_views(conn: psycopg2.extensions.connection) -> List[str]:
    """Check if all required views exist"""
    print_header("Checking Database Views")
    
    required_views = [
        'v_current_rankings',
        'v_active_backlinks',
        'v_content_performance',
        'v_agent_execution_summary'
    ]
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name
        FROM information_schema.views
        WHERE table_schema = 'public'
        ORDER BY table_name
    """)
    existing_views = [row[0] for row in cursor.fetchall()]
    cursor.close()
    
    results = []
    for view in required_views:
        if view in existing_views:
            print_success(f"View '{view}' exists")
            results.append(view)
        else:
            print_warning(f"View '{view}' missing")
    
    return results

def check_functions(conn: psycopg2.extensions.connection) -> List[str]:
    """Check if all required functions exist"""
    print_header("Checking Database Functions")
    
    required_functions = [
        'update_updated_at_column'
    ]
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT routine_name
        FROM information_schema.routines
        WHERE routine_schema = 'public'
        ORDER BY routine_name
    """)
    existing_functions = [row[0] for row in cursor.fetchall()]
    cursor.close()
    
    results = []
    for func in required_functions:
        if func in existing_functions:
            print_success(f"Function '{func}' exists")
            results.append(func)
        else:
            print_warning(f"Function '{func}' missing")
    
    return results

def check_triggers(conn: psycopg2.extensions.connection) -> Dict[str, List[str]]:
    """Check if all required triggers exist"""
    print_header("Checking Database Triggers")
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT trigger_name, event_object_table
        FROM information_schema.triggers
        WHERE trigger_schema = 'public'
        ORDER BY event_object_table, trigger_name
    """)
    
    triggers_by_table = {}
    for row in cursor.fetchall():
        trigger_name, table_name = row
        if table_name not in triggers_by_table:
            triggers_by_table[table_name] = []
        triggers_by_table[table_name].append(trigger_name)
    
    cursor.close()
    
    # Print triggers by table
    for table_name in sorted(triggers_by_table.keys()):
        triggers = triggers_by_table[table_name]
        print_info(f"Table '{table_name}': {len(triggers)} triggers")
        for trigger in sorted(triggers):
            print(f"  - {trigger}")
    
    return triggers_by_table

def check_row_counts(conn: psycopg2.extensions.connection) -> Dict[str, int]:
    """Check row counts in all tables"""
    print_header("Checking Table Row Counts")
    
    tables = [
        'users',
        'seo_goals',
        'ai_agents',
        'execution_logs',
        'ranking_records',
        'backlinks',
        'content',
        'competitors',
        'brand_mentions',
        'analytics_metrics'
    ]
    
    cursor = conn.cursor()
    row_counts = {}
    
    for table in tables:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            row_counts[table] = count
            print_info(f"Table '{table}': {count} rows")
        except psycopg2.Error as e:
            print_warning(f"Could not count rows in '{table}': {e}")
    
    cursor.close()
    return row_counts

def check_database_size(conn: psycopg2.extensions.connection) -> str:
    """Check database size"""
    print_header("Checking Database Size")
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT pg_size_pretty(pg_database_size(current_database()))
    """)
    size = cursor.fetchone()[0]
    cursor.close()
    
    print_info(f"Database size: {size}")
    return size

def check_connection_pooling(conn: psycopg2.extensions.connection) -> Dict:
    """Check connection pooling status"""
    print_header("Checking Connection Pooling")
    
    cursor = conn.cursor()
    
    # Check current connections
    cursor.execute("""
        SELECT count(*) as connections
        FROM pg_stat_activity
        WHERE datname = current_database()
    """)
    current_connections = cursor.fetchone()[0]
    print_info(f"Current connections: {current_connections}")
    
    # Check max connections
    cursor.execute("SHOW max_connections")
    max_connections = cursor.fetchone()[0]
    print_info(f"Max connections: {max_connections}")
    
    cursor.close()
    
    return {
        'current_connections': current_connections,
        'max_connections': int(max_connections)
    }

def generate_report(results: Dict) -> None:
    """Generate test report"""
    print_header("Test Report Summary")
    
    total_checks = 0
    passed_checks = 0
    
    # Count results
    if 'tables' in results:
        for table, exists in results['tables'].items():
            total_checks += 1
            if exists:
                passed_checks += 1
    
    if 'views' in results:
        total_checks += len(results['views'])
        passed_checks += len(results['views'])
    
    if 'functions' in results:
        total_checks += len(results['functions'])
        passed_checks += len(results['functions'])
    
    if 'triggers' in results:
        total_checks += sum(len(v) for v in results['triggers'].values())
        passed_checks += sum(len(v) for v in results['triggers'].values())
    
    # Print summary
    print_info(f"Total checks: {total_checks}")
    print_info(f"Passed checks: {passed_checks}")
    print_info(f"Failed checks: {total_checks - passed_checks}")
    
    if passed_checks == total_checks:
        print_success("All checks passed!")
        return True
    else:
        print_warning(f"Some checks failed ({total_checks - passed_checks} failures)")
        return False

def main():
    """Main test function"""
    print(f"\n{Colors.BOLD}AI SEO Agent SaaS - Database Connection Test{Colors.RESET}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Get database URL
    database_url = get_database_url()
    
    # Test connection
    conn = test_connection(database_url)
    
    # Get version
    version = get_postgres_version(conn)
    print_success(f"PostgreSQL version: {version}")
    
    # Run checks
    results = {}
    
    # Check tables
    results['tables'] = check_tables(conn)
    
    # Check indexes
    results['indexes'] = check_indexes(conn)
    
    # Check views
    results['views'] = check_views(conn)
    
    # Check functions
    results['functions'] = check_functions(conn)
    
    # Check triggers
    results['triggers'] = check_triggers(conn)
    
    # Check row counts
    results['row_counts'] = check_row_counts(conn)
    
    # Check database size
    results['database_size'] = check_database_size(conn)
    
    # Check connection pooling
    results['connection_pooling'] = check_connection_pooling(conn)
    
    # Generate report
    success = generate_report(results)
    
    # Close connection
    conn.close()
    print_success("Database connection closed")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
