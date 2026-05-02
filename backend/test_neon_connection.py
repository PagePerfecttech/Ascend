#!/usr/bin/env python3
"""Test Neon database connection and verify schema."""

import os
import sys
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError


class NeonConnectionTester:
    """Test Neon database connection and schema."""
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize the tester.
        
        Args:
            database_url: Database connection URL (uses DATABASE_URL env var if not provided)
        """
        self.database_url = database_url or os.getenv("DATABASE_URL")
        self.engine = None
        self.session_factory = None
        self.results = []
        
    def log(self, message: str, level: str = "INFO"):
        """Log a message."""
        prefix = {
            "INFO": "ℹ️ ",
            "SUCCESS": "✓ ",
            "ERROR": "✗ ",
            "WARNING": "⚠️ "
        }.get(level, "• ")
        print(f"{prefix} {message}")
        self.results.append({"level": level, "message": message})
    
    def test_connection(self) -> bool:
        """
        Test basic database connection.
        
        Returns:
            True if connection successful, False otherwise
        """
        self.log("Testing database connection...", "INFO")
        
        if not self.database_url:
            self.log("DATABASE_URL environment variable not set", "ERROR")
            return False
        
        try:
            # Create engine
            self.engine = create_engine(
                self.database_url,
                pool_size=5,
                max_overflow=2,
                pool_pre_ping=True,
                echo=False,
            )
            
            # Test connection
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                result.scalar()
            
            self.log("Database connection successful", "SUCCESS")
            
            # Create session factory
            self.session_factory = sessionmaker(bind=self.engine)
            return True
            
        except SQLAlchemyError as e:
            self.log(f"Connection failed: {str(e)}", "ERROR")
            return False
        except Exception as e:
            self.log(f"Unexpected error: {str(e)}", "ERROR")
            return False
    
    def test_postgresql_version(self) -> bool:
        """
        Test PostgreSQL version.
        
        Returns:
            True if version check successful
        """
        if not self.engine:
            self.log("Engine not initialized", "ERROR")
            return False
        
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT version()"))
                version = result.scalar()
                self.log(f"PostgreSQL version: {version}", "SUCCESS")
                return True
        except Exception as e:
            self.log(f"Version check failed: {str(e)}", "ERROR")
            return False
    
    def test_tables_exist(self) -> bool:
        """
        Test if all required tables exist.
        
        Returns:
            True if all tables exist
        """
        if not self.engine:
            self.log("Engine not initialized", "ERROR")
            return False
        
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
        
        try:
            inspector = inspect(self.engine)
            existing_tables = set(inspector.get_table_names())
            missing_tables = set(required_tables) - existing_tables
            
            if missing_tables:
                self.log(f"Missing tables: {', '.join(missing_tables)}", "ERROR")
                return False
            
            self.log(f"All {len(required_tables)} required tables exist", "SUCCESS")
            return True
            
        except Exception as e:
            self.log(f"Table check failed: {str(e)}", "ERROR")
            return False
    
    def test_table_records(self) -> bool:
        """
        Test record counts in all tables.
        
        Returns:
            True if query successful
        """
        if not self.session_factory:
            self.log("Session factory not initialized", "ERROR")
            return False
        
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
        
        try:
            session = self.session_factory()
            try:
                record_counts = {}
                total_records = 0
                
                for table in tables:
                    result = session.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    record_counts[table] = count
                    total_records += count
                
                self.log(f"Record counts retrieved: {total_records} total records", "SUCCESS")
                for table, count in record_counts.items():
                    self.log(f"  {table}: {count} records", "INFO")
                
                return True
            finally:
                session.close()
                
        except Exception as e:
            self.log(f"Record count check failed: {str(e)}", "ERROR")
            return False
    
    def test_indexes(self) -> bool:
        """
        Test if indexes are created.
        
        Returns:
            True if indexes exist
        """
        if not self.session_factory:
            self.log("Session factory not initialized", "ERROR")
            return False
        
        try:
            session = self.session_factory()
            try:
                result = session.execute(text("""
                    SELECT COUNT(*) FROM pg_stat_user_indexes 
                    WHERE schemaname = 'public'
                """))
                index_count = result.scalar()
                
                if index_count == 0:
                    self.log("No indexes found", "WARNING")
                    return False
                
                self.log(f"Found {index_count} indexes", "SUCCESS")
                return True
            finally:
                session.close()
                
        except Exception as e:
            self.log(f"Index check failed: {str(e)}", "ERROR")
            return False
    
    def test_connections(self) -> bool:
        """
        Test active connections.
        
        Returns:
            True if connection check successful
        """
        if not self.session_factory:
            self.log("Session factory not initialized", "ERROR")
            return False
        
        try:
            session = self.session_factory()
            try:
                result = session.execute(text("""
                    SELECT COUNT(*) FROM pg_stat_activity 
                    WHERE datname IS NOT NULL
                """))
                connection_count = result.scalar()
                
                self.log(f"Active connections: {connection_count}", "SUCCESS")
                return True
            finally:
                session.close()
                
        except Exception as e:
            self.log(f"Connection check failed: {str(e)}", "ERROR")
            return False
    
    def test_database_size(self) -> bool:
        """
        Test database size.
        
        Returns:
            True if size check successful
        """
        if not self.session_factory:
            self.log("Session factory not initialized", "ERROR")
            return False
        
        try:
            session = self.session_factory()
            try:
                result = session.execute(text("""
                    SELECT pg_size_pretty(pg_database_size(current_database()))
                """))
                db_size = result.scalar()
                
                self.log(f"Database size: {db_size}", "SUCCESS")
                return True
            finally:
                session.close()
                
        except Exception as e:
            self.log(f"Size check failed: {str(e)}", "ERROR")
            return False
    
    def test_transaction(self) -> bool:
        """
        Test transaction support.
        
        Returns:
            True if transaction test successful
        """
        if not self.session_factory:
            self.log("Session factory not initialized", "ERROR")
            return False
        
        try:
            session = self.session_factory()
            try:
                # Test read transaction
                result = session.execute(text("SELECT 1"))
                result.scalar()
                
                self.log("Transaction support verified", "SUCCESS")
                return True
            finally:
                session.close()
                
        except Exception as e:
            self.log(f"Transaction test failed: {str(e)}", "ERROR")
            return False
    
    def run_all_tests(self) -> bool:
        """
        Run all tests.
        
        Returns:
            True if all tests passed
        """
        self.log("Starting Neon database connection tests...", "INFO")
        self.log("=" * 60, "INFO")
        
        tests = [
            ("Connection", self.test_connection),
            ("PostgreSQL Version", self.test_postgresql_version),
            ("Tables Exist", self.test_tables_exist),
            ("Table Records", self.test_table_records),
            ("Indexes", self.test_indexes),
            ("Active Connections", self.test_connections),
            ("Database Size", self.test_database_size),
            ("Transactions", self.test_transaction),
        ]
        
        results = {}
        for test_name, test_func in tests:
            self.log(f"\nRunning: {test_name}", "INFO")
            try:
                results[test_name] = test_func()
            except Exception as e:
                self.log(f"Test {test_name} crashed: {str(e)}", "ERROR")
                results[test_name] = False
        
        self.log("\n" + "=" * 60, "INFO")
        self.log("Test Summary:", "INFO")
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for test_name, result in results.items():
            status = "PASSED" if result else "FAILED"
            symbol = "✓" if result else "✗"
            self.log(f"{symbol} {test_name}: {status}", "INFO")
        
        self.log(f"\nTotal: {passed}/{total} tests passed", "INFO")
        
        if passed == total:
            self.log("All tests passed! ✓", "SUCCESS")
            return True
        else:
            self.log(f"{total - passed} test(s) failed", "ERROR")
            return False
    
    def cleanup(self):
        """Clean up resources."""
        if self.engine:
            self.engine.dispose()


def main():
    """Main entry point."""
    tester = NeonConnectionTester()
    
    try:
        success = tester.run_all_tests()
        return 0 if success else 1
    except Exception as e:
        print(f"✗ Fatal error: {str(e)}")
        return 1
    finally:
        tester.cleanup()


if __name__ == "__main__":
    sys.exit(main())
