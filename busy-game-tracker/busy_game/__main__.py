import argparse
import logging
import time

from .bar import UsbBar
from .games import League
from .sample_game import KICKOFF, PLAYS, WASHINGTON, SampleFeed
from .schedule import LIVE_INTERVAL
from .subscriptions import Subscription
from .tracker import Tracker

SECONDS_PER_PLAY = 2


def demo():
    tracker = Tracker([Subscription(League.NFL, WASHINGTON)], {League.NFL: SampleFeed()}, UsbBar())
    try:
        for index in range(len(PLAYS)):
            tracker.tick(KICKOFF + index * LIVE_INTERVAL)
            time.sleep(SECONDS_PER_PLAY)
    finally:
        tracker.stop()


def main():
    parser = argparse.ArgumentParser(prog="busy_game", description="Live game summary on a BUSY Bar")
    parser.add_argument("command", choices=["demo"], help="demo plays a made-up football game")
    parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        demo()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
