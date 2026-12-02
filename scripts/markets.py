#!/usr/bin/env python3
"""Print the markets strip as JSON (paste into the brief's "markets" field).

Usage: python3 scripts/markets.py
Uses Yahoo Finance's public chart endpoint; change is vs previous close.
Tickers that fail are left out (never guessed).
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone
from urllib.parse import quote

TICKERS = [
    ("S&P 500", "^GSPC", "{:,.2f}"),
    ("Nasdaq", "^IXIC", "{:,.2f}"),
    ("Dow", "^DJI", "{:,.2f}"),
    ("TSX", "^GSPTSE", "{:,.2f}"),
    ("US 10Y", "^TNX", "{:.2f}%"),
    ("WTI Oil", "CL=F", "${:,.2f}"),
    ("Gold", "GC=F", "${:,.0f}"),
    ("Bitcoin", "BTC-USD", "${:,.0f}"),
    ("USD/CAD", "CAD=X", "{:.4f}"),
]
UA = "Mozilla/5.0 (compatible; DailyBriefBot/1.0)"


def quote_one(name, sym, fmt):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(sym)}?range=5d&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as r:
        res = json.load(r)["chart"]["result"][0]
    meta = res["meta"]
    price = meta["regularMarketPrice"]
    closes = [c for c in res["indicators"]["quote"][0]["close"] if c is not None]
    prev = closes[-2] if len(closes) >= 2 else meta.get("chartPreviousClose")
    t = datetime.fromtimestamp(meta["regularMarketTime"], tz=timezone.utc)
    return {
        "name": name,
        "value": fmt.format(price),
        "change_pct": round((price - prev) / prev * 100, 2),
        "as_of": t.strftime("%b %-d, %H:%M UTC"),
    }


def main():
    out, failed = [], []
    for name, sym, fmt in TICKERS:
        try:
            out.append(quote_one(name, sym, fmt))
        except Exception as e:
            failed.append(f"{name}: {type(e).__name__}")
    print(json.dumps(out, indent=2))
    if failed:
        print("FAILED (leave these out): " + ", ".join(failed), file=sys.stderr)
    return 0 if out else 1


if __name__ == "__main__":
    sys.exit(main())
