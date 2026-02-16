#!/usr/bin/env python3
"""Test the updated parser patterns."""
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
    print("Testing UPDATED regex patterns:")
    print("=" * 80)

    # Test title with markdown
    title_match = re.search(r'\*\*(?:OFFICIAL )?TITLE:\*\*\s*(.+?)(?:\n|$)', section, re.MULTILINE)
    print(f"Title: {title_match.group(1) if title_match else 'NOT FOUND'}")

    # Test agency with markdown
    agency_match = re.search(r'\*\*FUNDING AGENCY:\*\*\s*\n(?:-\s*)?(.+?)(?:\n-|\n\n|\*\*)', section, re.MULTILINE | re.DOTALL)
    if agency_match:
        agency_text = agency_match.group(1).strip().replace('\n- ', ' - ').replace('\n', ' ')
        print(f"Agency: {agency_text}")
    else:
        print("Agency: NOT FOUND")

    # Test deadline with markdown
    deadline_match = re.search(r'\*\*APPLICATION DEADLINE:\*\*\s*\n(?:-\s*)?\*\*(.+?)\*\*', section, re.MULTILINE)
    print(f"Deadline: {deadline_match.group(1) if deadline_match else 'NOT FOUND'}")

    # Test URL
    url_match = re.search(r'(?:\*\*)?(?:APPLICATION )?URL(?:\*\*)?\s*[:\n]\s*(https?://[^\s\n\)]+)', section, re.MULTILINE)
    print(f"URL: {url_match.group(1) if url_match else 'NOT FOUND'}")

    print("\n" + "=" * 80)
    print("Section preview (first 800 chars):")
    print(section[:800])
