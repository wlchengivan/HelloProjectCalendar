# -*- coding: utf-8 -*-
"""Find import sources in Schedule.ByPEjCZt.js"""
import re

with open("schedule_js.txt", encoding="utf-8") as f:
    txt = f.read()

# Find all import statements
imports = re.findall(r'from\s+["\']([^"\']+)["\']', txt)
print("Import sources:")
for imp in imports:
    print(f"  {imp}")

# Look for relative paths
relative = [i for i in imports if i.startswith('./') or i.startswith('../')]
print("\nRelative imports:")
for r in relative:
    print(f"  {r}")