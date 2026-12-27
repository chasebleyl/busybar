import logging
from datetime import timedelta

from .bar import start_label
from .http import NETWORK_ERRORS
from .microsoft import CalendarUnavailable, SignInRequired
from .reminders import current_alert

CALENDAR_INTERVAL = timedelta(minutes=3)
REDRAW_INTERVAL = timedelta(seconds=60)
DRAW_REFUSED = 409

log = logging.getLogger("busy_meetings")


class Notifier:
    """Keeps one bar in step with one calendar."""

    def __init__(self, name, calendar, bar, notify_mac):
        self.name = name
        self.calendar = calendar
        self.bar = bar
        self.notify_mac = notify_mac
        self.announced = None
        self.events = []
        self.next_fetch = None
        self.sign_in_warned = False
        self.shown = None
        self.redraw_at = None
        self.last_problem = None

    def tick(self, now):
        if self.next_fetch is None or now >= self.next_fetch:
            self.next_fetch = now + CALENDAR_INTERVAL
            self._fetch()
        try:
            self._update_bar(now)
        except NETWORK_ERRORS as error:
            self._report(f"bar unreachable over {self.bar.route}: {error}")

    def _fetch(self):
        try:
            events = self.calendar.upcoming_events()
            if events != self.events:
                log.info("%s: %d upcoming reminders", self.name, len(events))
            self.events = events
            self.sign_in_warned = False
        except SignInRequired as error:
            log.error("%s: Microsoft sign-in needed: %s", self.name, error)
            if not self.sign_in_warned:
                self._warn_sign_in()
        except (CalendarUnavailable, *NETWORK_ERRORS) as error:
            log.warning("%s: calendar unavailable, using last known events: %s", self.name, error)

    def _warn_sign_in(self):
        try:
            self.sign_in_warned = self.bar.show_sign_in_needed() == 200
        except NETWORK_ERRORS as error:
            self._report(f"bar unreachable over {self.bar.route}: {error}")

    def _update_bar(self, now):
        alert = current_alert(self.events, now)
        if alert is None:
            if self.shown:
                self.bar.clear()
                self.shown = self.redraw_at = None
            return

        if alert != self.shown:
            if self.shown:
                self.bar.clear()
            self.shown = alert
            self.redraw_at = now
            self._chime()

        if now >= self.redraw_at:
            status = self.bar.show(alert)
            if status == 200:
                self.announced = alert.event
                self.redraw_at = now + REDRAW_INTERVAL
                self._report(None)
            else:
                self._report(f"bar did not accept the alert (HTTP {status}), retrying")
                if status == DRAW_REFUSED and self.announced != alert.event:
                    self.announced = alert.event
                    self._notify_mac(alert)

    def _chime(self):
        try:
            self.bar.chime()
        except NETWORK_ERRORS:
            log.warning("%s: could not play the chime", self.name)

    def _notify_mac(self, alert):
        when = "Starting now" if alert.started else f"Starts at {start_label(alert.event)}"
        if self.notify_mac(alert.event.title, when):
            log.info("%s: sent a Mac notification instead", self.name)
        else:
            log.warning("%s: could not send a Mac notification", self.name)

    def _report(self, problem):
        if problem and problem != self.last_problem:
            log.warning("%s: %s", self.name, problem)
        self.last_problem = problem
