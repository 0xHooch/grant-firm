#!/usr/bin/env python3
"""Quick test of Supabase connection."""
import os
from dotenv import load_dotenv

load_dotenv()

print("Checking environment variables...")
print(f"SUPABASE_URL: {'✅ Set' if os.getenv('SUPABASE_URL') else '❌ Missing'}")
print(f"SUPABASE_ANON_KEY: {'✅ Set' if os.getenv('SUPABASE_ANON_KEY') else '❌ Missing'}")
print(f"SUPABASE_SERVICE_KEY: {'✅ Set' if os.getenv('SUPABASE_SERVICE_KEY') else '❌ Missing'}")
print()

if not all([os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_SERVICE_KEY')]):
    print("❌ Missing required Supabase environment variables")
    print("Please add them to your .env file")
    exit(1)

print("Testing Supabase connection...")
try:
    from src.database.supabase_client import get_db_client

    db = get_db_client(use_service_role=True)
    print(f"✅ Connected to: {db.client.supabase_url}")
    print()
    print("Testing basic query...")

    # Try to query agencies table
    result = db.get_agencies()
    print(f"✅ Successfully queried agencies table")
    print(f"   Found {len(result)} agencies")

    print()
    print("🎉 Database connection successful!")

except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)
