# -*- coding: utf-8 -*-
"""Hello! Project schedule scraper.

Discovers the current schedule JSON feed at https://www.helloproject.com/schedule/:
the page embeds an Astro props blob containing a ``versionDir`` token of the form
``<yyMMddHHmm>-<22-char base64url>`` which is used to build feed URLs:

    {base}/{versionDir}/{year}_schedules.json   (base defaults to "https://www.helloproject.com/json")

Each feed is a JSON document: {"type": "schedules", "year": <int>, "items": [...]} where an
item carries: date, title{type,content}, category (e.g. "EVENT", "CONCERT", "TV", "RADIO"...),
tags[] (group names), schedule{label, start, end}, note, link{link, targetBlank},
artistsSearch[]/membersSearch[] (numeric ids), isFc, isUpdate, status, calendar{google, ical}.

Usage:
    python helloproject_schedule.py [--year YYYY] [--category EVENT] [--json] [--verbose]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from typing import Any, Iterable
from urllib.parse import urljoin

import requests

BASE_URL = "https://www.helloproject.com"
SCHEDULE_PAGE_URL = f"{BASE_URL}/schedule/"
DEFAULT_FALLBACK_VERSION_DIR = "2612150030-mnvE1KAbeveCVtcQ"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
REQUEST_TIMEOUT = 30
VERSION_DIR_RE = re.compile(r"\d{10}-[A-Za-z0-9_-]{16,}")

# The Astro props blob on the page serializes strings HTML-escaped:
# versionDir&quot;:&quot;2612150030-mnvE1KAbeveCVtcQ&quot;
PROPS_RE = re.compile(r'versionDir&quot;:&quot;([^&]+)&quot;')


class HelloProjectError(RuntimeError):
    """Raised when the schedule feed cannot be discovered or fetched."""


def fetch_year_feed(session: requests.Session, version_dir: str, year: int) -> dict[str, Any]:
    """Fetch and parse one {year}_schedules.json feed."""
    url = schedule_feed_url(version_dir, year)
    resp = session.get(url, timeout=REQUEST_TIMEOUT * 2)
    resp.raise_for_status()
    data = resp.json()
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise HelloProjectError(f"unexpected feed shape from {url}")
    return data


def iter_feed_items(feeds: Iterable[dict[str, Any]]) -> Iterable[dict[str, Any]]:
    for feed in feeds:
        for item in feed.get("items", []):
            if isinstance(item, dict):
                yield item


def _rich_text(value: Any) -> str:
    """Flatten a title/note node ({type, content} or plain string) to text."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        content = value.get("content")
        if isinstance(content, str):
            return content
    return str(value)


def normalize_item(item: dict[str, Any]) -> dict[str, Any]:
    """Convert a raw feed item into a flat, predictable shape."""
    schedule = item.get("schedule") or {}
    link = item.get("link") or {}
    calendar = item.get("calendar") or {}
    status = item.get("status")
    title = _rich_text(item.get("title"))
    note = _rich_text(item.get("note"))
    return {
        "date": str(item.get("date") or ""),
        "title": title.strip(),
        "category": (item.get("category") or "").strip() or None,
        "groups": [str(t).strip() for t in (item.get("tags") or []) if str(t).strip()],
        "start": schedule.get("start"),
        "end": schedule.get("end"),
        "label": schedule.get("label"),
        "note": note.strip() or None,
        "link": link.get("link") if isinstance(link.get("link"), str) else None,
        "status": status if isinstance(status, str) else None,
        "is_fc": bool(item.get("isFc")),
        "is_update": bool(item.get("isUpdate")),
        "group_ids": [int(g) for g in (item.get("artistsSearch") or []) if isinstance(g, (int, float))],
        "member_ids": [int(m) for m in (item.get("membersSearch") or []) if isinstance(m, (int, float))],
        "google_calendar": calendar.get("google") if isinstance(calendar.get("google"), str) else None,
        "ical": calendar.get("ical") if isinstance(calendar.get("ical"), str) else None,
    }


def filter_items(
    items: Iterable[dict[str, Any]],
    year: int | None = None,
    category: str | None = None,
    today: datetime | None = None,
) -> list[dict[str, Any]]:
    result = []
    for raw in items:
        date_str = str(raw.get("date") or "")
        if year is not None:
            if not date_str.startswith(f"{year}-"):
                continue
        if category is not None and (raw.get("category") or "").upper() != category.upper():
            continue
        if today is not None and date_str and date_str < today.date().isoformat():
            continue
        result.append(raw)
    return result


def render_text_line(item: dict[str, Any]) -> str:
    parts = [item["date"]]
    if item.get("start"):
        t = item["start"]
        if item.get("end") and item["end"] != t:
            t = f"{t}-{item['end']}"
        parts.append(t)
    parts.append(item["title"])
    if item.get("category"):
        parts.append(f"[{item['category']}]")
    if item.get("groups"):
        parts.append("({})".format(", ".join(item["groups"])))
    if item.get("label"):
        parts.append(f"({item['label']})")
    if item.get("link"):
        parts.append(f"<{item['link']}>")
    return " ".join(parts)


def make_session() -> requests.Session:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "ja,en;q=0.8"})
    return session


def discover_version_dir(session: requests.Session) -> tuple[str, str]:
    """Return (versionDir, source) by scraping the schedule page; falls back to cached value."""
    try:
        resp = session.get(SCHEDULE_PAGE_URL, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        page = resp.text
    except requests.RequestException as exc:
        print(f"warning: could not fetch schedule page ({exc}); using fallback versionDir", file=sys.stderr)
        return DEFAULT_FALLBACK_VERSION_DIR, "fallback"

    candidates: list[str] = []
    # Primary: Astro serialized props (HTML-escaped JSON embedded in the page).
    candidates.extend(PROPS_RE.findall(page))
    # Secondary: any literal token matching the known shape.
    candidates.extend(VERSION_DIR_RE.findall(page))
    for cand in candidates:
        if re.fullmatch(VERSION_DIR_RE.pattern, cand):
            return cand, "page"
    print("warning: versionDir not found on page; using fallback value", file=sys.stderr)
    return DEFAULT_FALLBACK_VERSION_DIR, "fallback"


def schedule_feed_url(version_dir: str, year: int, base: str = f"{BASE_URL}/json") -> str:
    return f"{base}/{version_dir}/{year}_schedules.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scrape Hello! Project schedule from helloproject.com")
    parser.add_argument("--year", type=int, help="Only events from this year.")
    parser.add_argument("--category", help="Only events of this category, e.g. EVENT or CONCERT.")
    parser.add_argument("--all", action="store_true", help="Include past events (default: today onward).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit normalized JSON.")
    parser.add_argument("--export", metavar="PATH", help="Write normalized events as calendar_data.js.")
    parser.add_argument("--verbose", action="store_true", help="Print discovery/fetch diagnostics.")
    args = parser.parse_args(argv)

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    session = make_session()
    version_dir, source = discover_version_dir(session)
    if args.verbose:
        print(f"versionDir={version_dir} (source={source})", file=sys.stderr)

    current_year = datetime.now(timezone.utc).year
    candidate_years = sorted({current_year + offset for offset in (-1, 0, 1, 2)})
    feeds: list[dict[str, Any]] = []
    for year in candidate_years:
        if args.year is not None and year != args.year:
            continue
        try:
            feed = fetch_year_feed(session, version_dir, year)
            feeds.append(feed)
            if args.verbose:
                print(f"fetched {year}: {len(feed.get('items', []))} items", file=sys.stderr)
        except requests.HTTPError as exc:
            if args.verbose:
                print(f"skip {year}: {exc}", file=sys.stderr)
        except requests.RequestException as exc:
            if args.verbose:
                print(f"warn {year}: {exc}", file=sys.stderr)

    if not feeds:
        raise HelloProjectError("no schedule feed could be fetched")

    today = None if args.all else datetime.now(timezone.utc)
    normalized = [normalize_item(i) for i in iter_feed_items(feeds)]
    selected = filter_items(normalized, year=args.year, category=args.category, today=today)
    selected.sort(key=lambda r: (r["date"], r.get("start") or ""))

    if args.export:
        js = "const HP_EVENTS = " + json.dumps(selected, ensure_ascii=False) + ";\n"
        with open(args.export, "w", encoding="utf-8") as fh:
            fh.write(js)
        if args.verbose:
            print(f"exported {len(selected)} events to {args.export}", file=sys.stderr)

    if args.as_json:
        print(json.dumps(selected, ensure_ascii=False, indent=2))
    else:
        if args.category:
            print(f"# category filter: {args.category.upper()}")
        if not args.all:
            print(f"# showing events from {today.date().isoformat()} onward")
        for item in selected:
            print(render_text_line(item))
    return 0


if __name__ == "__main__":
    sys.exit(main())