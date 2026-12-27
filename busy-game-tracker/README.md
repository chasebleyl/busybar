# BUSY game tracker

Shows a running summary of a football game on a BUSY Bar. Live scores are not connected yet, so for now it plays a made-up game.

Names and scores are along the top, with the game clock between them. The four small bars under the clock show the quarter, and one solid bar means overtime. The field runs along the bottom, with an end zone in each team's color and marks at 25, 50 and 75 yards.

Each team scores at its own edge, so the ball always moves toward the team that has it. The arrow points the same way, in that team's color. Down and distance sit beside the ball: `3-12` is third and 12, and `1-G` is first and goal. All of these are hidden when neither team has possession.

## Try it

You need Python 3.9 or later and a bar connected by USB. From this folder, run:

```sh
python3 -m busy_game demo
```

The bar refuses to draw during a BUSY session. The game appears once the session ends.

## How it fits together

- `ports.py` defines the two things that can be swapped: where games come from (`GameSource`) and where they are shown (`Display`).
- `sample_game.py` is the made-up game source, and `bar.py` is the display over USB.
- `football.py` holds the data the display needs. `football_display.py` turns it into a picture without touching the bar.
- `tracker.py` connects the two.

Run the tests with `python3 -m unittest discover`.
