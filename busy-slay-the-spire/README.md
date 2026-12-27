# BUSY Slay the Spire

Shows each player's block and incoming damage on a BUSY Bar during Slay the Spire 2 fights. Real fights show only you for now, and don't yet count relics or other end-of-turn effects. The demo shows the full four-player design.

## What it shows

The bar is split evenly between the players, with you on the left. Each section has a border in the character's color, which is also their HP gauge:

| Character | Border |
| --- | --- |
| Ironclad | Red |
| Silent | Green |
| Regent | Orange |
| Necrobinder | Purple |
| Defect | Blue |
| Fool | Yellow |

**Border:** full HP lights the whole border. It starts at the bottom left corner and runs counter-clockwise, so HP is lost from the left side first and the bottom last. Missing HP is a faint version of the color, and the HP about to be lost flashes between the two in time with the skull.

**Top row:** the block the player will have when the enemies attack, beside a blue shield. A player protected by Osty or Frost orbs gets two numbers instead: their own block in white, then what Osty (tan) or Frost (cyan) will absorb. This depends on the source, not the character. If both numbers don't fit, the shield returns with the total.

**Bottom row:** the HP the player is about to lose after all of that, beside a red sword. If it would kill them, the sword becomes a skull flashing white and red.

A zero is gray. The layout was designed for four players. Smaller parties get wider sections with the same layout centered in each.

## Play with it

It has been played on macOS. The mod also has a Windows setup, which hasn't been tested yet. You need Python 3.9 or later and the [.NET SDK](https://dotnet.microsoft.com/download) 9 or later, on the computer that runs the game.

1. **Back up your saves.** The game keeps separate saves for modded play. It copies your existing ones the first time, but later progress stays separate. Steam Cloud can delete that copy straight away, so modded play may start with only Ironclad unlocked. Your normal saves are not affected. They are in `~/Library/Application Support/SlayTheSpire2` on macOS and `%APPDATA%\SlayTheSpire2` on Windows.
2. **Install the mod.** Close the game, then run `dotnet build -c Release -t:Install` from the `mod` folder. If the game isn't in Steam's default folder, add `-p:Sts2Path="path to the game folder"`.
3. **Allow it.** Start the game, accept its warning about mods, and restart if it asks you to.
4. **Start the display.** Start the [emulator](../busy-bar-emulator/) and open its page, then run `python3 -m busy_spire run` from this folder (`py -m busy_spire run` on Windows). To use a real bar connected by USB instead, add `--usb`.

The mod only reads the game, and it tells other players' games that it does not affect gameplay. To remove it, delete the `BusySpire` folder from the game's `mods` folder.

## Try the demo

You need Python 3.9 or later. Start the [emulator](../busy-bar-emulator/), open its page, then run this from this folder:

```sh
python3 -m busy_spire demo
```

Press Ctrl-C to stop. To draw on a real bar connected by USB, add `--usb`. The bar refuses to draw during a BUSY session.

## How it fits together

- `mod/` runs inside the game. Ten times a second it works out your numbers, and it sends them to the app when they change.
- `mod/ExtraBlock.cs` lists what counts as protection beyond block. A new source is one entry there, plus a color in `party_display.py`.
- `feed.py` receives them, and `live.py` keeps the picture up to date.
- `party.py` describes a player's situation in the app's own terms.
- `party_display.py` turns a party into a picture without touching the bar. `pixels.py` holds the digits and icons.
- `bar.py` sends the picture to the emulator or the real bar.

Run the tests with `python3 -m unittest discover`.

## Still to do

- Relics and other end-of-turn effects in real fights
- Damage reduction that applies after block, such as Tungsten Rod
- Every player in a co-op fight
- Layouts designed for one, two and three players
- How to show players who are dead or have ended their turn

This is a fan project, not affiliated with Mega Crit. Slay the Spire is a trademark of its owner.
