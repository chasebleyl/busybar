import argparse
import getpass
import json
import logging
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import keychain
from .bar import BUSY_TOKEN, Bar
from .mac import notify
from .microsoft import Calendar, SignInRequired
from .notifier import Notifier
from .reminders import Event

CONNECTIONS = Path(__file__).resolve().parent.parent / "connections.json"
TICK_SECONDS = 2


def run(notifiers, stop_at=None):
    while stop_at is None or datetime.now(timezone.utc) < stop_at:
        for notifier in notifiers:
            notifier.tick(datetime.now(timezone.utc))
        time.sleep(TICK_SECONDS)


class SampleCalendar:
    def __init__(self, event):
        self.event = event

    def upcoming_events(self):
        return [self.event]


def test_alert(connection):
    now = datetime.now(timezone.utc)
    event = Event("sample", "Sample meeting", now + timedelta(seconds=20), timedelta(minutes=5))
    notifier = Notifier(connection["name"], SampleCalendar(event), Bar(connection["name"]), notify)
    try:
        run([notifier], stop_at=event.start + timedelta(seconds=10))
    finally:
        notifier.bar.clear()


def check(connection):
    events = Calendar(connection).upcoming_events()
    print(f"{connection['name']}: {len(events)} events with reminders, bar over {Bar(connection['name']).route}")
    for event in sorted(events, key=lambda event: event.start)[:5]:
        local = event.start.astimezone()
        print(f"  {local:%a %d %b %H:%M}, reminder {event.reminder.seconds // 60 + event.reminder.days * 1440} min before")


def main():
    parser = argparse.ArgumentParser(prog="busy_meetings", description="Outlook meeting reminders on a BUSY Bar")
    parser.add_argument("command", choices=["sign-in", "set-bar-token", "check", "test-alert", "run"])
    parser.add_argument("--connection", help="name from connections.json (default: all for run, first otherwise)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    connections = json.loads(CONNECTIONS.read_text())
    if args.connection:
        connections = [c for c in connections if c["name"] == args.connection]
        if not connections:
            sys.exit(f"No connection named {args.connection} in {CONNECTIONS.name}")
    connection = connections[0]

    try:
        if args.command == "sign-in":
            Calendar(connection).sign_in()
            print("Signed in")
        elif args.command == "set-bar-token":
            keychain.write(connection["name"], BUSY_TOKEN, getpass.getpass("BUSY Bar API token: ").strip())
            print("Saved. Alerts will now go through BUSY's cloud.")
        elif args.command == "check":
            check(connection)
        elif args.command == "test-alert":
            test_alert(connection)
        else:
            run([Notifier(c["name"], Calendar(c), Bar(c["name"]), notify) for c in connections])
    except SignInRequired as error:
        sys.exit(f"Microsoft sign-in needed: {error}")
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
