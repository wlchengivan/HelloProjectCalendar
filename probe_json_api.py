# -*- coding: utf-8 -*-
"""Test /json/{versionDir}/{year}_schedules.json endpoint for several years."""
import sys
import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
VD = "2612150030-mnvE1KAbeveCVtcQ"
for year in ("2026", "2027", "2028"):
    url = f"https://www.helloproject.com/json/{VD}/{year}_schedules.json"
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        print(f"{year}: {r.status_code}, bytes={len(r.content)}, ctype={r.headers.get('content-type')}")
        if r.status_code == 200:
            with open(f"schedule_{year}.json", "wb") as f:
                f.write(r.content)
            print(f"  saved schedule_{year}.json, head:", r.text[:300].encode("ascii", "replace").decode("ascii"))
    except Exception as e:
        print(f"{year}: ERROR {e}")