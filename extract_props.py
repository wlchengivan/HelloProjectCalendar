# -*- coding: utf-8 -*-
"""Extract baseUrl and props from schedule_raw.html."""
import re
import html as html_lib
import json

with open("schedule_raw.html", encoding="utf-8") as f:
    raw = f.read()

# Find props attributes
m = re.search(r'props="([^"]+)"', raw)
if m:
    props_encoded = m.group(1)
    # Decode HTML entities
    props_json = html_lib.unescape(props_encoded)
    print("Props (first 500 chars):")
    print(props_json[:500])
    
    # Try to extract versionDir and years
    print("\nversionDir pattern:", re.findall(r'versionDir.*?([0-9]+-[a-zA-Z0-9]+)', props_json))
    print("years pattern:", re.findall(r'"years":\[\[0,"(\d+)"\]', props_json))

# Look for any /upload/ or /data/ paths
uploads = re.findall(r'["\'](/upload/[^"\']+)["\']', raw)
print("\n/upload/ paths:")
for u in uploads[:10]:
    print(f"  {u}")