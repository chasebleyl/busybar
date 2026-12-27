import unittest
from datetime import datetime, timezone
from unittest.mock import Mock, patch

from busy_game import espn
from busy_game.basketball import BasketballState
from busy_game.football import FootballState, Possession, Side
from busy_game.games import League, Status
from busy_game.ports import FeedUnavailable
from busy_game.teams import TEAMS

NFL = TEAMS[League.NFL]
NBA = TEAMS[League.NBA]


def event(home="PIT", away="CAR", state="in", clock=809.0, period=1, situation=None):
    return {
        "date": "2026-12-27T18:00Z",
        "status": {"clock": clock, "period": period, "type": {"state": state}},
        "competitions": [
            {
                "competitors": [
                    {"id": "23", "homeAway": "home", "score": "7", "team": {"abbreviation": home}},
                    {"id": "29", "homeAway": "away", "score": "3", "team": {"abbreviation": away}},
                ],
                "situation": situation,
            }
        ],
    }


def situation(**changes):
    return {"down": 3, "distance": 10, "yardLine": 23, "possession": "23", "possessionText": "PIT 23", **changes}


def parse(*events, league=League.NFL, teams=(NFL["CAR"],)):
    return espn.parse_games(league, {"events": list(events)}, teams)


def possession(**changes):
    return parse(event(situation=situation(**changes)))[0].state.possession


class FootballTests(unittest.TestCase):
    def test_reads_a_live_game(self):
        (game,) = parse(event(situation=situation()))
        self.assertEqual((game.home, game.away, game.status), (NFL["PIT"], NFL["CAR"], Status.LIVE))
        self.assertEqual(game.starts_at, datetime(2026, 12, 27, 18, tzinfo=timezone.utc))
        self.assertEqual(game.state, FootballState(7, 3, 1, 809, Possession(Side.HOME, 77, 3, 10)))

    def test_away_team_scores_at_the_home_goal_line(self):
        self.assertEqual(possession(possession="29"), Possession(Side.AWAY, 23, 3, 10))

    def test_uses_the_kickoff_result_until_the_next_snap(self):
        kickoff = {"end": {"team": {"id": "29"}}}
        after_kickoff = possession(possession=None, down=1, yardLine=72, lastPlay=kickoff)
        self.assertEqual(after_kickoff, Possession(Side.AWAY, 72, 1, 10))

    def test_no_possession_between_drives(self):
        self.assertIsNone(possession(down=0, distance=0, yardLine=0))
        self.assertIsNone(possession(down=-1))
        self.assertIsNone(possession(possession=None))
        self.assertIsNone(possession(down=1, yardLine=35, possessionText=None))
        self.assertIsNone(parse(event())[0].state.possession)

    def test_games_that_are_not_live_have_no_state(self):
        for state, status in (("pre", Status.SCHEDULED), ("post", Status.OVER)):
            with self.subTest(state):
                (game,) = parse(event(state=state))
                self.assertEqual((game.status, game.state), (status, None))

    def test_skips_other_teams_and_undecided_opponents(self):
        self.assertEqual(parse(event("NO", "ARI"), event("TBD", "CAR")), [])


class BasketballTests(unittest.TestCase):
    def test_reads_a_live_game_and_translates_team_codes(self):
        (game,) = parse(event("NY", "WSH", clock=24.3, period=5), league=League.NBA, teams=[NBA["WAS"]])
        self.assertEqual((game.home, game.away), (NBA["NYK"], NBA["WAS"]))
        self.assertEqual(game.state, BasketballState(7, 3, 5, 24))


class FeedTests(unittest.TestCase):
    def test_reports_failures_as_unavailable(self):
        for fetch in (Mock(side_effect=TimeoutError()), Mock(return_value={}), Mock(return_value={"events": [{}]})):
            with self.subTest(fetch), patch.object(espn, "_fetch", fetch), self.assertRaises(FeedUnavailable):
                espn.EspnFeed(League.NFL).games([NFL["CAR"]])


if __name__ == "__main__":
    unittest.main()
