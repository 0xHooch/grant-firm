#!/usr/bin/env python3
"""Test the final parser patterns."""
import sys
import json
import re
from datetime import datetime

# Read the latest scan log
with open('grant_logs/grant_scan_2026-02-15.json', 'r') as f:
    scan_data = json.load(f)

results_text = scan_data['results_text']

# Split by GRANT # markers
grant_sections = re.split(r'GRANT #\d+:', results_text, flags=re.IGNORECASE)
print(f"Found {len(grant_sections)-1} grant sections\n")

if len(grant_sections) > 1:
    section = grant_sections[1]
    print("Testing FINAL regex patterns:")
    print("=" * 80)

    # Test title - first line
    title_line = section.strip().split('\n')[0].strip()
    print(f"Title: {title_line}")

    # Test agency
    agency_match = re.search(r'\*\*Funding Agency:\*\*\s*\n-\s*(.+?)(?:\n\n|\n\*\*)', section, re.MULTILINE | re.DOTALL)
    print(f"Agency: {agency_match.group(1).strip() if agency_match else 'NOT FOUND'}")

    # Test deadline
    deadline_match = re.search(r'\*\*Application Deadline:\*\*\s*\n-\s*\*\*(.+?)\*\*', section, re.MULTILINE)
    print(f"Deadline: {deadline_match.group(1) if deadline_match else 'NOT FOUND'}")

    # Test URL
    url_match = re.search(r'\*\*Application URL:\*\*\s*\n-?\s*(https?://[^\s\n]+)', section, re.MULTILINE)
    print(f"URL: {url_match.group(1) if url_match else 'NOT FOUND'}")

    print()
    if title_line and url_match:
        print("✅ ALL REQUIRED FIELDS FOUND - Grant would be saved!")
    else:
        print("❌ Missing required fields")
