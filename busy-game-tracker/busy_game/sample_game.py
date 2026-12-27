from datetime import datetime, timezone

from .basketball import BasketballState
from .football import FootballState, Possession, Side
from .games import Game, League, Status
from .teams import TEAMS

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
OVERTIME = 5


def _seconds(clock):
    minutes, seconds = clock.split(":")
    return int(minutes) * 60 + int(seconds)


def _play(score, period, clock, possession=None):
    home_score, away_score = score
    return FootballState(home_score, away_score, period, _seconds(clock), possession)


FOOTBALL = [
    _play((17, 24), 3, "0:52"),
    _play((17, 24), 3, "0:45", Possession(Side.HOME, 75, 1, 10)),
    _play((17, 24), 3, "0:09", Possession(Side.HOME, 68, 2, 3)),
    _play((17, 24), 4, "15:00", Possession(Side.HOME, 59, 1, 10)),
    _play((17, 24), 4, "14:21", Possession(Side.HOME, 40, 1, 10)),
    _play((17, 24), 4, "13:40", Possession(Side.HOME, 42, 2, 12)),
    _play((17, 24), 4, "12:58", Possession(Side.HOME, 22, 1, 10)),
    _play((17, 24), 4, "12:15", Possession(Side.HOME, 9, 1, 9)),
    _play((17, 24), 4, "11:37", Possession(Side.HOME, 2, 2, 2)),
    _play((24, 24), 4, "11:32"),
    _play((24, 24), 4, "2:00", Possession(Side.AWAY, 70, 1, 10)),
    _play((24, 24), 4, "1:21", Possession(Side.AWAY, 64, 2, 4)),
    _play((24, 24), 4, "0:38", Possession(Side.AWAY, 45, 1, 10)),
    _play((24, 24), 4, "0:04", Possession(Side.AWAY, 48, 2, 13)),
    _play((24, 24), OVERTIME, "10:00"),
    _play((24, 24), OVERTIME, "9:54", Possession(Side.HOME, 52, 1, 10)),
    _play((24, 24), OVERTIME, "9:12", Possession(Side.HOME, 41, 1, 10)),
    _play((24, 24), OVERTIME, "8:30", Possession(Side.HOME, 34, 4, 3)),
    _play((27, 24), OVERTIME, "8:25"),
]


BASKETBALL = [
    BasketballState(home_score, away_score, period, _seconds(clock))
    for home_score, away_score, period, clock in (
        (0, 0, 1, "12:00"),
        (8, 11, 1, "8:42"),
        (27, 25, 1, "0:00"),
        (54, 61, 2, "0:31"),
        (88, 88, 3, "1:15"),
        (98, 104, 4, "5:08"),
        (109, 110, 4, "0:42"),
        (112, 112, 4, "0:00"),
        (118, 116, OVERTIME, "2:05"),
        (121, 123, OVERTIME, "0:09"),
    )
]

SAMPLES = {
    League.NFL: (TEAMS[League.NFL]["WSH"], TEAMS[League.NFL]["DAL"], FOOTBALL),
    League.NBA: (TEAMS[League.NBA]["WAS"], TEAMS[League.NBA]["BOS"], BASKETBALL),
}


class SampleFeed:
    """Moves to the next moment of a made-up game each time it is asked."""

    def __init__(self, league):
        self.league = league
        self.home, self.away, states = SAMPLES[league]
        self.states = iter(states)

    def games(self, teams):
        state = next(self.states, None)
        status = Status.LIVE if state else Status.OVER
        return [Game(self.league, self.home, self.away, START, status, state)]
