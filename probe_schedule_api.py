# -*- coding: utf-8 -*-
"""Look for JSON/API endpoints in schedule_raw.html"""
import re

with open("schedule_raw.html", encoding="utf-8") as f:
    html = f.read()

# Look for JSON links or API endpoints
print("Looking for schedule JSON/API patterns...")

# Check for fetch/XHR URLs
patterns = [
    r'fetch\(["\']([^"\']*schedule[^"\']*)["\']',
    r'\.json["\']',
    r'/api/[^"\']*schedule[^"\']*',
    r'href="([^"]*\.json)"',
    r'data-url="([^"]*schedule[^"]*)"',
]

for pat in patterns:
    matches = re.findall(pat, html, re.IGNORECASE)
    if matches:
        print(f"\nPattern {pat}:")
        for m in matches[:3]:
            print(f"  {m}")

# Look for <script> tags with schedule data
script_blocks = re.findall(r'<script[^>]*>(.*?)</script>', html, re.DOTALL)
print(f"\nTotal script blocks: {len(script_blocks)}")

for i, block in enumerate(script_blocks):
    if 'schedule' in block.lower() or 'ScheduleListItem' in block:
        print(f"\nScript block {i} (first 500 chars):")
        print(block[:500])
        break