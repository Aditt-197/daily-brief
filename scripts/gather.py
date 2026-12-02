#!/usr/bin/env python3
"""Fetch fresh articles from all feeds and group them into events.

Usage: python3 scripts/gather.py > /tmp/events.txt

Output: events covered by 2+ different outlets, ranked by how many outlets
covered them, each with its articles (outlet, lean, time, link). Then a list
of single-outlet headlines (candidates that still need a second source).

Clustering is TF-IDF cosine similarity on title + snippet, greedy against
each cluster's centroid. It's a heuristic: occasionally two related stories
merge or one story splits. The writer should sanity-check events it uses.
"""
import argparse
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

from fetch_news import fetch_all

STOP = set("""
a about above after again against all also am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers herself him himself
his how i if in into is it its itself just me more most my no nor not now of off on once only or other our ours out over own
same she should so some such than that the their theirs them then there these they this those through to too under until up
very was we were what when where which while who whom why will with would you your yours says said say new news report
reports update updates live latest today week year years day days amid after over could may might first last two three
one us u.s mr ms it's year's people time make makes made get gets take takes back still says told tells according video
watch read here's how what's""".split())
TOKEN = re.compile(r"[a-z0-9][a-z0-9'\-\.]*[a-z0-9]|[a-z0-9]")


def tokens(text):
    out = []
    for t in TOKEN.findall(text.lower()):
        t = t.strip(".'-")
        if len(t) < 3 or t in STOP or t.isdigit() and len(t) < 3:
            continue
        if t.endswith("'s"):
            t = t[:-2]
        if len(t) > 4 and t.endswith("s") and not t.endswith("ss"):
            t = t[:-1]
        out.append(t)
    return out


def vectorize(articles):
    docs = []
    for a in articles:
        # title counts double: it carries the event's key nouns
        docs.append(Counter(tokens(a["title"]) * 2 + tokens(a["summary"])))
    df = Counter()
    for d in docs:
        df.update(d.keys())
    n = len(docs)
    vecs = []
    for d in docs:
        v = {t: (1 + math.log(c)) * math.log((n + 1) / (df[t] + 1)) for t, c in d.items() if df[t] > 0}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({t: x / norm for t, x in v.items()})
    return vecs


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(t, 0.0) for t, x in a.items())


def cluster(articles, threshold):
    vecs = vectorize(articles)
    clusters = []  # each: {"members": [idx], "centroid": dict}
    index = defaultdict(set)  # token -> cluster ids (for speed)
    for i, v in enumerate(vecs):
        cand = set()
        for t in v:
            cand |= index[t]
        best, best_sim = None, threshold
        for cid in cand:
            s = cosine(v, clusters[cid]["centroid"])
            if s > best_sim:
                best, best_sim = cid, s
        if best is None:
            clusters.append({"members": [i], "sum": dict(v)})
            best = len(clusters) - 1
        else:
            c = clusters[best]
            c["members"].append(i)
            for t, x in v.items():
                c["sum"][t] = c["sum"].get(t, 0.0) + x
        c = clusters[best]
        norm = math.sqrt(sum(x * x for x in c["sum"].values())) or 1.0
        # keep centroid compact: top 40 terms
        top = sorted(c["sum"].items(), key=lambda kv: -abs(kv[1]))[:40]
        c["centroid"] = {t: x / norm for t, x in top}
        for t, _ in top:
            index[t].add(best)
    return merge(clusters)


def merge(clusters, t=0.38):
    """Second pass: merge clusters whose centroids describe the same event."""
    def unit(d):
        n = math.sqrt(sum(x * x for x in d.values())) or 1.0
        return {k: x / n for k, x in d.items()}
    cs = [{"members": list(c["members"]), "sum": dict(c["sum"])} for c in clusters]
    changed = True
    while changed:
        changed = False
        cs.sort(key=lambda c: -len(c["members"]))
        units = [unit(c["sum"]) for c in cs]
        for i in range(len(cs)):
            if not cs[i]["members"] or len(cs[i]["members"]) < 2:
                continue
            for j in range(i + 1, len(cs)):
                if cs[j]["members"] and cosine(units[i], units[j]) > t:
                    cs[i]["members"] += cs[j]["members"]
                    for k, x in cs[j]["sum"].items():
                        cs[i]["sum"][k] = cs[i]["sum"].get(k, 0.0) + x
                    cs[j]["members"] = []
                    changed = True
            if changed:
                break
        cs = [c for c in cs if c["members"]]
    return cs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=26)
    ap.add_argument("--threshold", type=float, default=0.25)
    ap.add_argument("--singles", type=int, default=150, help="max single-outlet headlines to list")
    a = ap.parse_args()

    arts, ok, failed = fetch_all(a.hours)
    if not arts:
        print("NO ARTICLES FETCHED. Feeds failed:\n" + "\n".join(failed))
        return 1
    clusters = cluster(arts, a.threshold)

    events, singles = [], []
    for c in clusters:
        members = [arts[i] for i in c["members"]]
        outlets = {m["outlet"] for m in members}
        if len(outlets) >= 2:
            events.append(members)
        else:
            singles.extend(members)
    events.sort(key=lambda ms: (-len({m["outlet"] for m in ms}), -max(m["date"] for m in ms).timestamp()))

    now = datetime.now(timezone.utc)
    print(f"# Events from {len(arts)} articles, {len(ok)} outlets, last {a.hours:g}h (generated {now:%Y-%m-%d %H:%M} UTC)")
    print(f"# {len(events)} events covered by 2+ outlets; {len(singles)} single-outlet articles")
    if failed:
        print(f"# {len(failed)} feeds failed: " + "; ".join(f.split(' (')[0] for f in failed))
    print()
    for n, ms in enumerate(events, 1):
        outlets = {}
        for m in ms:
            outlets.setdefault(m["outlet"], m["lean"])
        lean = Counter(outlets.values())
        lean_s = " · ".join(f"{k} {lean[k]}" for k in ("left", "center", "right") if lean[k])
        secs = ",".join(sorted({m["section"] for m in ms}))
        print(f"## E{n} · {len(outlets)} outlets ({lean_s or 'unrated'}) · {secs}")
        shown = set()
        for m in sorted(ms, key=lambda m: m["date"]):
            # one line per outlet (first article), plus extra articles from the same outlet tersely
            first = m["outlet"] not in shown
            shown.add(m["outlet"])
            print(f"- [{m['outlet']} | {m['lean']}] {m['title']}  ({m['date']:%m-%d %H:%M}Z)")
            print(f"  {m['link']}")
            if first and m["summary"]:
                print(f"  > {m['summary']}")
        print()

    print("## Single-outlet headlines (need a second source before use)")
    for m in sorted(singles, key=lambda m: m["date"], reverse=True)[: a.singles]:
        print(f"- [{m['outlet']} | {m['section']}] {m['title']}  {m['link']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
