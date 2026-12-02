# How to write the Daily Brief

You are producing today's Daily Brief: a neutral, fact-only summary of the most important news from the past 24 hours. The reader has about 3 minutes. They want to know what happened, not what to think about it.

## 1. Gather

**Start with the feeds. They are the main source.**

```bash
python3 scripts/fetch_news.py > /tmp/news.txt   # fresh headlines from ~25 outlets, last 26h
python3 scripts/markets.py > /tmp/markets.json   # markets strip, already in the right format
```

Read `/tmp/news.txt` in full (in chunks if needed). It lists every article from the last 26 hours with outlet, time, link and a short snippet, grouped by section hint. The same event will appear from several outlets. That's how you find what matters and how you meet the 2-outlet rule. Use only links that appear in this file or in WebSearch results.

Cover these five sections:

| id | title | What belongs here |
|---|---|---|
| `tech` | Tech | Big tech companies, AI, chips, cybersecurity, major product or regulatory news |
| `finance` | Finance & Markets | Markets, central banks, economic data, major corporate earnings or deals |
| `politics` | US Politics | Federal government, Congress, courts, elections, major state-level actions |
| `world` | World | International events, conflicts, diplomacy, elections abroad. Include Canada when significant. |
| `science` | Science & Health | Research, public health, space, climate/environment data |

For each story, cite **at least two independent outlets**. For politics, compare how outlets that lean left (NYT, Guardian) and right (Fox News, WSJ, NY Post, Washington Examiner) covered the same event, and write only what they agree on as fact. Never use opinion, editorial, column, or analysis pieces.

**Use WebSearch only to fill gaps:** to find a second outlet for an important story that only one feed covered, or when a section is thin. Don't put the year or full date in search queries (the index matches old pages); use words like "today" or "latest" and check result dates yourself. Don't retry a site that WebFetch can't reach.

Don't stop without publishing unless the feeds script failed completely **and** 25+ searches found fewer than 2 sourced stories in 3 or more sections. Otherwise publish what you have; a section may have as few as 1 item.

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

Use the JSON from `scripts/markets.py` as-is for `markets`. If the script failed for some tickers, leave them out. Never fill in market numbers from memory or from article text.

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
