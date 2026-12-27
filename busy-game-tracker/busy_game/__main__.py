import argparse
import logging

from .bar import UsbBar
from .sample_game import SampleGame
from .tracker import track

SECONDS_PER_PLAY = 2


def main():
    parser = argparse.ArgumentParser(prog="busy_game", description="Live game summary on a BUSY Bar")
    parser.add_argument("command", choices=["demo"], help="demo plays a made-up football game")
    parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        track(SampleGame(), UsbBar(), SECONDS_PER_PLAY)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
