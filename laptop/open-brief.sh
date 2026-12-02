#!/bin/bash
# Opens the Daily Brief in the default browser once per day.
# Run every 15 minutes by launchd (and at login / after wake).
URL="https://aditt-197.github.io/daily-brief/"
DIR="$HOME/Library/Application Support/DailyBrief"
STAMP="$DIR/last-opened"
mkdir -p "$DIR"

today=$(date +%F)
[ "$(cat "$STAMP" 2>/dev/null)" = "$today" ] && exit 0   # already opened today

now=$(date +%H%M)
[ "$now" -lt 0910 ] && exit 0                             # brief is made at 9:00

# Open as soon as today's brief is live. After 11:00, open anyway
# (the page says if today's brief is missing).
published=$(curl -fsS --max-time 10 "${URL}data/latest.json?t=$(date +%s)" 2>/dev/null \
  | grep -o '"date"[[:space:]]*:[[:space:]]*"[0-9-]*"' | head -1 | grep -o '[0-9]\{4\}-[0-9-]*')
if [ "$published" != "$today" ] && [ "$now" -lt 1100 ]; then
  exit 0
fi

open "$URL" && echo "$today" > "$STAMP"
