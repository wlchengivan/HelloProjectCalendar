# -*- coding: utf-8 -*-
"""Inspect schedule_raw.html to map the full schedule DOM structure."""
import re
from bs4 import BeautifulSoup

with open("schedule_raw.html", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "lxml")

# 1. Check for day containers
days = re.findall(r'data-day="([0-9-]+)"', html)
print("data-day values:", sorted(set(days)))
print("count:", len(days))

# 2. Locate schedule items
items = soup.find_all("a", class_="ScheduleListItem")
print("total ScheduleListItem anchors:", len(items))

# 3. Walk up from first item to understand hierarchy
if items:
    node = items[0]
    for i in range(10):
        parent = node.parent
        cls = parent.get("class") if parent else None
        attrs = {k: v for k, v in (parent.attrs.items() if parent else []) if k.startswith("data-") or k == "id"}
        print("up", i, parent.name, cls, attrs)
        node = parent

# 4. Look at first few items' inner structure
for i, item in enumerate(items[:3]):
    print(f"\n--- Item {i} ---")
    print("href:", item.get("href"))
    title = item.find("h2", class_="ScheduleListItem__title")
    if title:
        print("title:", title.get_text(strip=True))
    meta = item.find("div", class_="ContentMeta")
    if meta:
        cat = meta.find("span", class_="StatusLabel")
        if cat:
            print("category:", cat.get_text(strip=True))
        time_el = meta.find("span", class_="ContentMeta__schedule")
        if time_el:
            print("time:", time_el.get_text(strip=True))
    tags = item.find_all("div", class_="TagList__tag")
    print("tags:", [t.get_text(strip=True) for t in tags])