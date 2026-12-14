# -*- coding: utf-8 -*-
"""Sanity checks for calendar_data.js produced by helloproject_schedule.py."""
import collections
import json
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

src = open("calendar_data.js", encoding="utf-8").read()
assert src.startswith("const HP_EVENTS = "), "missing variable prefix"
assert src.rstrip().endswith(";"), "missing trailing semicolon"
data = json.loads(src[src.index("["):src.rindex("]") + 1])

print("count:", len(data))
print("first:", data[0]["date"], data[0]["title"][:40])
print("last: ", data[-1]["date"], data[-1]["title"][:40])
print("months:", dict(collections.Counter(e["date"][:7] for e in data)))
missing_groups = [e for e in data if not e["groups"]]
print("events without groups:", len(missing_groups))
for e in missing_groups[:5]:
    print("  -", e["date"], e["title"][:40])
dates = [e["date"] for e in data]
assert dates == sorted(dates), "not sorted by date"
print("OK: sorted, valid JSON, prefix/suffix correct")