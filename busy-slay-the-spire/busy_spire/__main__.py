import argparse
import sys
import time
from itertools import count

from .bar import UsbBar
from .party import Character, Player
from .party_display import render

FLASH_SECONDS = 0.5
SAMPLE_PARTY = [
    Player(Character.DEFECT, hp=48, block=6, hp_loss=7, companion_block=12),
    Player(Character.NECROBINDER, hp=52, block=15, hp_loss=0, companion_block=37),
    Player(Character.IRONCLAD, hp=61, block=12, hp_loss=8),
    Player(Character.SILENT, hp=11, block=5, hp_loss=14),
]


def demo():
    bar = UsbBar()
    try:
        for step in count():
            bar.show(render(SAMPLE_PARTY, step))
            time.sleep(FLASH_SECONDS)
    finally:
        bar.clear()


def main():
    parser = argparse.ArgumentParser(prog="busy_spire", description="Slay the Spire 2 party on a BUSY Bar")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="show a made-up party until you press Ctrl-C")
    parser.parse_args()
    try:
        demo()
    except OSError as error:
        sys.exit(f"Could not draw on the bar: {error}")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
