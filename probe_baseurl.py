# -*- coding: utf-8 -*-
"""Download useFilterState bundle and find useVersionedListLoader / baseUrl logic."""
import re
import requests

URL = "https://www.helloproject.com/_astro/useFilterState.DTItE4UB.js"
r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
print("status:", r.status_code, "len:", len(r.text))
open("use_filter_state.txt", "w", encoding="utf-8").write(r.text)
txt = r.text

# Find useVersionedListLoader definition
idx = txt.find("useVersionedListLoader")
print("\nuseVersionedListLoader occurrences:", [m.start() for m in re.finditer("useVersionedListLoader", txt)])

# Show context around the hook definition
for m in re.finditer(r'useVersionedListLoader\s*=', txt):
    s = m.start()
    print("\n--- context ---")
    print(txt[s:s+800])

# Look for baseUrl references
print("\nbaseUrl occurrences:", [m.start() for m in re.finditer("baseUrl", txt)][:20])
for m in list(re.finditer("baseUrl", txt))[:5]:
    s = m.start()
    print("\n--- baseUrl context ---")
    print(txt[max(0, s-200):s+200])