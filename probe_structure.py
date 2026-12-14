# -*- coding: utf-8 -*-
"""Inspect homepage_raw.html to map the weekly schedule DOM structure."""
import re
from bs4 import BeautifulSoup

with open("homepage_raw.html", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "lxml")

# 1. Day buttons in the date selector
days = re.findall(r'data-switch-day="([0-9-]+)"', html)
print("day buttons:", sorted(set(days)))

# 2. Locate the Schedule section
sched = soup.find("section", id="Schedule")
print("Schedule section found:", sched is not None)

# 3. Look for containers that group items per day
if sched:
    # find all elements with data attributes that might indicate date
    divs = sched.find_all(attrs={"data-date": True})
    print("data-date containers:", len(divs))
    for d in divs[:3]:
        print("  data-date =", d.get("data-date"))

    # check structure: WeeklySchedule > ?
    ws = sched.find("div", class_="WeeklySchedule")
    if ws:
        print("WeeklySchedule children:", [c.name + "." + " ".join(c.get("class", [])[:2]) for c in ws.find_all("div", recursive=False)][:10])
        # look at direct structure
        inner = ws.find_all("div", class_=re.compile("SwitchDay|day|content", re.I))
        print("day-ish containers:", len(inner))

# 4. How many ScheduleListItem total, and their parent structure
items = soup.find_all("a", class_="ScheduleListItem")
print("total ScheduleListItem anchors:", len(items))
if items:
    # walk up to find the per-day wrapper
    node = items[0]
    for i in range(8):
        parent = node.parent
        cls = parent.get("class") if parent else None
        attrs = {k: v for k, v in (parent.attrs.items() if parent else []) if k.startswith("data-") or k == "id"}
        print("up", i, parent.name, cls, attrs)
        node = parent