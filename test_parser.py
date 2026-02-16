#!/usr/bin/env python3
"""Test the grant parser directly."""
import sys
import json
import re
from datetime import datetime

# Read the latest scan log
with open('grant_logs/grant_scan_2026-02-15.json', 'r') as f:
    scan_data = json.load(f)

results_text = scan_data['results_text']

print("Testing grant parser...")
print("=" * 80)
print(f"Results text length: {len(results_text)} characters")
print()

# Test regex patterns
print("Looking for 'GRANT #' markers...")
grant_sections = re.split(r'GRANT #\d+:', results_text, flags=re.IGNORECASE)
print(f"Found {len(grant_sections)} sections (first is empty)")
print()

if len(grant_sections) > 1:
    section = grant_sections[1]
    print("First grant section preview:")
    print(section[:500])
    print()
    print("=" * 80)
    print("Testing field extraction...")
    print()

    # Test title extraction
    title_match = re.search(r'(?:📋 )?GRANT TITLE:?\s*\n(.+?)(?:\n|$)', section, re.MULTILINE)
    print(f"Title match: {title_match.group(1) if title_match else 'NOT FOUND'}")

    # Test agency extraction
    agency_match = re.search(r'(?:🏛️ )?FUNDING AGENCY:?\s*\n(.+?)(?:\n|$)', section, re.MULTILINE)
    print(f"Agency match: {agency_match.group(1) if agency_match else 'NOT FOUND'}")

    # Test deadline extraction
    deadline_match = re.search(r'(?:⏰ )?APPLICATION DEADLINE:?\s*\n?(.+?)(?:\n|⚠️)', section, re.MULTILINE)
    print(f"Deadline match: {deadline_match.group(1) if deadline_match else 'NOT FOUND'}")

    # Test URL extraction
    url_match = re.search(r'(?:🔗 )?APPLICATION URL:?\s*\n?(https?://[^\s\n]+)', section, re.MULTILINE)
    print(f"URL match: {url_match.group(1) if url_match else 'NOT FOUND'}")

else:
    print("❌ No grant sections found!")
    print()
    print("Searching for 'GRANT' in text...")
    if 'GRANT' in results_text:
        # Find where GRANT appears
        idx = results_text.find('GRANT')
        print(f"Found 'GRANT' at position {idx}")
        print("Context around first GRANT:")
        print(results_text[max(0, idx-100):idx+200])
