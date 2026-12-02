#!/usr/bin/env python3
"""Validate a day's brief JSON and publish it.

Usage: python3 scripts/publish.py data/YYYY-MM-DD.json

On success: copies it to data/latest.json and adds the date to data/index.json.
On failure: prints every problem and exits 1 so the agent fixes the file and retries.
"""
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_news import outlet_leans  # noqa: E402
DATA = ROOT / "data"
SECTION_IDS = {"tech", "finance", "politics", "canada", "world", "science"}

# Words that usually signal judgement rather than fact. Hits are errors unless
# they appear inside a direct quote ("...").
LOADED = [
    "shocking", "stunning", "slammed", "slams", "blasted", "blasts", "destroyed",
    "eviscerated", "outrageous", "disastrous", "catastrophic", "radical", "extremist",
    "far-left", "far-right", "controversial", "embattled", "brazen", "chaos", "chaotic",
    "historic", "unprecedented", "massive", "huge", "devastating", "alarming",
    "landmark", "bombshell", "explosive", "scathing", "furious", "baseless", "debunked",
    "clearly", "obviously", "of course", "unfortunately", "fortunately", "sadly",
    "experts warn", "critics say", "many believe", "some say",
]
OPINION_URL = re.compile(r"/(opinion|opinions|commentary|editorial|editorials|op-ed|oped|analysis|perspective|blogs?)/", re.I)


def check(b, path):
    errs = []
    date = b.get("date", "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        errs.append("date must be YYYY-MM-DD")
    elif path.stem != date:
        errs.append(f"file name {path.name} does not match date {date}")
    if not b.get("generated_at"):
        errs.append("generated_at missing (ISO 8601 with timezone)")

    top = b.get("top") or []
    if not 3 <= len(top) <= 6:
        errs.append(f"top must have 3-6 items (has {len(top)})")
    for i, t in enumerate(top):
        if not t.get("text"):
            errs.append(f"top[{i}].text empty")
        elif len(t["text"].split()) > 18:
            errs.append(f"top[{i}].text over 18 words: shorten it")
        if t.get("section") not in SECTION_IDS:
            errs.append(f"top[{i}].section must be one of {sorted(SECTION_IDS)}")

    cal = b.get("calendar") or []
    if len(cal) > 8:
        errs.append("calendar: at most 8 entries")
    for i, c in enumerate(cal):
        if not c.get("what"):
            errs.append(f"calendar[{i}].what empty")
        srcs = c.get("sources") or []
        if not srcs or any(urlparse(x.get("url", "")).scheme not in ("http", "https") for x in srcs):
            errs.append(f"calendar[{i}]: needs at least 1 source with a real URL")

    sections = b.get("sections") or []
    ids = [s.get("id") for s in sections]
    for sid in SECTION_IDS - set(ids):
        errs.append(f"missing section '{sid}'")
    for s in sections:
        items = s.get("items") or []
        if not 1 <= len(items) <= 6:
            errs.append(f"section {s.get('id')}: needs 1-6 items (has {len(items)})")
        for j, it in enumerate(items):
            where = f"{s.get('id')}[{j}]"
            hl = it.get("headline", "")
            if not hl:
                errs.append(f"{where}: headline empty")
            elif len(hl.split()) > 10:
                errs.append(f"{where}: headline over 10 words")
            pts = it.get("bullets") or []
            if not 2 <= len(pts) <= 3:
                errs.append(f"{where}: needs 2-3 bullets (has {len(pts)})")
            for k, pt in enumerate(pts):
                n = len(str(pt).split())
                if n > 18:
                    errs.append(f"{where}: bullet {k + 1} has {n} words (max 18), split or shorten")
            for k in ("why", "disputed"):
                if it.get(k) and len(it[k].split()) > 25:
                    errs.append(f"{where}: '{k}' over 25 words")
            srcs = it.get("sources") or []
            outlets = {(x.get("name") or "").strip().lower() for x in srcs}
            if len(outlets) < 2:
                errs.append(f"{where}: needs at least 2 different outlets")
            for x in srcs:
                u = x.get("url", "")
                if urlparse(u).scheme not in ("http", "https"):
                    errs.append(f"{where}: bad url {u!r}")
                elif OPINION_URL.search(u):
                    errs.append(f"{where}: looks like an opinion/analysis URL: {u}")
            text = " ".join([str(it.get(k, "")) for k in ("headline", "why", "disputed")] + [str(x) for x in pts])
            unquoted = re.sub(r"[\"“][^\"”]*[\"”]", "", text).lower()
            for w in LOADED:
                if re.search(r"\b" + re.escape(w) + r"\b", unquoted):
                    errs.append(f"{where}: loaded word '{w}' (rephrase neutrally or quote the speaker)")
    return errs


def add_coverage(b):
    """Derive each story's left/center/right coverage from the outlets it cites."""
    leans = outlet_leans()
    for s in b["sections"]:
        for it in s["items"]:
            outlets = {}
            for x in it["sources"]:
                name = (x.get("name") or "").strip()
                outlets.setdefault(name.lower(), leans.get(name.lower(), "-"))
            cov = {"left": 0, "center": 0, "right": 0, "unrated": 0}
            for lean in outlets.values():
                cov[lean if lean in cov else "unrated"] += 1
            it["coverage"] = cov
            it["outlet_count"] = max(len(outlets), int(it.get("outlet_count") or 0))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = Path(sys.argv[1]).resolve()
    try:
        b = json.loads(path.read_text())
    except Exception as e:
        print(f"INVALID JSON: {e}")
        sys.exit(1)
    errs = check(b, path)
    if errs:
        print("NOT PUBLISHED. Fix these and run again:")
        for e in errs:
            print(" -", e)
        sys.exit(1)

    add_coverage(b)
    path.write_text(json.dumps(b, indent=1, ensure_ascii=False) + "\n")
    shutil.copyfile(path, DATA / "latest.json")
    idx_path = DATA / "index.json"
    idx = json.loads(idx_path.read_text()) if idx_path.exists() else {"dates": []}
    dates = set(idx.get("dates", [])) | {b["date"]}
    idx["dates"] = sorted(dates, reverse=True)
    idx_path.write_text(json.dumps(idx, indent=2) + "\n")
    n = sum(len(s["items"]) for s in b["sections"])
    print(f"PUBLISHED {b['date']}: {n} stories, {len(b.get('calendar') or [])} calendar items")


if __name__ == "__main__":
    main()
