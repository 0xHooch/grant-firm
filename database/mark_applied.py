#!/usr/bin/env python3
"""
Mark a migration as applied without running it.

Use this when you've manually run a migration in Supabase
and need to record it in the migrations_log table.

Usage:
    python database/mark_applied.py 001_initial_schema.sql
"""
import os
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
    print("❌ Error: SUPABASE_URL and SUPABASE_SERVICE_KEY must be set")
    sys.exit(1)

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)


def mark_applied(migration_name: str):
    """Mark a migration as applied in the migrations_log table."""
    try:
        # Insert migration record
        supabase.table("migrations_log").insert({
            "migration_name": migration_name,
            "status": "completed",
            "applied_at": datetime.now().isoformat(),
            "execution_time_ms": 0
        }).execute()

        print(f"✅ Marked {migration_name} as applied")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python database/mark_applied.py <migration_file.sql>")
        print("\nExample:")
        print("  python database/mark_applied.py 001_initial_schema.sql")
        sys.exit(1)

    migration_name = sys.argv[1]

    # Ensure it ends with .sql
    if not migration_name.endswith('.sql'):
        migration_name += '.sql'

    print(f"Marking {migration_name} as applied...")
    mark_applied(migration_name)
