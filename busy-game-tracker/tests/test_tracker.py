import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from busy_game import tracker
from busy_game.football import FootballState
from busy_game.games import Game, League, Status
from busy_game.ports import DisplayUnavailable, FeedUnavailable
from busy_game.schedule import next_check
from busy_game.subscriptions import InvalidSettings, Subscription, load_subscriptions, pick_game
from busy_game.teams import TEAMS

NOW = datetime(2027, 1, 3, 18, tzinfo=timezone.utc)


def at(**offset):
    return NOW + timedelta(**offset)


def game(home="WSH", away="DAL", league=League.NFL, status=Status.LIVE, starts_at=NOW, score=0):
    state = FootballState(score, 0, 1, 900, None) if status is Status.LIVE else None
    return Game(league, TEAMS[league][home], TEAMS[league][away], starts_at, status, state)


def follow(*teams):
    return [Subscription(league, TEAMS[league][abbreviation]) for league, abbreviation in teams]


class SettingsTests(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "teams.json"
            path.write_text(text)
            return load_subscriptions(path)

    def test_keeps_the_ranking_across_leagues(self):
        entries = [{"league": "nba", "team": "WAS"}, {"league": "nfl", "team": "WSH"}]
        self.assertEqual(self.load(json.dumps(entries)), follow((League.NBA, "WAS"), (League.NFL, "WSH")))

    def test_rejects_mistakes(self):
        for text in (
            "{",
            '[{"league": "nfl"}]',
            '[{"league": "nhl", "team": "WSH"}]',
            '[{"league": "nfl", "team": "WAS"}]',
        ):
            with self.subTest(text), self.assertRaises(InvalidSettings):
                self.load(text)


class PickTests(unittest.TestCase):
    def test_highest_ranked_live_game_wins_across_leagues(self):
        football, basketball = game(), game("WAS", "BOS", League.NBA)
        ranked = follow((League.NBA, "WAS"), (League.NFL, "WSH"))
        self.assertEqual(pick_game(ranked, [football, basketball]), basketball)
        self.assertEqual(pick_game(ranked[::-1], [football, basketball]), football)

    def test_skips_games_that_are_not_live(self):
        ranked = follow((League.NFL, "WSH"), (League.NFL, "KC"))
        other = game("SF", "KC")
        self.assertEqual(pick_game(ranked, [game(status=Status.OVER), other]), other)
        self.assertIsNone(pick_game(ranked, [game(status=Status.SCHEDULED)]))

    def test_same_abbreviation_in_another_league_does_not_match(self):
        self.assertIsNone(pick_game(follow((League.NBA, "DAL")), [game()]))


class ScheduleTests(unittest.TestCase):
    def test_checks_often_while_live(self):
        self.assertEqual(next_check([game()], NOW), at(seconds=10))

    def test_waits_for_kickoff_when_it_is_within_the_hour(self):
        soon = game(status=Status.SCHEDULED, starts_at=at(minutes=20))
        self.assertEqual(next_check([soon], NOW), at(minutes=20))

    def test_keeps_checking_a_late_kickoff(self):
        late = game(status=Status.SCHEDULED, starts_at=at(minutes=-5))
        self.assertEqual(next_check([late], NOW), at(seconds=30))

    def test_checks_hourly_otherwise(self):
        tomorrow = game(status=Status.SCHEDULED, starts_at=at(days=1))
        for games in ([], [tomorrow], [game(status=Status.OVER)]):
            with self.subTest(games):
                self.assertEqual(next_check(games, NOW), at(hours=1))


class FakeFeed:
    def __init__(self, *games):
        self.result = list(games)
        self.offline = False
        self.requests = []

    def games(self, teams):
        self.requests.append([team.abbreviation for team in teams])
        if self.offline:
            raise FeedUnavailable("offline")
        return self.result


class FakeDisplay:
    def __init__(self):
        self.calls = []
        self.refusing = False

    def show(self, frame):
        if self.refusing:
            raise DisplayUnavailable("HTTP 409")
        self.calls.append(frame)

    def clear(self):
        self.calls.append("clear")


class TrackerTests(unittest.TestCase):
    def setUp(self):
        renderers = patch.dict(tracker.RENDERERS, {league: lambda game: [game] for league in League})
        renderers.start()
        self.addCleanup(renderers.stop)
        self.display = FakeDisplay()

    def tracker(self, subscriptions, **feeds):
        return tracker.Tracker(subscriptions, {League[name]: feed for name, feed in feeds.items()}, self.display)

    def test_asks_each_league_only_for_followed_teams(self):
        nfl, nba = FakeFeed(), FakeFeed()
        ranked = follow((League.NFL, "WSH"), (League.NBA, "WAS"), (League.NFL, "KC"))
        self.tracker(ranked, NFL=nfl, NBA=nba).tick(NOW)
        self.assertEqual((nfl.requests, nba.requests), ([["WSH", "KC"]], [["WAS"]]))

    def test_does_not_ask_again_before_the_next_check(self):
        feed = FakeFeed(game())
        watching = self.tracker(follow((League.NFL, "WSH")), NFL=feed)
        for seconds in (0, 2, 8, 10):
            watching.tick(at(seconds=seconds))
        self.assertEqual(len(feed.requests), 2)

    def test_higher_ranked_game_takes_over_and_gives_way_when_it_ends(self):
        football, basketball = game(), game("WAS", "BOS", League.NBA)
        nfl, nba = FakeFeed(football), FakeFeed(game("WAS", "BOS", League.NBA, Status.SCHEDULED, at(seconds=40)))
        watching = self.tracker(follow((League.NBA, "WAS"), (League.NFL, "WSH")), NFL=nfl, NBA=nba)
        watching.tick(NOW)
        nba.result = [basketball]
        watching.tick(at(seconds=40))
        nba.result = [game("WAS", "BOS", League.NBA, Status.OVER)]
        watching.tick(at(seconds=50))
        self.assertEqual(self.display.calls, [football, basketball, football])

    def test_alternates_frames_every_two_seconds(self):
        watching = self.tracker(follow((League.NFL, "WSH")), NFL=FakeFeed(game()))
        with patch.dict(tracker.RENDERERS, {League.NFL: lambda game: ["steady", "red"]}):
            for half_seconds in range(12):
                watching.tick(at(seconds=half_seconds / 2))
        self.assertEqual(self.display.calls, ["steady", "red", "steady"])

    def test_clears_once_when_the_game_ends(self):
        feed = FakeFeed(game())
        watching = self.tracker(follow((League.NFL, "WSH")), NFL=feed)
        watching.tick(NOW)
        feed.result = [game(status=Status.OVER)]
        watching.tick(at(seconds=10))
        watching.tick(at(seconds=12))
        self.assertEqual(self.display.calls, [game(), "clear"])

    def test_returns_after_the_bar_refuses(self):
        watching = self.tracker(follow((League.NFL, "WSH")), NFL=FakeFeed(game()))
        self.display.refusing = True
        with self.assertLogs("busy_game", "WARNING") as logs:
            watching.tick(NOW)
            watching.tick(at(seconds=2))
        self.assertEqual(len(logs.output), 1)
        self.display.refusing = False
        watching.tick(at(seconds=4))
        self.assertEqual(self.display.calls, [game()])

    def test_keeps_the_last_score_briefly_when_the_feed_fails(self):
        feed = FakeFeed(game())
        watching = self.tracker(follow((League.NFL, "WSH")), NFL=feed)
        watching.tick(NOW)
        feed.offline = True
        with self.assertLogs("busy_game", "WARNING"):
            watching.tick(at(minutes=4))
            self.assertEqual(self.display.calls, [game(), game()])
            watching.tick(at(minutes=5))
        self.assertEqual(self.display.calls[-1], "clear")


if __name__ == "__main__":
    unittest.main()
