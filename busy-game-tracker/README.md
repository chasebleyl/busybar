# BUSY game tracker

Shows a running summary of a football or basketball game on a BUSY Bar. Live scores are not connected yet, so for now it plays a made-up game.

## What it shows

Home is always on the left.

**Football:** names and scores are along the top, with the game clock between them. The four small bars under the clock show the quarter, and one solid bar means overtime. The field runs along the bottom, with an end zone in each team's color and marks at 25, 50 and 75 yards.

Each team scores at its own edge, so the ball always moves toward the team that has it. The arrow points the same way, in that team's color. Down and distance sit beside the ball: `3-12` is third and 12, and `1-G` is first and goal. All of these are hidden when neither team has possession.

**Basketball:** large scores sit under the team names, with the quarter and clock between them. The trailing score is slightly dimmer.

## Try it

You need Python 3.9 or later and a bar connected by USB. From this folder, run:

```sh
python3 -m busy_game demo nfl
python3 -m busy_game demo nba
```

The bar refuses to draw during a BUSY session. The game appears once the session ends.

## Choose your teams

This takes effect once live scores are connected.

Copy `teams.example.json` to `teams.json`, which Git ignores, and list the teams to follow with the highest priority first:

```json
[
  { "league": "nfl", "team": "WSH" }
]
```

The bar shows one game at a time: the live game of the highest team on the list, whatever the league. A higher team's game takes over as soon as it starts. The abbreviations are in `busy_game/teams.py`.

## How it fits together

- `games.py`, `football.py` and `basketball.py` describe a game in the app's own terms. `teams.py` holds every team's abbreviation and color.
- `ports.py` defines what can be swapped: where a league's games come from (`GameFeed`) and where they are shown (`Display`).
- `subscriptions.py` reads the ranked teams and picks the game to show. `schedule.py` decides when to ask a feed again: every 10 seconds during a game, at kickoff, and hourly otherwise.
- `tracker.py` connects these. `football_display.py` and `basketball_display.py` turn a game into a picture without touching the bar.
- `bar.py` is the display over USB, and `sample_game.py` is the made-up feed used by the demo.

Run the tests with `python3 -m unittest discover`.
