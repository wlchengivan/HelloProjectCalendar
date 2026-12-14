# -*- coding: utf-8 -*-
"""Find JS module srcs in schedule_raw.html and look for data loading patterns."""
import re

with open("schedule_raw.html", encoding="utf-8") as f:
    html = f.read()

# All module scripts
srcs = re.findall(r'<script[^>]*src="([^"]+)"[^>]*>', html)
print("script srcs:")
for s in srcs:
    print(" ", s)

# Look for custom-elements / astro related
astro = re.findall(r'(/_astro/[^"]+)', html)
print("\n_astro refs:", len(astro))
for a in sorted(set(astro)):
    if "chedule" in a or "alender" in a or "ist" in a:
        print(" ", a)