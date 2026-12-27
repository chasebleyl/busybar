"""Decides which meeting alert, if any, is due. No network or clock access."""

import unicodedata
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

SHOW_AFTER_START = timedelta(seconds=60)
LONGEST_COUNTDOWN = timedelta(minutes=30)
SHORT_NOTICE = timedelta(seconds=60)


@dataclass(frozen=True)
class Event:
    id: str
    title: str
    start: datetime
    reminder: timedelta


@dataclass(frozen=True)
class Alert:
    event: Event
    started: bool
    until: datetime


def display_text(title):
    """The bar's fonts only cover printable ASCII."""
    dashes_and_quotes = str.maketrans("\u2013\u2014\u2018\u2019\u201c\u201d", "--''\"\"")
    plain = unicodedata.normalize("NFKD", (title or "").translate(dashes_and_quotes))
    ascii_only = "".join(c if " " <= c <= "~" else " " if c.isspace() else "" for c in plain)
    return " ".join(ascii_only.split()) or "Meeting"


def parse_event(raw):
    """Returns None for events that should not trigger a reminder."""
    if not raw.get("isReminderOn") or raw.get("isAllDay") or raw.get("isCancelled"):
        return None
    if (raw.get("responseStatus") or {}).get("response") == "declined":
        return None
    start = datetime.strptime(raw["start"]["dateTime"][:19], "%Y-%m-%dT%H:%M:%S")
    return Event(
        id=raw["id"],
        title=display_text(raw.get("subject")),
        start=start.replace(tzinfo=timezone.utc),
        reminder=timedelta(minutes=raw.get("reminderMinutesBeforeStart") or 0),
    )


def current_alert(events, now):
    due = []
    for event in events:
        fires = event.start - event.reminder
        if event.reminder > LONGEST_COUNTDOWN:
            until = fires + SHORT_NOTICE
        else:
            until = event.start + SHOW_AFTER_START
        if fires <= now < until:
            due.append(Alert(event, started=now >= event.start, until=until))
    return min(due, key=lambda alert: (alert.event.start, alert.event.id), default=None)
