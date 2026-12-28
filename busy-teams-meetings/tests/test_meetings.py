import unittest
from datetime import datetime, timedelta, timezone

from busy_meetings.bar import start_label
from busy_meetings.microsoft import CalendarUnavailable, SignInRequired
from busy_meetings.notifier import Notifier
from busy_meetings.reminders import Event, current_alert, display_text, parse_event

START = datetime(2026, 12, 28, 16, 0, tzinfo=timezone.utc)


def meeting(id="a", minutes=5, start=START):
    return Event(id, "Standup", start, timedelta(minutes=minutes))


def at(**offset):
    return START + timedelta(**offset)


def raw(**changes):
    return {
        "id": "a",
        "subject": "Standup",
        "start": {"dateTime": "2026-12-28T16:00:00.0000000", "timeZone": "UTC"},
        "isAllDay": False,
        "isCancelled": False,
        "isReminderOn": True,
        "reminderMinutesBeforeStart": 15,
        "responseStatus": {"response": "accepted"},
        **changes,
    }


class ParseTests(unittest.TestCase):
    def test_reads_start_and_reminder(self):
        self.assertEqual(parse_event(raw()), meeting(minutes=15))

    def test_skips_events_that_should_not_remind(self):
        for change in (
            {"isReminderOn": False},
            {"isAllDay": True},
            {"isCancelled": True},
            {"responseStatus": {"response": "declined"}},
        ):
            with self.subTest(change):
                self.assertIsNone(parse_event(raw(**change)))

    def test_title_is_printable_ascii(self):
        self.assertEqual(display_text("Caf\u00e9 \u2013 \u201cQ1\u201d\n\U0001f680 plan"), 'Cafe - "Q1" plan')
        self.assertEqual(display_text("\u4f1a\u8b70"), "Meeting")
        self.assertEqual(display_text(None), "Meeting")


class AlertTests(unittest.TestCase):
    def test_follows_each_events_own_reminder(self):
        self.assertIsNone(current_alert([meeting(minutes=5)], at(minutes=-6)))
        self.assertFalse(current_alert([meeting(minutes=5)], at(minutes=-5)).started)
        self.assertFalse(current_alert([meeting(minutes=15)], at(minutes=-15)).started)

    def test_marks_started_then_ends(self):
        self.assertTrue(current_alert([meeting()], START).started)
        self.assertIsNone(current_alert([meeting()], at(seconds=60)))

    def test_long_reminder_is_brief(self):
        day_before = meeting(minutes=1440)
        self.assertIsNotNone(current_alert([day_before], at(days=-1)))
        self.assertIsNone(current_alert([day_before], at(days=-1, seconds=60)))

    def test_every_reminder_length_alerts_in_the_final_minute_and_at_start(self):
        for minutes in (0, 1, 5, 60, 1440):
            with self.subTest(minutes=minutes):
                events = [meeting(minutes=minutes)]
                final = current_alert(events, at(minutes=-1))
                self.assertTrue(final.final_minute)
                self.assertTrue(final.counts_down)
                started = current_alert(events, START)
                self.assertTrue(started.started)
                self.assertFalse(started.final_minute)

    def test_earliest_meeting_wins(self):
        later = meeting("b", minutes=30, start=at(minutes=10))
        self.assertEqual(current_alert([later, meeting()], at(minutes=-1)).event.id, "a")


class StartLabelTests(unittest.TestCase):
    def test_shows_local_time_and_adds_day_for_long_reminders(self):
        local_start = datetime(2026, 12, 28, 9, 5).astimezone(timezone.utc)
        soon = meeting(start=local_start)
        day_before = meeting(minutes=1440, start=local_start)
        for event, before_start, label in (
            (soon, timedelta(minutes=5), "9:05 AM"),
            (day_before, timedelta(days=1), "Mon 9:05 AM"),
            (day_before, timedelta(minutes=1), "9:05 AM"),
        ):
            with self.subTest(label=label, before_start=before_start):
                self.assertEqual(start_label(current_alert([event], local_start - before_start)), label)


class FakeCalendar:
    def __init__(self, *results):
        self.results = list(results)

    def upcoming_events(self):
        result = self.results.pop(0) if len(self.results) > 1 else self.results[0]
        if isinstance(result, Exception):
            raise result
        return result


class FakeBar:
    route = "test"

    def __init__(self):
        self.calls = []
        self.status = 200
        self.offline = False

    def _call(self, name):
        if self.offline:
            raise ConnectionError("offline")
        self.calls.append(name)
        return self.status

    def show(self, alert):
        return self._call("now" if alert.started else "countdown")

    def show_sign_in_needed(self):
        return self._call("sign-in")

    def chime(self):
        return self._call("chime")

    def clear(self):
        return self._call("clear")


class NotifierTests(unittest.TestCase):
    def setUp(self):
        self.bar = FakeBar()
        self.mac = []

    def notifier(self, *results):
        return Notifier("test", FakeCalendar(*results), self.bar, self.notify_mac)

    def notify_mac(self, title, body):
        self.mac.append(title)
        return True

    def test_countdown_then_now_then_clear(self):
        notifier = self.notifier([meeting()])
        for now in (at(minutes=-5), at(minutes=-5, seconds=2), START, at(seconds=61), at(seconds=63)):
            notifier.tick(now)
        self.assertEqual(self.bar.calls, ["chime", "countdown", "clear", "chime", "now", "clear"])

    def test_chimes_at_reminder_one_minute_before_and_start(self):
        notifier = self.notifier([meeting()])
        chimed_at = []
        for second in range(-300, 62, 2):
            chimes = self.bar.calls.count("chime")
            notifier.tick(at(seconds=second))
            if self.bar.calls.count("chime") > chimes:
                chimed_at.append(second)
        self.assertEqual(chimed_at, [-300, -60, 0])

    def test_retries_while_bar_refuses_without_repeating_chime(self):
        notifier = self.notifier([meeting()])
        self.bar.status = 409
        notifier.tick(at(minutes=-5))
        notifier.tick(at(minutes=-5, seconds=2))
        self.bar.status = 200
        notifier.tick(at(minutes=-5, seconds=4))
        notifier.tick(at(minutes=-5, seconds=6))
        self.assertEqual(self.bar.calls, ["chime", "countdown", "countdown", "countdown"])

    def test_notifies_mac_once_per_meeting_when_bar_refuses(self):
        notifier = self.notifier([meeting()])
        self.bar.status = 409
        for now in (at(minutes=-5), at(minutes=-4), START, at(seconds=10)):
            notifier.tick(now)
        self.assertEqual(self.mac, ["Standup"])

    def test_no_mac_notification_once_shown_on_bar(self):
        notifier = self.notifier([meeting()])
        notifier.tick(at(minutes=-5))
        self.bar.status = 409
        notifier.tick(at(minutes=-3))
        notifier.tick(START)
        self.assertEqual(self.mac, [])

    def test_recovers_when_bar_comes_back(self):
        notifier = self.notifier([meeting()])
        self.bar.offline = True
        notifier.tick(at(minutes=-5))
        self.bar.offline = False
        notifier.tick(at(minutes=-4))
        self.assertIn("countdown", self.bar.calls)

    def test_keeps_last_events_when_calendar_fails(self):
        notifier = self.notifier([meeting()], CalendarUnavailable("HTTP 503"))
        notifier.tick(at(minutes=-10))
        notifier.tick(at(minutes=-5))
        self.assertIn("countdown", self.bar.calls)

    def test_warns_once_when_sign_in_expires(self):
        notifier = self.notifier(SignInRequired("expired"))
        notifier.tick(at(minutes=-20))
        notifier.tick(at(minutes=-10))
        self.assertEqual(self.bar.calls, ["sign-in"])


if __name__ == "__main__":
    unittest.main()
