from datetime import datetime, timezone

from .football import FootballState, Possession, Side
from .games import Game, League, Status
from .teams import TEAMS

WASHINGTON = TEAMS[League.NFL]["WSH"]
DALLAS = TEAMS[League.NFL]["DAL"]
KICKOFF = datetime(2026, 1, 1, tzinfo=timezone.utc)
OVERTIME = 5


def _play(score, period, clock, possession=None):
    home_score, away_score = score
    minutes, seconds = clock.split(":")
    seconds_left = int(minutes) * 60 + int(seconds)
    return FootballState(home_score, away_score, period, seconds_left, possession)


PLAYS = [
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


class SampleFeed:
    """Moves to the next play each time it is asked."""

    def __init__(self):
        self.plays = iter(PLAYS)

    def games(self, teams):
        play = next(self.plays, None)
        status = Status.LIVE if play else Status.OVER
        return [Game(League.NFL, WASHINGTON, DALLAS, KICKOFF, status, play)]
