"""Lays out a basketball game, home on the left."""

from .fonts import DIGITS, LARGE_DIGITS, LETTERS, SMALL, clock_pattern, text_pattern
from .frame import WIDTH, Frame

LEADING = "#FFFFFF"
TRAILING = "#D9D9D9"
CLOCK = "#A0A0A0"
PERIOD = "#FF9F40"

NAME_Y = 0
PERIOD_Y = 0
SCORE_Y = 7
CLOCK_Y = 8
REGULATION_PERIODS = 4


def render(game):
    frame = Frame()
    state = game.state
    _draw_team(frame, game.home, state.home_score, state.away_score, on_left=True)
    _draw_team(frame, game.away, state.away_score, state.home_score, on_left=False)
    _draw_centered(frame, text_pattern(SMALL, _period_label(state.period)), PERIOD_Y, PERIOD)
    _draw_centered(frame, clock_pattern(DIGITS, state.seconds_left), CLOCK_Y, CLOCK)
    return [frame]


def _draw_team(frame, team, score, opponent_score, on_left):
    name = text_pattern(LETTERS, team.abbreviation)
    digits = text_pattern(LARGE_DIGITS, str(score))
    score_color = TRAILING if score < opponent_score else LEADING
    frame.stamp(name, 0 if on_left else WIDTH - len(name[0]), NAME_Y, {"#": team.color})
    frame.stamp(digits, 0 if on_left else WIDTH - len(digits[0]), SCORE_Y, {"#": score_color})


def _draw_centered(frame, pattern, y, color):
    frame.stamp(pattern, (WIDTH - len(pattern[0])) // 2, y, {"#": color})


def _period_label(period):
    overtime = period - REGULATION_PERIODS
    if overtime <= 0:
        return f"Q{period}"
    return "OT" if overtime == 1 else f"{overtime}OT"
