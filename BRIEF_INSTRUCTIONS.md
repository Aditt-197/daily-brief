# How to write the Daily Brief

You are producing today's Daily Brief: a neutral, fact-only summary of the most important news from the past 24 hours. The reader has about 3 minutes. They want to know what happened, not what to think about it.

## 1. Gather (use WebSearch and WebFetch)

Cover the last ~24 hours in these five sections:

| id | title | What belongs here |
|---|---|---|
| `tech` | Tech | Big tech companies, AI, chips, cybersecurity, major product or regulatory news |
| `finance` | Finance & Markets | Markets, central banks, economic data, major corporate earnings or deals |
| `politics` | US Politics | Federal government, Congress, courts, elections, major state-level actions |
| `world` | World | International events, conflicts, diplomacy, elections abroad. Include Canada when significant. |
| `science` | Science & Health | Research, public health, space, climate/environment data |

Search widely. Check outlets from `sources.md`, and for every candidate story find **at least two independent outlets** that reported it. Prefer wire services (AP, Reuters, AFP) and public broadcasters as the backbone. For politics, check how outlets that lean left and right covered the same event, and write only what they agree on as fact.

Never use opinion, editorial, column, or analysis pieces as sources.

### Research strategy (be persistent: expect 25–50 searches)

- **Don't put the year or full date in search queries.** The search engine matches old pages on dates. Use recency words instead: "today", "this morning", "latest", "breaking", or a weekday ("Fed Tuesday"). Then check each result's date yourself and discard anything older than ~36 hours.
- Search per section and per outlet, e.g. `site:reuters.com markets`, `site:apnews.com politics`, `site:theverge.com`, `stock market today`, `Supreme Court ruling today`, `Bank of Canada`.
- For each candidate story, run a second search on its key nouns (e.g. "Nexperia Netherlands China") to find more outlets covering it.
- Search result titles, snippets and URLs count as evidence for sourcing. You don't have to fetch every page. If WebFetch fails for a site (blocked or not allowed), don't retry that site; keep going with WebSearch alone.
- **Never give up after a few failed attempts.** Only stop without publishing if, after at least 25 searches, you still can't find 2 or more sourced stories in at least 3 sections. Otherwise publish what you have. A section with fewer items is fine (minimum 1 item; set its items to the best you could confirm).

## 2. Choose

- 3–5 stories per section (fewer only if you genuinely could not confirm more).
- Rank by real-world importance: how many outlets covered it and how many people it affects. Do not rank by outrage or engagement.
- Skip celebrity gossip, sports (unless it is a major news event), and product reviews.
- Pick the 5 most important stories overall for `top` ("Today in 30 seconds"). Write them as one plain sentence each, max ~20 words.

## 3. Write: neutrality rules

- **Headline:** plain statement of what happened, ≤12 words. No questions, no puns, no adjectives that judge.
- **Summary:** 1–2 sentences covering who, what, when, where and the key numbers.
- **Why it matters (optional):** one neutral sentence about the concrete consequence ("The rate affects mortgage costs for…"). Leave it empty rather than speculate.
- **Attribute contested claims:** write "X said Y", never state Y as fact. Name who said it.
- **Disputed (optional):** if outlets report different facts (numbers, sequence of events, who is responsible), state the disagreement in one line and say who reports what. Don't pick a side.
- No "experts warn", "critics say" or "many believe" unless you name the people.
- Use the same terms for comparable actors regardless of party or country.
- Don't predict outcomes. Don't characterize motives.
- Before publishing, re-read every sentence and ask: "Would a reader on the left and a reader on the right both accept this as accurate?" If not, rewrite it.

## 4. Markets strip

Look up the most recent close (or the latest available level if markets are open) for: S&P 500, Nasdaq, Dow, TSX, US 10Y yield, WTI oil, gold, Bitcoin, USD/CAD. For each, record `value` as a display string, `change_pct` as a number (day change, e.g. -0.42), and `as_of` (e.g. "Dec 1 close"). Leave out any figure you can't confirm from a reliable source. Don't guess.

## 5. Output format

Write `data/YYYY-MM-DD.json` (today's date in America/Toronto) with exactly this shape:

```json
{
  "date": "2026-12-02",
  "generated_at": "2026-12-02T09:04:00-05:00",
  "sources_consulted": 23,
  "top": [
    { "text": "One-line summary of the biggest story.", "section": "politics" }
  ],
  "markets": [
    { "name": "S&P 500", "value": "6,812.40", "change_pct": -0.42, "as_of": "Dec 1 close" }
  ],
  "sections": [
    {
      "id": "tech",
      "title": "Tech",
      "items": [
        {
          "headline": "Plain headline",
          "summary": "One to two factual sentences.",
          "why": "Optional single sentence, or empty string.",
          "disputed": "Optional, or empty string.",
          "sources": [
            { "name": "Reuters", "url": "https://..." },
            { "name": "AP", "url": "https://..." }
          ]
        }
      ]
    }
  ]
}
```

`sections` must contain all five ids in the order of the table above. `sources_consulted` is the number of distinct outlets you actually read today.

Every source URL must be a real article URL that you saw in search results or fetched. Never invent or reconstruct a URL.

## 6. Publish

```bash
python3 scripts/publish.py data/YYYY-MM-DD.json
```

If it prints `NOT PUBLISHED`, fix every listed problem and run it again until it prints `PUBLISHED`. Then commit and push (see the routine prompt for the push details).
