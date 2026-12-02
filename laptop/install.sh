#!/bin/bash
# Installs the "open the Daily Brief each morning" helper on this Mac.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
DIR="$HOME/Library/Application Support/DailyBrief"
PLIST="$HOME/Library/LaunchAgents/com.dailybrief.open.plist"
mkdir -p "$DIR" "$HOME/Library/LaunchAgents"
cp "$HERE/open-brief.sh" "$DIR/open-brief.sh"
chmod +x "$DIR/open-brief.sh"
sed "s#__SCRIPT__#$DIR/open-brief.sh#" "$HERE/com.dailybrief.open.plist" > "$PLIST"
launchctl bootout "gui/$(id -u)/com.dailybrief.open" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Installed. The brief will open once a day after 9:10 AM."
