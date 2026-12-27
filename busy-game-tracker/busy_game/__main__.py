import argparse
import logging
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .bar import UsbBar
from .espn import EspnFeed
from .games import League
from .sample_game import SAMPLES, START, SampleFeed
from .schedule import LIVE_INTERVAL
from .subscriptions import InvalidSettings, Subscription, load_subscriptions
from .tracker import Tracker

SETTINGS = Path(__file__).resolve().parent.parent / "teams.json"
TICK_SECONDS = 0.5
DEMO_TICKS_PER_PLAY = 8


def run():
    subscriptions = load_subscriptions(SETTINGS)
    print("Following, in order:", ", ".join(f"{s.team.abbreviation} ({s.league.name})" for s in subscriptions))
    tracker = Tracker(subscriptions, {league: EspnFeed(league) for league in League}, UsbBar())
    try:
        while True:
            tracker.tick(datetime.now(timezone.utc))
            time.sleep(TICK_SECONDS)
    finally:
        tracker.stop()


def demo(league):
    home, _, states = SAMPLES[league]
    tracker = Tracker([Subscription(league, home)], {league: SampleFeed(league)}, UsbBar())
    try:
        for index in range(len(states)):
            for tick in range(DEMO_TICKS_PER_PLAY):
                tracker.tick(START + index * LIVE_INTERVAL + timedelta(seconds=tick * TICK_SECONDS))
                time.sleep(TICK_SECONDS)
    finally:
        tracker.stop()


def main():
    parser = argparse.ArgumentParser(prog="busy_game", description="Live game summary on a BUSY Bar")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run", help="follow the teams in teams.json")
    demo_parser = commands.add_parser("demo", help="play a made-up game")
    demo_parser.add_argument("league", nargs="?", choices=[league.value for league in SAMPLES], default="nfl")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        if args.command == "run":
            run()
        else:
            demo(League(args.league))
    except InvalidSettings as error:
        sys.exit(f"Check your settings (see README.md). {error}")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
