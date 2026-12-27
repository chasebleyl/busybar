#!/bin/sh
set -e
cd "$(dirname "$0")"
app="BUSY Meetings.app"
work=$(mktemp -d)
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources" "$work/AppIcon.iconset"
cp Info.plist "$app/Contents/Info.plist"
swiftc -O main.swift -o "$app/Contents/MacOS/notifier" &
swiftc icon.swift -o "$work/icon"
"$work/icon" busy-logo.svg "$work/AppIcon.iconset"
iconutil -c icns "$work/AppIcon.iconset" -o "$app/Contents/Resources/AppIcon.icns"
wait $!
codesign --force --sign - "$app"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$app"
