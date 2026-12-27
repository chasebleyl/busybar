# BUSY Slay the Spire

Shows each player's block and incoming damage on a BUSY Bar during Slay the Spire 2 co-op fights. It is not connected to the game yet, so for now it shows a made-up party.

## What it shows

The bar is split evenly between the players, with you on the left. Each section has a border in the character's color:

| Character | Border |
| --- | --- |
| Ironclad | Red |
| Silent | Green |
| Regent | Orange |
| Necrobinder | Purple |
| Defect | Blue |
| Fool | Yellow |

**Top row:** the block the player will have when the enemies attack, beside a blue shield. A Defect with Frost orbs or a Necrobinder with Osty shows two numbers instead: their own block in white, then what Frost (cyan) or Osty (tan) will absorb. If both numbers don't fit, the shield returns with the total.

**Bottom row:** the HP the player is about to lose after all of that, beside a red sword. If it would kill them, the sword becomes a skull flashing white and red.

A zero is gray. The layout was designed for four players, and smaller parties get the same layout in wider sections for now.

## Try it

You need Python 3.9 or later and a bar connected by USB. From this folder, run:

```sh
python3 -m busy_spire demo
```

Press Ctrl-C to stop. The bar refuses to draw during a BUSY session.

## How it fits together

- `party.py` describes a player's situation in the app's own terms.
- `party_display.py` turns a party into a picture without touching the bar. `pixels.py` holds the digits and icons.
- `bar.py` draws the picture over USB.

Run the tests with `python3 -m unittest discover`.

## Still to do

- A game mod that works out each player's numbers and sends them to the bar
- Layouts designed for one, two and three players
- How to show players who are dead or have ended their turn

This is a fan project, not affiliated with Mega Crit. Slay the Spire is a trademark of its owner.
