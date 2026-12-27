import argparse
import logging
import time

from .bar import UsbBar
from .games import League
from .sample_game import SAMPLES, START, SampleFeed
from .schedule import LIVE_INTERVAL
from .subscriptions import Subscription
from .tracker import Tracker

SECONDS_PER_UPDATE = 2


def demo(league):
    home, _, states = SAMPLES[league]
    tracker = Tracker([Subscription(league, home)], {league: SampleFeed(league)}, UsbBar())
    try:
        for index in range(len(states)):
            tracker.tick(START + index * LIVE_INTERVAL)
            time.sleep(SECONDS_PER_UPDATE)
    finally:
        tracker.stop()


def main():
    parser = argparse.ArgumentParser(prog="busy_game", description="Live game summary on a BUSY Bar")
    parser.add_argument("command", choices=["demo"], help="demo plays a made-up game")
    parser.add_argument("league", nargs="?", choices=[league.value for league in SAMPLES], default="nfl")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        demo(League(args.league))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
