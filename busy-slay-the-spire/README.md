# BUSY Slay the Spire

Shows each player's block and incoming damage on a BUSY Bar during Slay the Spire 2 fights, and everyone's health and gold between them. Real fights show only you for now, and don't yet count relics or block gained at the end of the turn. The demo shows the full four-player design.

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

### In a fight

**Border:** full HP lights the whole border. It starts at the bottom left corner and runs counter-clockwise, so HP is lost from the left side first and the bottom last. Missing HP is a faint version of the color, and the HP about to be lost flashes between the two in time with the skull.

**Top row:** the block the player will have at the end of their turn, before anything hits it, beside a blue shield. A player protected by Osty or Frost orbs gets two numbers instead: their own block in white, then what Osty (tan) or Frost (cyan) will absorb. This depends on the source, not the character. If both numbers don't fit, the shield returns with the total.

**Bottom row:** the HP the player is about to lose after all of that, beside a red sword. It counts enemy attacks, debuffs that hurt at the end of the turn such as Disintegration and Constrict, and cards in hand that do the same, such as Burn and Regret. Damage that ignores block is counted in full, and Osty only takes enemy attacks. Each stack of Buffer, on any character, cancels the next damage that would get past all of that. Doom that would kill the player at the end of their turn also counts. If it would kill them, the sword becomes a skull flashing white and red.

A zero is gray.

### Between fights

The border still shows each player's HP. Inside is a coin with the player's gold below it, up to 9999.

In co-op, when everyone but one player has answered a choice the group makes together, that player's section flashes in their color. The choices are where to go next on the map, relics from a chest, events decided by vote, and moving to the next act. Leaving a shop, rest site or rewards screen counts as choosing where to go next.

### When there is no run

While the app is running but you aren't in a run, the bar shows an idle screen after the game's banner: the title, the Spire against a burning sky, and drifting embers. Any other app can take the bar over from it.

### Party size

The layout was designed for four players. Smaller parties get wider sections with the same layout centered in each.

## Play with it

There are two parts. The mod runs inside the game, and Steam starts it with the game once it's installed. The display app draws on the bar, and you start it yourself. Both must run on the same computer.

It has been played on macOS and Windows. You need Python 3.9 or later and the [.NET SDK](https://dotnet.microsoft.com/download) 9 or later. The commands below use `python3`. On Windows, use `python` or `py`, whichever you have.

### Set up once

1. **Back up your saves.** They are in `~/Library/Application Support/SlayTheSpire2` on macOS and `%APPDATA%\SlayTheSpire2` on Windows. See [Modded saves](#modded-saves) for why.
2. **Install the mod.** Close the game, then run this from the `mod` folder:

   ```sh
   dotnet build -c Release -t:Install
   ```

   If the game isn't in Steam's default folder, add `-p:Sts2Path="path to the game folder"`.
3. **Allow mods.** Launch the game from Steam and accept its warning about mods. The game closes. The mod isn't loaded until you launch it again.

After changing the mod's code, close the game and repeat step 2.

### Each time you play

1. **Start the display.** Connect the bar by USB, then run this from this folder and leave it running:

   ```sh
   python3 -m busy_spire run --usb
   ```

   To use the [emulator](../busy-bar-emulator/) instead of a real bar, start it, open its page, and leave out `--usb`.
2. **Launch the game from Steam** as usual. It should say it is running modded.
3. **Start or continue a run.** The idle screen gives way to your party.

You can also start the display after the game. Press Ctrl-C to stop it, and run only one copy at a time. Windows doesn't warn you about a second copy.

### If the bar doesn't show your run

- **Is the display running?** It prints `Waiting for the game`, and `Could not draw on the bar` if it can't reach the bar or the bar refuses. The bar refuses to draw during a BUSY session.
- **Did the mod load?** Look for `[BusySpire]` in `logs/godot.log`, in the same folder as your saves. `started` means the mod loaded, and `connected to the app` means it found the display.

### Modded saves

The game keeps separate saves for modded play, so your normal saves are not affected. It copies your existing ones the first time, but later progress stays separate. Steam Cloud can delete that copy straight away, so modded play may start with only Ironclad unlocked.

Steam Cloud also syncs modded saves between computers. Close the game on one before you launch it on another.

### Remove the mod

Delete the `BusySpire` folder from the game's `mods` folder. The mod only reads the game, and it tells other players' games that it does not affect gameplay.

## Try the demo

You need Python 3.9 or later. Start the [emulator](../busy-bar-emulator/), open its page, then run this from this folder:

```sh
python3 -m busy_spire demo
```

Press Ctrl-C to stop. To draw on a real bar connected by USB, add `--usb`. The bar refuses to draw during a BUSY session.

## How it fits together

- `mod/` runs inside the game. Ten times a second it works out the numbers, and it sends them to the app when they change.
- `mod/ExtraBlock.cs` lists what counts as protection beyond block. A new source is one entry there, plus a color in `party_display.py`.
- `mod/EndOfTurnDamage.cs` finds the damage waiting in your debuffs and hand.
- `mod/TravelReader.cs` reads the party between fights and works out who everyone is waiting on.
- `feed.py` receives them, and `live.py` keeps the picture up to date.
- `party.py` describes a player's situation in the app's own terms.
- `party_display.py` turns a party into a picture without touching the bar. `pixels.py` holds the digits and icons.
- `idle_display.py` draws the idle screen.
- `bar.py` sends the picture to the emulator or the real bar.

Run the tests with `python3 -m unittest discover`.

## Still to do

- Relics, and block gained at the end of the turn, in real fights
- Damage reduction that applies after block, such as Tungsten Rod
- Every player in a co-op fight
- Layouts designed for one, two and three players
- How to show players who are dead or have ended their turn

This is a fan project, not affiliated with Mega Crit. Slay the Spire is a trademark of its owner.
