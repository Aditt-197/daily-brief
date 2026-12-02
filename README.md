# Daily Brief

A neutral, fact-only morning news summary covering Tech, Finance & Markets, US Politics, World, and Science & Health.

**Read it:** https://aditt-197.github.io/daily-brief/

## How it works

1. **9:00 AM Toronto, every day**: a Claude Code cloud routine starts in Anthropic's cloud. Your laptop doesn't need to be on.
2. It follows [`BRIEF_INSTRUCTIONS.md`](BRIEF_INSTRUCTIONS.md): reads ~25 outlets' RSS feeds from [`feeds.txt`](feeds.txt) (plus web search to fill gaps), keeps only stories reported by 2+ independent outlets, and writes `data/YYYY-MM-DD.json`.
3. [`scripts/publish.py`](scripts/publish.py) rejects the brief if any story has fewer than 2 outlets, links to opinion pieces, or uses loaded language. The routine must fix the problems before it can publish.
4. The routine pushes. [`.github/workflows/publish.yml`](.github/workflows/publish.yml) updates `main` and deploys to GitHub Pages.
5. On your Mac, a small launchd helper opens the page in your browser once a day: as soon as today's brief is live (after 9:10 AM), or at 11:00 AM at the latest.

`index.html` is the page and renders whichever day's JSON you pick. Past days are in the dropdown.

## Change things

- **Sources:** edit `feeds.txt` (feeds) and `sources.md` (guidance on balance).
- **Format or rules:** edit `BRIEF_INSTRUCTIONS.md`.
- **Time:** change the routine's schedule at https://claude.ai/code/routines (cron is in UTC: 9 AM Toronto is `0 14 * * *` in winter and `0 13 * * *` in summer). Also change `0910` in `laptop/open-brief.sh` and re-run the installer.

## Laptop helper

```bash
./laptop/install.sh     # install
./laptop/uninstall.sh   # remove
```

## Cost

The routine runs on your Claude plan's usage. There's no separate API key or bill.

## Cloud network access

The routine reads RSS feeds listed in `feeds.txt` and market prices from Yahoo Finance. In the cloud environment's network settings (Custom), allow these domains:

```
feeds.arstechnica.com feeds.bbci.co.uk feeds.content.dowjones.io feeds.npr.org moxie.foxnews.com nypost.com query1.finance.yahoo.com rss.dw.com rss.nytimes.com rss.politico.com techcrunch.com thehill.com www.aljazeera.com www.cnbc.com www.federalreserve.gov www.france24.com www.nasa.gov www.nature.com www.science.org www.statnews.com www.theguardian.com www.theverge.com www.washingtonexaminer.com www.wired.com 
```

If you add a feed with a new domain, add that domain too.
