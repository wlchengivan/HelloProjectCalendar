# -*- coding: utf-8 -*-
"""Find how versionDir is consumed (index vs direct) in the Astro bundles."""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

for fname in ("use_filter_state.txt", "schedule_adapter.txt", "schedule_js.txt", "versioned_year_fetch.txt"):
    try:
        txt = open(fname, encoding="utf-8").read()
    except OSError as e:
        print(f"\n=== {fname}: {e} ===")
        continue
    print(f"\n=== {fname} (len {len(txt)}) ===")
    # versionDir consumption
    for m in list(re.finditer(r'versionDir', txt))[:6]:
        s = m.start()
        print("--- versionDir ctx ---")
        print(txt[max(0, s - 150):s + 250].encode("ascii", "replace").decode("ascii"))
    # props destructuring patterns like [0] or .at(
    for pat in (r'versionDir"\s*:\s*\[', r'\[0\]\.versionDir', r'versionDir\)\[0\]', r'\.at\(-1\)'):
        for m in list(re.finditer(pat, txt))[:3]:
            s = m.start()
            print(f"--- {pat} ctx ---")
            print(txt[max(0, s - 200):s + 200].encode("ascii", "replace").decode("ascii"))