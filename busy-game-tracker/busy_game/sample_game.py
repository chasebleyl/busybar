from .football import FootballGame, Possession, Side, Team

WASHINGTON = Team("WSH", "#FFB612")
DALLAS = Team("DAL", "#468CFF")
OVERTIME = 5


def _game(score, period, clock, possession=None):
    left_score, right_score = score
    minutes, seconds = clock.split(":")
    seconds_left = int(minutes) * 60 + int(seconds)
    return FootballGame(WASHINGTON, DALLAS, left_score, right_score, period, seconds_left, possession)


PLAYS = [
    _game((17, 24), 3, "0:52"),
    _game((17, 24), 3, "0:45", Possession(Side.LEFT, 75, 1, 10)),
    _game((17, 24), 3, "0:09", Possession(Side.LEFT, 68, 2, 3)),
    _game((17, 24), 4, "15:00", Possession(Side.LEFT, 59, 1, 10)),
    _game((17, 24), 4, "14:21", Possession(Side.LEFT, 40, 1, 10)),
    _game((17, 24), 4, "13:40", Possession(Side.LEFT, 42, 2, 12)),
    _game((17, 24), 4, "12:58", Possession(Side.LEFT, 22, 1, 10)),
    _game((17, 24), 4, "12:15", Possession(Side.LEFT, 9, 1, 9)),
    _game((17, 24), 4, "11:37", Possession(Side.LEFT, 2, 2, 2)),
    _game((24, 24), 4, "11:32"),
    _game((24, 24), 4, "2:00", Possession(Side.RIGHT, 70, 1, 10)),
    _game((24, 24), 4, "1:21", Possession(Side.RIGHT, 64, 2, 4)),
    _game((24, 24), 4, "0:38", Possession(Side.RIGHT, 45, 1, 10)),
    _game((24, 24), 4, "0:04", Possession(Side.RIGHT, 48, 2, 13)),
    _game((24, 24), OVERTIME, "10:00"),
    _game((24, 24), OVERTIME, "9:54", Possession(Side.LEFT, 52, 1, 10)),
    _game((24, 24), OVERTIME, "9:12", Possession(Side.LEFT, 41, 1, 10)),
    _game((24, 24), OVERTIME, "8:30", Possession(Side.LEFT, 34, 4, 3)),
    _game((27, 24), OVERTIME, "8:25"),
]


class SampleGame:
    """Moves to the next play each time it is asked."""

    def __init__(self):
        self.plays = iter(PLAYS)

    def current(self):
        return next(self.plays, None)
