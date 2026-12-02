#!/usr/bin/env python3
"""Pull fresh headlines from the RSS feeds in feeds.txt.

Usage: python3 scripts/fetch_news.py [--hours 30] > /tmp/news.txt

Prints one block per article published in the last N hours, grouped by
section hint, newest first, plus a report of which feeds failed.
Standard library only.
"""
import argparse
import concurrent.futures as cf
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; DailyBriefBot/1.0; +https://github.com/Aditt-197/daily-brief)"
OPINION = re.compile(r"/(opinion|opinions|commentary|editorial|editorials|op-ed|oped|analysis|perspective|columnists?)/", re.I)


def load_feeds():
    feeds = []
    for line in (ROOT / "feeds.txt").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 3:
            feeds.append(parts)
    return feeds


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d


def clean(s, n=140):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:n] + ("…" if len(s) > n else "")


def local(tag):
    return tag.rsplit("}", 1)[-1]


def fetch(feed):
    outlet, section, url = feed
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/xml, */*"})
    with urllib.request.urlopen(req, timeout=15) as r:
        root = ET.fromstring(r.read())
    items = []
    for el in root.iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        f = {}
        for c in el:
            name = local(c.tag)
            if name == "link" and c.get("href"):
                f.setdefault("link", c.get("href"))
            elif c.text:
                f.setdefault(name, c.text)
        date = parse_date(f.get("pubDate") or f.get("published") or f.get("updated") or f.get("date"))
        link = (f.get("link") or "").strip()
        title = clean(f.get("title"), 200)
        if not title or not link or OPINION.search(link):
            continue
        items.append({
            "outlet": outlet, "section": section, "title": title, "link": link, "date": date,
            "summary": clean(f.get("description") or f.get("summary") or f.get("encoded")),
        })
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=26)
    a = ap.parse_args()
    cutoff = datetime.now(timezone.utc) - timedelta(hours=a.hours)
    feeds = load_feeds()
    items, ok, failed = [], set(), []
    with cf.ThreadPoolExecutor(12) as ex:
        futs = {ex.submit(fetch, f): f for f in feeds}
        for fut in cf.as_completed(futs):
            f = futs[fut]
            try:
                got = fut.result()
                ok.add(f[0])
                items.extend(got)
            except Exception as e:
                failed.append(f"{f[0]} ({f[2]}): {type(e).__name__}: {str(e)[:80]}")

    seen, fresh = set(), []
    for it in items:
        if it["date"] is None or it["date"] < cutoff or it["link"] in seen:
            continue
        seen.add(it["link"])
        fresh.append(it)
    fresh.sort(key=lambda x: x["date"], reverse=True)

    print(f"# Fresh headlines (last {a.hours:g}h) generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
    print(f"# {len(fresh)} articles from {len(ok)} outlets; {len(failed)} feeds failed\n")
    for sec in ["top", "politics", "world", "finance", "tech", "science"]:
        group = [x for x in fresh if x["section"] == sec]
        if not group:
            continue
        print(f"## {sec} ({len(group)})")
        for x in group:
            print(f"- [{x['outlet']}] {x['title']}")
            print(f"  {x['date']:%Y-%m-%d %H:%M}Z  {x['link']}")
            if x["summary"]:
                print(f"  {x['summary']}")
        print()
    if failed:
        print("## Feeds that failed")
        for f in sorted(failed):
            print(f"- {f}")
    return 0 if fresh else 1


if __name__ == "__main__":
    sys.exit(main())
