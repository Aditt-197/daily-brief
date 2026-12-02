#!/usr/bin/env python3
"""Pull fresh articles from the RSS feeds in feeds.txt.

Used by gather.py; can also run alone:
  python3 scripts/fetch_news.py [--hours 26] > /tmp/news.json

Standard library only.
"""
import argparse
import concurrent.futures as cf
import html
import json
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; DailyBriefBot/1.0; +https://github.com/Aditt-197/daily-brief)"
OPINION = re.compile(r"/(opinion|opinions|commentary|editorial|editorials|op-ed|oped|analysis|perspective|columnists?|letters)/", re.I)
LEANS = {"left", "center", "right", "-"}


def load_feeds():
    """Return list of (outlet, lean, section, url)."""
    feeds = []
    for line in (ROOT / "feeds.txt").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 4 and parts[1] in LEANS:
            feeds.append(tuple(parts))
    return feeds


def outlet_leans():
    """Map lowercase outlet name -> lean."""
    return {o.lower(): lean for o, lean, _, _ in load_feeds()}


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


def clean(s, n=160):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:n] + ("…" if len(s) > n else "")


def local(tag):
    return tag.rsplit("}", 1)[-1]


def fetch(feed):
    outlet, lean, section, url = feed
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
            elif c.text and c.text.strip():
                f.setdefault(name, c.text)
        date = parse_date(f.get("pubDate") or f.get("published") or f.get("updated") or f.get("date"))
        link = (f.get("link") or "").strip()
        title = clean(f.get("title"), 220)
        if not title or not link or OPINION.search(link):
            continue
        items.append({
            "outlet": outlet, "lean": lean, "section": section, "title": title, "link": link,
            "date": date, "summary": clean(f.get("description") or f.get("summary") or f.get("encoded")),
        })
    return items


def fetch_all(hours=26):
    """Return (fresh_articles, ok_outlets, failed_messages). Articles newest first, deduped by link."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    items, ok, failed = [], set(), []
    with cf.ThreadPoolExecutor(16) as ex:
        futs = {ex.submit(fetch, f): f for f in load_feeds()}
        for fut in cf.as_completed(futs):
            f = futs[fut]
            try:
                items.extend(fut.result())
                ok.add(f[0])
            except Exception as e:
                failed.append(f"{f[0]} ({f[3]}): {type(e).__name__}: {str(e)[:80]}")
    seen, fresh = set(), []
    for it in sorted(items, key=lambda x: x["date"] or cutoff, reverse=True):
        if it["date"] is None or it["date"] < cutoff:
            continue
        # same article often appears in several feeds with different tracking params
        u = urllib.parse.urlsplit(it["link"])
        it["link"] = urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, "", ""))
        keys = (it["link"], (it["outlet"], it["title"].lower()))
        if keys[0] in seen or keys[1] in seen:
            continue
        seen.update(keys)
        fresh.append(it)
    return fresh, ok, sorted(failed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=26)
    a = ap.parse_args()
    fresh, ok, failed = fetch_all(a.hours)
    for x in fresh:
        x["date"] = x["date"].isoformat()
    json.dump({"articles": fresh, "outlets_ok": sorted(ok), "failed": failed}, sys.stdout, indent=1)
    return 0 if fresh else 1


if __name__ == "__main__":
    sys.exit(main())
