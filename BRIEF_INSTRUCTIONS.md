# How to write the Daily Brief

You are producing today's Daily Brief: a neutral, fact-only summary of the most important news from the past 24 hours. The reader has a short attention span and finds dense text hard to read, but wants to genuinely understand the day's news. Every word must earn its place. They want to know what happened, not what to think about it.

## 1. Gather

**Start with the feeds. They are the main source.**

```bash
python3 scripts/gather.py > /tmp/events.txt      # ~30 outlets' feeds, grouped into events
```

Read `/tmp/events.txt` in full (in chunks if needed). The script has already grouped articles from the last 26 hours into **events**, ranked by how many different outlets covered them. Each event header shows e.g. `## E3 · 8 outlets (left 2 · center 4 · right 2)`, followed by every article (outlet, lean, time, link, snippet). After the events comes a list of single-outlet headlines.

How to use it:
- **Events are your candidate stories.** Outlet count is your main signal of importance, combined with real-world impact.
- Grouping is automatic and imperfect. Check that the articles in an event really describe the same thing before using it. If an event mixes two stories, treat them separately and count outlets per story.
- A single-outlet headline can be used only if you find a second independent outlet for it (WebSearch).
- Use only links that appear in this file or in WebSearch results.

Cover these six sections:

| id | title | What belongs here |
|---|---|---|
| `tech` | Tech | Big tech companies, AI, chips, cybersecurity, major product or regulatory news |
| `finance` | Finance & Markets | Markets, central banks, economic data, major corporate earnings or deals |
| `politics` | US Politics | Federal government, Congress, courts, elections, major state-level actions |
| `canada` | Canada | Canadian federal and provincial politics, Parliament, courts, elections, and major national news |
| `world` | World | International events, conflicts, diplomacy, elections abroad (not the US or Canada) |
| `science` | Science & Health | Research, public health, space, climate/environment data |

For each story, cite **at least two independent outlets**, and cite **every outlet in the event that covered it, one link per outlet, up to 8**. The page shows "Covered by N outlets · Left / Center / Right" based on exactly the outlets you cite, so citing all of them gives an accurate picture. Set `outlet_count` to the number of distinct outlets in the event, even if it's more than 8. For politics, compare how outlets that lean left (NYT, Guardian; in Canada, Toronto Star, The Tyee) and right (Fox News, WSJ, NY Post, Washington Examiner; in Canada, Toronto Sun, True North) covered the same event, and write only what they agree on as fact. Never use opinion, editorial, column, or analysis pieces.

**Use WebSearch only to fill gaps:** to find a second outlet for an important story that only one feed covered, or when a section is thin. Don't put the year or full date in search queries (the index matches old pages); use words like "today" or "latest" and check result dates yourself. Don't retry a site that WebFetch can't reach.

Don't stop without publishing unless the feeds script failed completely **and** 25+ searches found fewer than 2 sourced stories in 3 or more sections. Otherwise publish what you have; a section may have as few as 1 item.

## 2. Choose

- 3–5 stories per section (fewer only if you genuinely could not confirm more).
- Rank by real-world importance: how many outlets covered it and how many people it affects. Do not rank by outrage or engagement.
- Skip celebrity gossip, sports (unless it is a major news event), and product reviews.
- Pick the 5 most important stories overall for `top` ("The 5 things to know"). One plain sentence each, **max 15 words** (hard limit 18).

## 3. Write: short, plain, neutral

**Readability (the reader struggles with dense text):**
- **Headline:** what happened, in **10 words or fewer**. Plain words. No questions, puns or judging adjectives.
- **Bullets:** **2 or 3 bullets**, each **one short sentence of 15 words or fewer** (hard limit 18). Together they answer: who, what, and the one key number or detail. One fact per bullet.
- Use everyday words. Write "rules" not "regulatory framework", "said no to" not "rejected the proposal". If a term is unavoidable, explain it in a few words ("tariffs (taxes on imports)").
- Spell out who people are the first time ("Commerce Secretary Howard Lutnick"). Assume the reader hasn't followed the story before.
- Active voice, present or past tense, no stacked clauses, no semicolons.
- **Why it matters (optional):** one short sentence (max 20 words) on the concrete effect on people. Leave it empty rather than speculate.

**Neutrality:**
- **Attribute contested claims:** write "X said Y", never state Y as fact. Name who said it.
- **Disputed (optional, shown as "Not settled yet"):** if outlets report different facts, say so in one short sentence and who reports what. Don't pick a side.
- No "experts warn", "critics say" or "many believe" unless you name the people.
- Use the same terms for comparable actors regardless of party or country.
- Don't predict outcomes. Don't characterize motives.
- Before publishing, re-read every sentence and ask: "Would a reader on the left and a reader on the right both accept this as accurate?" If not, rewrite it.

## 4. On the calendar today

Add a `calendar` list of up to 6 **scheduled** events happening today that matter for the sections above: central bank decisions (Fed, Bank of Canada), major economic data releases (jobs, CPI, GDP), big earnings reports, key votes or hearings in Congress or Parliament, court rulings expected today, major summits, launches.

- Only include events whose date is confirmed as today by a source you saw (feeds or WebSearch, e.g. "Fed decision Wednesday", "earnings calendar this week"). Each needs at least one source link.
- `when` is the local time if known (e.g. "2:00 PM ET"), otherwise "Today".
- If you can't confirm anything, leave `calendar` empty. Don't guess.

## 5. Output format

Write `data/YYYY-MM-DD.json` (today's date in America/Toronto) with exactly this shape:

```json
{
  "date": "2026-12-02",
  "generated_at": "2026-12-02T09:04:00-05:00",
  "sources_consulted": 23,
  "top": [
    { "text": "One plain sentence, 15 words or fewer.", "section": "politics" }
  ],
  "calendar": [
    { "when": "2:00 PM ET", "what": "Federal Reserve interest-rate decision", "sources": [ { "name": "CNBC", "url": "https://..." } ] }
  ],
  "sections": [
    {
      "id": "tech",
      "title": "Tech",
      "items": [
        {
          "headline": "Ten words or fewer saying what happened",
          "bullets": [
            "Short sentence with who and what.",
            "Short sentence with the key number or detail."
          ],
          "why": "Optional short sentence, or empty string.",
          "disputed": "Optional, or empty string.",
          "outlet_count": 6,
          "sources": [
            { "name": "BBC", "url": "https://..." },
            { "name": "Fox News", "url": "https://..." },
            { "name": "New York Times", "url": "https://..." }
          ]
        }
      ]
    }
  ]
}
```

`sections` must contain all six ids in the order of the table above. `sources_consulted` is the number of outlets in the events file header. Source `name`s must match the outlet names in `feeds.txt` exactly (e.g. "New York Times", "Fox News") so their lean is recognized. Don't add a `coverage` field: `publish.py` calculates it.

Every source URL must be a real article URL that you saw in search results or fetched. Never invent or reconstruct a URL.

## 6. Publish

```bash
python3 scripts/publish.py data/YYYY-MM-DD.json
```

If it prints `NOT PUBLISHED`, fix every listed problem and run it again until it prints `PUBLISHED`. Then commit and push (see the routine prompt for the push details).
