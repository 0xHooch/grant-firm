#!/usr/bin/env python3
"""
Database Migration Runner for Grant Services AI Firm

Automatically runs database migrations in order and tracks which have been applied.
Creates a migrations_log table to track migration history.

Usage:
    python database/migrate.py              # Run all pending migrations
    python database/migrate.py --status     # Show migration status
    python database/migrate.py --rollback   # Rollback last migration (if supported)
"""
import os
import sys
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from supabase import create_client, Client
import psycopg2
from urllib.parse import urlparse

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    print("❌ Error: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in .env")
    sys.exit(1)

# Initialize Supabase client with service role
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)

# Migration directory
MIGRATIONS_DIR = Path(__file__).parent / "migrations"


class MigrationRunner:
    """Handles database migration execution and tracking."""

    def __init__(self):
        self.supabase = supabase
        self.migrations_dir = MIGRATIONS_DIR
        self.ensure_migrations_log_table()

    def ensure_migrations_log_table(self):
        """Create the migrations_log table if it doesn't exist."""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS migrations_log (
            id SERIAL PRIMARY KEY,
            migration_name VARCHAR(255) NOT NULL UNIQUE,
            applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            execution_time_ms INTEGER,
            status VARCHAR(50) DEFAULT 'completed',
            error_message TEXT
        );

        -- Create index on migration_name for faster lookups
        CREATE INDEX IF NOT EXISTS idx_migrations_log_name ON migrations_log(migration_name);

        COMMENT ON TABLE migrations_log IS 'Tracks which database migrations have been applied';
        """

        try:
            # Execute using Supabase's RPC or direct SQL
            # Note: Supabase doesn't have direct SQL execution in client library
            # We need to use the REST API or create a stored procedure
            # For now, we'll use a workaround by querying the table to see if it exists

            # Try to query the migrations_log table
            result = self.supabase.table("migrations_log").select("migration_name").limit(1).execute()
            # If we get here, table exists
            return

        except Exception as e:
            # Table doesn't exist, need to create it
            print("📋 migrations_log table not found. Please create it manually or ensure it exists.")
            print("\nRun this SQL in Supabase SQL Editor:")
            print("=" * 80)
            print(create_table_sql)
            print("=" * 80)
            print("\nOr the migration runner will attempt to create it via the first migration.\n")

    def get_applied_migrations(self) -> List[str]:
        """Get list of migrations that have already been applied."""
        return self._get_applied_migrations_direct()

    def get_migration_files(self) -> List[Path]:
        """Get all migration SQL files in order."""
        if not self.migrations_dir.exists():
            print(f"❌ Error: Migrations directory not found: {self.migrations_dir}")
            sys.exit(1)

        # Get all .sql files and sort them by name
        sql_files = sorted(self.migrations_dir.glob("*.sql"))

        # Validate naming convention (###_name.sql)
        for sql_file in sql_files:
            if not re.match(r'^\d{3}_.*\.sql$', sql_file.name):
                print(f"⚠ Warning: Migration file doesn't follow naming convention: {sql_file.name}")
                print("   Expected format: ###_description.sql (e.g., 001_initial_schema.sql)")

        return sql_files

    def read_migration_file(self, file_path: Path) -> str:
        """Read SQL from migration file."""
        with open(file_path, 'r') as f:
            return f.read()

    def _get_db_connection(self):
        """Get a PostgreSQL database connection."""
        if SUPABASE_DB_URL:
            conn_string = SUPABASE_DB_URL
        else:
            db_password = os.getenv("SUPABASE_DB_PASSWORD")
            if not db_password:
                raise ValueError(
                    "SUPABASE_DB_URL or SUPABASE_DB_PASSWORD must be set in .env\n"
                    "Get connection string from: Supabase Dashboard > Project Settings > Database > Connection String"
                )
            parsed = urlparse(SUPABASE_URL)
            project_ref = parsed.hostname.split('.')[0]
            conn_string = f"postgresql://postgres.{project_ref}:{db_password}@aws-0-us-east-1.pooler.supabase.com:6543/postgres"

        return psycopg2.connect(conn_string)

    def _execute_sql(self, sql: str):
        """Execute SQL directly against the PostgreSQL database."""
        conn = self._get_db_connection()
        conn.autocommit = True

        try:
            with conn.cursor() as cur:
                cur.execute(sql)
        finally:
            conn.close()

    def _get_applied_migrations_direct(self) -> List[str]:
        """Get applied migrations using direct PostgreSQL connection."""
        try:
            conn = self._get_db_connection()
            try:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT migration_name
                        FROM migrations_log
                        WHERE status = 'completed'
                        ORDER BY applied_at
                    """)
                    return [row[0] for row in cur.fetchall()]
            finally:
                conn.close()
        except psycopg2.errors.UndefinedTable:
            return []
        except Exception as e:
            print(f"⚠ Warning: Could not read migrations_log: {e}")
            return []

    def _record_migration_direct(self, migration_name: str, execution_time_ms: int, status: str = "completed", error_message: str = None):
        """Record migration status using direct PostgreSQL connection."""
        conn = self._get_db_connection()
        conn.autocommit = True

        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO migrations_log (migration_name, execution_time_ms, status, error_message)
                    VALUES (%s, %s, %s, %s)
                """, (migration_name, execution_time_ms, status, error_message))
        finally:
            conn.close()

    def apply_migration(self, migration_file: Path) -> bool:
        """Apply a single migration file."""
        migration_name = migration_file.name
        print(f"\n📦 Applying migration: {migration_name}")

        start_time = datetime.now()

        try:
            # Read the SQL
            sql_content = self.read_migration_file(migration_file)

            # Display migration info
            lines = sql_content.strip().split('\n')
            # Show first few comment lines if present
            for line in lines[:5]:
                if line.strip().startswith('--'):
                    print(f"   {line.strip()}")

            print(f"\n   📄 File size: {len(sql_content)} characters")
            print(f"   📊 SQL statements: ~{sql_content.count(';')} statements")

            # Execute SQL directly using PostgreSQL connection
            print(f"\n   🔄 Executing SQL...")
            self._execute_sql(sql_content)
            print(f"   ✅ SQL executed successfully")

            # Record the migration as applied
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            self._record_migration_direct(migration_name, int(execution_time), "completed")

            print(f"   ✅ Migration {migration_name} marked as applied")
            return True

        except Exception as e:
            print(f"   ❌ Error applying migration {migration_name}: {e}")

            # Log the failed migration
            try:
                execution_time = (datetime.now() - start_time).total_seconds() * 1000
                self._record_migration_direct(migration_name, int(execution_time), "failed", str(e))
            except:
                pass

            return False

    def run_migrations(self):
        """Run all pending migrations."""
        print("=" * 80)
        print("DATABASE MIGRATION RUNNER")
        print("=" * 80)
        print(f"Migrations directory: {self.migrations_dir}")
        print(f"Supabase URL: {SUPABASE_URL}")
        print()

        # Get applied migrations
        applied_migrations = self.get_applied_migrations()
        print(f"✅ Found {len(applied_migrations)} applied migration(s)")

        # Get all migration files
        migration_files = self.get_migration_files()
        print(f"📁 Found {len(migration_files)} migration file(s)")
        print()

        if not migration_files:
            print("⚠ No migration files found")
            return

        # Determine pending migrations
        pending_migrations = [
            f for f in migration_files
            if f.name not in applied_migrations
        ]

        if not pending_migrations:
            print("✅ All migrations are up to date!")
            print()
            self.show_status()
            return

        print(f"📋 {len(pending_migrations)} pending migration(s) to apply:")
        for mig in pending_migrations:
            print(f"   • {mig.name}")
        print()

        # Apply each pending migration
        successful = 0
        failed = 0

        for migration_file in pending_migrations:
            if self.apply_migration(migration_file):
                successful += 1
            else:
                failed += 1
                print(f"\n⚠️  Migration failed. Stopping here.")
                break

        # Summary
        print()
        print("=" * 80)
        print("MIGRATION SUMMARY")
        print("=" * 80)
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        print(f"📋 Total applied: {len(applied_migrations) + successful}")
        print()

    def show_status(self):
        """Show current migration status."""
        print("=" * 80)
        print("MIGRATION STATUS")
        print("=" * 80)

        applied_migrations = self.get_applied_migrations()
        migration_files = self.get_migration_files()

        print(f"\n📊 Total migrations: {len(migration_files)}")
        print(f"✅ Applied: {len(applied_migrations)}")
        print(f"📋 Pending: {len(migration_files) - len(applied_migrations)}")
        print()

        # Show all migrations with status
        print("Migration Files:")
        print("-" * 80)

        for mig_file in migration_files:
            status = "✅ Applied" if mig_file.name in applied_migrations else "⏳ Pending"
            print(f"{status:12} {mig_file.name}")

        print()

        # Show applied migrations with dates
        try:
            conn = self._get_db_connection()
            try:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT migration_name, applied_at, status, execution_time_ms
                        FROM migrations_log
                        ORDER BY applied_at
                    """)
                    rows = cur.fetchall()

                    if rows:
                        print("\nApplied Migrations (with dates):")
                        print("-" * 80)
                        for row in rows:
                            migration_name = row[0]
                            applied_at = str(row[1])
                            status = row[2]
                            exec_time = row[3] or 0

                            status_icon = "✅" if status == "completed" else "❌"
                            print(f"{status_icon} {migration_name:40} {applied_at[:19]} ({exec_time}ms)")
            finally:
                conn.close()

        except Exception as e:
            print(f"⚠ Could not fetch migration history: {e}")

        print()


def main():
    """Main entry point."""
    runner = MigrationRunner()

    if "--status" in sys.argv:
        runner.show_status()
    elif "--help" in sys.argv or "-h" in sys.argv:
        print(__doc__)
    else:
        runner.run_migrations()


if __name__ == "__main__":
    main()
