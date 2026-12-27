# BUSY Bar apps

Apps and widgets for the [BUSY Bar](https://busy.app/). Each folder is a separate app with its own README, setup and tests.

| App | What it does |
| --- | --- |
| [busy-teams-meetings](busy-teams-meetings/) | Shows Outlook and Teams meeting reminders on the bar |
| [busy-game-tracker](busy-game-tracker/) | Shows a football or basketball game's score and clock on the bar (sample games only for now) |
| [busy-slay-the-spire](busy-slay-the-spire/) | Shows your block, HP and incoming damage in Slay the Spire 2 fights (co-op teammates not connected yet) |
| [busy-bar-emulator](busy-bar-emulator/) | Shows the bar's display in a web browser, for developing apps without a bar |

These are personal projects, not affiliated with BUSY or Microsoft. BUSY, Microsoft Teams and Outlook are trademarks of their owners.

## Adding an app

Create a folder named after the app, give it a README, and add it to the table above. Keep secrets in the macOS Keychain and personal settings in a git-ignored file, with an `.example` version committed.

[CLAUDE.md](CLAUDE.md) records what we have learned about programming the bar.

## License

[MIT](LICENSE), except for third-party assets credited in each app's README.
