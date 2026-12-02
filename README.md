# Daily Brief

A neutral, fact-only morning news summary covering Tech, Money & Business, US Politics, Canada, World, and Science & Health.

**Read it:** https://aditt-197.github.io/daily-brief/

## How it works

1. **9:00 AM Toronto, every day** (all year: the routine is scheduled at both 13:00 and 14:00 UTC and skips the slot that isn't 9 AM locally): a Claude Code cloud routine starts in Anthropic's cloud. Your laptop doesn't need to be on.
2. It follows [`BRIEF_INSTRUCTIONS.md`](BRIEF_INSTRUCTIONS.md): reads ~30 outlets' RSS feeds from [`feeds.txt`](feeds.txt), and [`scripts/gather.py`](scripts/gather.py) groups the articles into events ranked by how many outlets covered them. It keeps only stories reported by 2+ independent outlets, and writes `data/YYYY-MM-DD.json`.
3. [`scripts/publish.py`](scripts/publish.py) rejects the brief if any story has fewer than 2 outlets, links to opinion pieces, or uses loaded language. The routine must fix the problems before it can publish.
4. The routine pushes. [`.github/workflows/publish.yml`](.github/workflows/publish.yml) updates `main` and deploys to GitHub Pages.
5. On your Mac, a small launchd helper opens the page in your browser once a day: as soon as today's brief is live (after 9:10 AM), or at 11:00 AM at the latest.

`index.html` is the page and renders whichever day's JSON you pick. Past days are in the dropdown.

## Change things

- **Sources:** edit `feeds.txt` (feeds) and `sources.md` (guidance on balance).
- **Format or rules:** edit `BRIEF_INSTRUCTIONS.md`.
- **Time:** the routine fires at 13:00 and 14:00 UTC and its prompt skips the run unless it's 9 AM in Toronto. To change the hour, edit both the cron and the hour check at https://claude.ai/code/routines, then change `0910` in `laptop/open-brief.sh` and re-run the installer.
- **Political lean labels:** edit the second column of `feeds.txt`. The page's "Covered by Left / Center / Right" marker comes from these.

## Laptop helper

```bash
./laptop/install.sh     # install
./laptop/uninstall.sh   # remove
```

## Cost

The routine runs on your Claude plan's usage. There's no separate API key or bill.

## Cloud network access

The routine reads RSS feeds listed in `feeds.txt`. In the cloud environment's network settings (Custom), allow these domains:

```
api.axios.com feeds.arstechnica.com feeds.bbci.co.uk feeds.content.dowjones.io feeds.foxbusiness.com feeds.npr.org feeds.washingtonpost.com globalnews.ca macleans.ca moxie.foxbusiness.com moxie.foxnews.com nypost.com rss.dw.com rss.nytimes.com rss.politico.com techcrunch.com thehill.com thetyee.ca tnc.news toronto.citynews.ca torontosun.com www.aljazeera.com www.bankofcanada.ca www.bnnbloomberg.ca www.cnbc.com www.ctvnews.ca www.federalreserve.gov www.france24.com www.ft.com www.ipolitics.ca www.nasa.gov www.nature.com www.pm.gc.ca www.science.org www.sciencedaily.com www.statnews.com www.theglobeandmail.com www.theguardian.com www.thestar.com www.theverge.com www.washingtonexaminer.com www.wired.com
```

If you add a feed with a new domain, add that domain too.
