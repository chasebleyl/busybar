#!/bin/sh
set -e
cd "$(dirname "$0")"
label=com.cbleyl.busy-meetings
domain="gui/$(id -u)"
plist="$HOME/Library/LaunchAgents/$label.plist"
log="$HOME/Library/Logs/busy-meetings.log"
python=$(command -v python3)

[ -f connections.json ] || { echo "Create connections.json first (see README.md)"; exit 1; }

mac_app/build.sh
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key>
  <array>
    <string>$python</string>
    <string>-m</string>
    <string>busy_meetings</string>
    <string>run</string>
  </array>
  <key>WorkingDirectory</key><string>$PWD</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>30</integer>
  <key>StandardOutPath</key><string>$log</string>
  <key>StandardErrorPath</key><string>$log</string>
</dict>
</plist>
PLIST
plutil -lint -s "$plist"

launchctl bootout "$domain/$label" 2>/dev/null || true
while launchctl print "$domain/$label" >/dev/null 2>&1; do sleep 1; done
launchctl bootstrap "$domain" "$plist"
echo "Running. Log: $log"
