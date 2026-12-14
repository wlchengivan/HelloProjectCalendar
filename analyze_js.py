# -*- coding: utf-8 -*-
"""Analyze Schedule.ByPEjCZt.js to find API endpoints or data sources."""
import re

with open("schedule_js.txt", encoding="utf-8") as f:
    txt = f.read()

# Look for fetch calls
fetches = re.findall(r'fetch\(["\']([^"\']+)["\']', txt)
print("fetch() calls:")
for f in fetches[:10]:
    print(" ", f)

# Look for URL patterns
urls = re.findall(r'["\'](/[^"\']*\.(?:json|php|ashx|aspx)[^"\']*)["\']', txt)
print("\nURL patterns:")
for u in urls[:10]:
    print(" ", u)

# Look for XHR/ajax
xhr = re.findall(r'(?:open|get|post)\(["\']([A-Z]+)["\'],\s*["\']([^"\']+)["\']', txt, re.IGNORECASE)
print("\nAJAX calls:")
for method, url in xhr[:10]:
    print(f"  {method} {url}")

# Look for schedule-related strings
print("\n'schedule' mentions:")
for m in re.finditer(r'["\'][^"\']*schedule[^"\']*["\']', txt, re.IGNORECASE):
    print(" ", m.group(0))