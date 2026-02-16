#!/usr/bin/env python3
"""Verify grants in Supabase."""
from src.database.supabase_client import get_db_client

db = get_db_client()

print("Querying grants table...")
grants = db.get_grants(limit=10)

print(f"\n✅ Found {len(grants)} grant(s) in database:\n")

for grant in grants:
    print("=" * 80)
    print(f"ID: {grant.get('id')}")
    print(f"Title: {grant.get('title')}")
    print(f"Agency: {grant.get('agency_source')}")
    print(f"Deadline: {grant.get('deadline')}")
    print(f"URL: {grant.get('url')}")
    print(f"Status: {grant.get('status')}")
    print(f"First Seen: {grant.get('first_seen_date')}")
    print(f"Last Verified: {grant.get('last_verified_date')}")
    print()
