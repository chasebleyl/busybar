# BUSY Teams meetings

Shows Outlook and Teams meeting reminders on a BUSY Bar, at the reminder time set on each event. The bar shows the meeting's name, start time and a countdown, with a chime. It chimes again one minute before the meeting and when it starts, even if the meeting is already on the bar.

Meetings with the reminder turned off in Outlook are skipped.

The bar refuses popups during a BUSY session. When that happens, the chime still plays and your Mac shows one notification instead.

It runs in the background on a Mac, which must be awake for reminders to appear.

## What you need

- macOS with Python 3.9 or later and Apple's command line tools (`xcode-select --install`)
- A Microsoft 365 work account whose organization lets you register apps
- A BUSY Bar

## Set up

Run these from this folder.

1. **Register an app with Microsoft.** In the [Entra admin center](https://entra.microsoft.com/), go to App registrations and create a single-tenant app. Under Authentication, allow public client flows. Under API permissions, add the delegated Microsoft Graph permission `Calendars.ReadBasic`.
2. **Add your IDs.** Run `cp connections.example.json connections.json`, then fill in the app's directory (tenant) ID and application (client) ID. Git ignores this file.
3. **Sign in to Microsoft.** Run `python3 -m busy_meetings sign-in` and follow the prompt.
4. **Connect the bar.** Create an API token with the BUSY Bar scope in your BUSY account, then run `python3 -m busy_meetings set-bar-token` and paste it. Without a token, the bar must be connected by USB.
5. **Test it.** `python3 -m busy_meetings check` lists the next reminders without their titles. `python3 -m busy_meetings test-alert` shows a sample on the bar.
6. **Start it.** Run `./install.sh`. It builds the notification app, starts the reminders, and restarts them at each login.

macOS asks to allow notifications from BUSY Meetings the first time one is sent. To be asked now, run:

```sh
"mac_app/BUSY Meetings.app/Contents/MacOS/notifier" "Sample meeting" "Starts at 9:00 AM"
```

Tokens are stored in the macOS Keychain, so repeat steps 2 to 6 on each Mac.

## Day to day

- **After changing the code or moving this folder:** run `./install.sh` again.
- **Log:** `~/Library/Logs/busy-meetings.log`
- **Stop and remove the login item:** `./uninstall.sh`
- **Run the tests:** `python3 -m unittest discover`

## Credits

`mac_app/busy-logo.svg` is BUSY's logo from [busybar-firmware](https://github.com/busy-app/busybar-firmware), licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The app icon is generated from it, resized with a margin.
