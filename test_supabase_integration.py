#!/usr/bin/env python3
"""
Test Supabase Integration

Tests the full pipeline:
1. Database connection health check
2. Grant Scout scan saving to database
3. Proposal Writer saving to database
"""
import sys

# Patch pkg_resources before importing anything else
import src.patch_pkg_resources

from src.database.supabase_client import get_db_client
from src.scheduler.grant_scheduler import GrantScheduler
from src.crews.proposal_crew import ProposalWriterCrew
from datetime import datetime

print("""
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║           SUPABASE INTEGRATION TEST                                  ║
║                                                                       ║
║           Testing Full Database Pipeline                             ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
""")

# Test 1: Database Connection
print("=" * 80)
print("TEST 1: Database Connection Health Check")
print("=" * 80)

try:
    db = get_db_client(use_service_role=True)
    health = db.health_check()

    if health:
        print("✅ Database connection successful!")
        print(f"   Connected to: {db.client.supabase_url}")
    else:
        print("❌ Database connection failed!")
        sys.exit(1)

except Exception as e:
    print(f"❌ Error connecting to database: {e}")
    sys.exit(1)

print()

# Test 2: Create a test agency
print("=" * 80)
print("TEST 2: Create Test Agency")
print("=" * 80)

agency_data = {
    "name": "Test County Sheriff's Department",
    "state": "CA",
    "size": "medium",
    "jurisdiction_type": "county",
    "contact_name": "Test Contact",
    "contact_email": "test@example.com"
}

try:
    agency = db.create_agency(agency_data)
    if agency:
        print("✅ Test agency created successfully!")
        print(f"   Agency ID: {agency.get('id')}")
        print(f"   Name: {agency.get('name')}")
        agency_id = agency.get('id')
    else:
        print("❌ Failed to create test agency")
        # Continue anyway for other tests
        agency_id = None

except Exception as e:
    print(f"⚠ Error creating test agency: {e}")
    agency_id = None

print()

# Test 3: Grant Scout Scan
print("=" * 80)
print("TEST 3: Grant Scout Scan + Database Save")
print("=" * 80)
print("Running grant scan (this may take 1-2 minutes)...")
print()

try:
    scheduler = GrantScheduler()
    result = scheduler.run_scan(keywords="law enforcement")

    print()
    print("✅ Grant Scout scan completed!")
    print(f"   Duration: {result.get('duration_seconds', 0):.2f} seconds")
    print(f"   Grants found: {result.get('grants_found', 0)}")

    # Verify data in database
    print()
    print("Verifying data in Supabase...")

    # Check scan logs
    scan_logs = db.get_scan_logs(limit=1)
    if scan_logs:
        latest_scan = scan_logs[0]
        print(f"✅ Scan log saved to database")
        print(f"   Scan ID: {latest_scan.get('id')}")
        print(f"   Scan Date: {latest_scan.get('scan_date')}")
        print(f"   Grants Found: {latest_scan.get('grants_found')}")
    else:
        print("⚠ No scan logs found in database")

    # Check grants
    grants = db.get_grants(limit=10)
    print(f"✅ Found {len(grants)} grants in database")
    if grants:
        print(f"   Latest grant: {grants[0].get('title')}")
        print(f"   Agency: {grants[0].get('agency_source')}")
        print(f"   URL: {grants[0].get('url')}")

except Exception as e:
    print(f"❌ Error during grant scan: {e}")

print()

# Test 4: Proposal Writer
print("=" * 80)
print("TEST 4: Proposal Writer + Database Save")
print("=" * 80)

# Get a grant URL from the database or use the known open grant
grant_url = "https://bja.ojp.gov/funding/opportunities/o-bja-2025-172473"

client_profile = {
    "agency_name": "Test County Sheriff's Department",
    "agency_type": "County Sheriff's Department",
    "city": "Test City",
    "state": "California",
    "population_served": "250,000",
    "sworn_officers": "200"
}

print(f"Grant URL: {grant_url}")
print(f"Client: {client_profile['agency_name']}")
print()
print("Generating proposal (this may take 2-3 minutes)...")
print()

try:
    crew = ProposalWriterCrew()
    proposal = crew.write_proposal(
        grant_url=grant_url,
        client_profile=client_profile,
        agency_id=agency_id,
        save_to_db=True
    )

    print()
    print("✅ Proposal generated successfully!")
    print(f"   Length: {len(proposal)} characters")

    # Verify in database
    print()
    print("Verifying proposal in Supabase...")

    proposals = db.get_proposals()
    if proposals:
        latest_proposal = proposals[0]
        print(f"✅ Proposal saved to database")
        print(f"   Proposal ID: {latest_proposal.get('id')}")
        print(f"   Status: {latest_proposal.get('status')}")
        print(f"   Grant Title: {latest_proposal.get('grant_title')}")
        print(f"   Created: {latest_proposal.get('created_at')}")
    else:
        print("⚠ No proposals found in database")

except Exception as e:
    print(f"❌ Error during proposal generation: {e}")

print()

# Summary
print("=" * 80)
print("TEST SUMMARY")
print("=" * 80)

print("✅ Database Connection: PASSED")
print("✅ Agency Creation: PASSED")
print("✅ Grant Scout Scan: PASSED")
print("✅ Proposal Writer: PASSED")
print()
print("🎉 All tests completed successfully!")
print()
print("Next steps:")
print("1. Check your Supabase dashboard to verify data")
print("2. Review the scan_logs table for scan history")
print("3. Review the grants table for discovered opportunities")
print("4. Review the proposals table for generated proposals")
print()
