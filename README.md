# Daily Brief

A neutral, fact-only morning news summary covering Tech, Finance & Markets, US Politics, World, and Science & Health.

**Read it:** https://aditt-197.github.io/daily-brief/

## How it works

1. **9:00 AM Toronto, every day**: a Claude Code cloud routine starts in Anthropic's cloud. Your laptop doesn't need to be on.
2. It follows [`BRIEF_INSTRUCTIONS.md`](BRIEF_INSTRUCTIONS.md): searches the outlets in [`sources.md`](sources.md), keeps only stories reported by 2+ independent outlets, and writes `data/YYYY-MM-DD.json`.
3. [`scripts/publish.py`](scripts/publish.py) rejects the brief if any story has fewer than 2 outlets, links to opinion pieces, or uses loaded language. The routine must fix the problems before it can publish.
4. The routine pushes. [`.github/workflows/publish.yml`](.github/workflows/publish.yml) updates `main` and deploys to GitHub Pages.
5. On your Mac, a small launchd helper opens the page in your browser once a day: as soon as today's brief is live (after 9:10 AM), or at 11:00 AM at the latest.

`index.html` is the page and renders whichever day's JSON you pick. Past days are in the dropdown.

## Change things

- **Sources:** edit `sources.md`.
- **Format or rules:** edit `BRIEF_INSTRUCTIONS.md`.
- **Time:** change the routine's schedule at https://claude.ai/code/routines (cron is in UTC: 9 AM Toronto is `0 14 * * *` in winter and `0 13 * * *` in summer). Also change `0910` in `laptop/open-brief.sh` and re-run the installer.

## Laptop helper

```bash
./laptop/install.sh     # install
./laptop/uninstall.sh   # remove
```

## Cost

The routine runs on your Claude plan's usage. There's no separate API key or bill.
