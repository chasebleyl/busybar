#!/bin/sh
label=com.cbleyl.busy-meetings
launchctl bootout "gui/$(id -u)/$label"
rm -f "$HOME/Library/LaunchAgents/$label.plist"
