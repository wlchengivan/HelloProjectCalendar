# -*- coding: utf-8 -*-
"""Parse the #Schedule section in homepage_raw.html: structure + items."""
import re

html = open("homepage_raw.html", encoding="utf-8").read()

# 1) Locate the Schedule section
idx = html.find('id="Schedule"')
print("id=Schedule at:", idx)
if idx == -1:
    idx = html.find("Schedule")
    print("fallback 'Schedule' at:", idx)

# 2) data-switch-day values
days = re.findall(r'data-switch-day="([^"]*)"', html)
print("\ndata-switch-day count:", len(days))
print("sample:", days[:15])

# 3) data-group-id values
groups = re.findall(r'data-group-id="([^"]*)"', html)
print("\ndata-group-id count:", len(groups))
print("sample:", groups[:15])

# 4) ScheduleListItem anchors
items = re.findall(r'ScheduleListItem[^>]*', html)
print("\nScheduleListItem occurrences:", len(items))
print("sample:", items[:5])

# 5) hrefs near ScheduleListItem
anchors = re.findall(r'<a[^>]+class="[^"]*ScheduleListItem[^"]*"[^>]*href="([^"]+)"', html)
print("\nScheduleListItem anchor hrefs:", len(anchors), anchors[:10])

# 6) Look at one full chunk around first ScheduleListItem for field classes
m = re.search(r'ScheduleListItem', html)
if m:
    s = m.start()
    print("\n--- chunk around first ScheduleListItem ---")
    print(html[s-500:s+2500])