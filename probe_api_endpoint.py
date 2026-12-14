# -*- coding: utf-8 -*-
"""Find baseUrl/versionDir references in Schedule JS."""
import re

with open("schedule_js.txt", encoding="utf-8") as f:
    txt = f.read()

# Look for baseUrl or versionDir assignments
patterns = [
    r'baseUrl["\s:=]+["\']([^"\']+)["\']',
    r'versionDir["\s:=]+["\']([^"\']+)["\']',
    r'["\']([^"\']*\.json)["\']',
]

for pat in patterns:
    matches = re.findall(pat, txt)
    if matches:
        print(f"Pattern: {pat}")
        for m in matches[:5]:
            print(f"  {m}")

# Look for function that loads schedules
print("\n'ue' or 'ke' or 'Fe' function defs:")
for name in ["ue", "ke", "Fe", "Ae"]:
    m = re.search(rf'(?:function|const|let|var)\s+{name}\s*=', txt)
    if m:
        start = m.start()
        print(f"  {name} at {start}: {txt[start:start+200]}")