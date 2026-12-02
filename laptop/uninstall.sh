#!/bin/bash
launchctl bootout "gui/$(id -u)/com.dailybrief.open" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/com.dailybrief.open.plist"
rm -rf "$HOME/Library/Application Support/DailyBrief"
echo "Removed."
