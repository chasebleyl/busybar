import argparse
import sys
import time
from itertools import count

from .bar import EMULATOR, USB, Bar
from .feed import PartyFeed
from .live import FLASH_SECONDS, run
from .party import BlockSource, Character, ExtraBlock, Player
from .party_display import render

SAMPLE_PARTY = [
    Player(Character.DEFECT, hp=48, max_hp=75, block=6, hp_loss=7, extra_block=(ExtraBlock(BlockSource.FROST, 12),)),
    Player(Character.NECROBINDER, hp=52, max_hp=66, block=15, hp_loss=0, extra_block=(ExtraBlock(BlockSource.OSTY, 37),)),
    Player(Character.IRONCLAD, hp=61, max_hp=80, block=12, hp_loss=8),
    Player(Character.SILENT, hp=11, max_hp=70, block=5, hp_loss=14, is_dying=True),
]


def demo(bar):
    try:
        for step in count():
            bar.show(render(SAMPLE_PARTY, step))
            time.sleep(FLASH_SECONDS)
    finally:
        bar.clear()


def main():
    parser = argparse.ArgumentParser(prog="busy_spire", description="Slay the Spire 2 party on a BUSY Bar")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (("run", "show your fights, using the game mod"), ("demo", "show a made-up party")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--usb", action="store_true", help="draw on the real bar instead of the emulator")
    args = parser.parse_args()
    bar = Bar(USB if args.usb else EMULATOR)
    try:
        if args.command == "run":
            run(bar, PartyFeed())
        else:
            demo(bar)
    except OSError as error:
        sys.exit(f"Could not start: {error}")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
