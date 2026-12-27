"""Lays out a football game, home on the left.

Each team scores at its own edge, so the ball always moves toward the team that has it. The end a team is about to
score in flashes red.
"""

from .fonts import DIGITS, LETTERS, SMALL, clock_pattern, text_pattern
from .football import Side
from .frame import WIDTH, Frame

WHITE = "#FFFFFF"
BROWN = "#BE5519"
TURF = "#005A19"
MARKER = "#969696"
RED_ZONE = "#FF2020"
RED_ZONE_YARDS = 25
SCRIMMAGE = "#FF2020"
FIRST_DOWN = "#FFE600"
CLOCK = "#A0A0A0"
PERIOD = "#FF9F40"
PERIOD_AHEAD = "#303030"

BALL = ["..BBB..", ".BBBBB.", "BBWWWBB", ".BBBBB.", "..BBB.."]
BALL_REACH = 3
ARROW_LEFT = ["..#", ".##", "###", ".##", "..#"]
ARROW_RIGHT = ["#..", "##.", "###", "##.", "#.."]
ARROW_GAP = 1
DOWN_GAP = 2

NAME_Y = 1
SCORE_Y = 0
SCORE_GAP = 2
CLOCK_Y = 0
PERIOD_Y = 6
PERIOD_BAR = 3
PERIOD_BAR_GAP = 1
REGULATION_PERIODS = 4
BALL_Y = 8
FIELD_Y = 14
FIELD_HEIGHT = 2
LINE_Y = 13
LINE_HEIGHT = 3
END_ZONE = 7
PLAYING_WIDTH = WIDTH - 2 * END_ZONE


def render(game):
    possession = game.state.possession
    if possession and possession.yards_to_score <= RED_ZONE_YARDS:
        return [_draw(game), _draw(game, red_zone=possession.side)]
    return [_draw(game)]


def _draw(game, red_zone=None):
    frame = Frame()
    _draw_teams(frame, game)
    _draw_clock(frame, game)
    _draw_field(frame, game, red_zone)
    if game.state.possession:
        _draw_lines(frame, game.state.possession)
        _draw_ball(frame, game)
        _draw_down(frame, game.state.possession)
    return frame


def _draw_teams(frame, game):
    left_name = text_pattern(LETTERS, game.home.abbreviation)
    right_name = text_pattern(LETTERS, game.away.abbreviation)
    left_score = text_pattern(DIGITS, str(game.state.home_score))
    right_score = text_pattern(DIGITS, str(game.state.away_score))
    right_name_x = WIDTH - len(right_name[0])

    frame.stamp(left_name, 0, NAME_Y, {"#": game.home.color})
    frame.stamp(left_score, len(left_name[0]) + SCORE_GAP, SCORE_Y, {"#": WHITE})
    frame.stamp(right_name, right_name_x, NAME_Y, {"#": game.away.color})
    frame.stamp(right_score, right_name_x - SCORE_GAP - len(right_score[0]), SCORE_Y, {"#": WHITE})


def _draw_clock(frame, game):
    clock = clock_pattern(SMALL, game.state.seconds_left)
    frame.stamp(clock, (WIDTH - len(clock[0])) // 2, CLOCK_Y, {"#": CLOCK})

    step = PERIOD_BAR + PERIOD_BAR_GAP
    width = REGULATION_PERIODS * step - PERIOD_BAR_GAP
    x = (WIDTH - width) // 2
    if game.state.period > REGULATION_PERIODS:
        frame.fill(x, PERIOD_Y, width, 1, PERIOD)
        return
    for index in range(REGULATION_PERIODS):
        frame.fill(x + index * step, PERIOD_Y, PERIOD_BAR, 1, PERIOD if index < game.state.period else PERIOD_AHEAD)


def _draw_field(frame, game, red_zone):
    frame.fill(0, FIELD_Y, END_ZONE, FIELD_HEIGHT, game.home.color)
    frame.fill(END_ZONE, FIELD_Y, PLAYING_WIDTH, FIELD_HEIGHT, TURF)
    frame.fill(WIDTH - END_ZONE, FIELD_Y, END_ZONE, FIELD_HEIGHT, game.away.color)
    if red_zone:
        width = _field_x(RED_ZONE_YARDS) + 1
        frame.fill(0 if red_zone is Side.HOME else WIDTH - width, FIELD_Y, width, FIELD_HEIGHT, RED_ZONE)
    for yards in (25, 50, 75):
        frame.fill(_field_x(yards), FIELD_Y, 1, 1, MARKER)


def _draw_lines(frame, possession):
    scrimmage = _ball_x(possession)
    frame.fill(scrimmage, LINE_Y, 1, LINE_HEIGHT, SCRIMMAGE)
    if _is_goal_to_go(possession):
        return
    toward_goal = -1 if possession.side is Side.HOME else 1
    pixels = max(1, abs(_ball_x(possession, possession.yards_to_first_down) - scrimmage))
    frame.fill(scrimmage + toward_goal * pixels, LINE_Y, 1, LINE_HEIGHT, FIRST_DOWN)


def _draw_ball(frame, game):
    center = _ball_x(game.state.possession)
    if game.state.possession.side is Side.HOME:
        arrow, arrow_x, color = ARROW_LEFT, center - BALL_REACH - ARROW_GAP - len(ARROW_LEFT[0]), game.home.color
    else:
        arrow, arrow_x, color = ARROW_RIGHT, center + BALL_REACH + ARROW_GAP + 1, game.away.color
    frame.stamp(BALL, center - BALL_REACH, BALL_Y, {"B": BROWN, "W": WHITE})
    frame.stamp(arrow, arrow_x, BALL_Y, {"#": color})


def _draw_down(frame, possession):
    distance = "G" if _is_goal_to_go(possession) else possession.yards_to_first_down
    label = text_pattern(SMALL, f"{possession.down}-{distance}")
    width = len(label[0])
    arrow_reach = BALL_REACH + ARROW_GAP + len(ARROW_LEFT[0])
    arrow_is_left = possession.side is Side.HOME
    center = _ball_x(possession)

    left_x = center - (arrow_reach if arrow_is_left else BALL_REACH) - DOWN_GAP - width
    right_x = center + (BALL_REACH if arrow_is_left else arrow_reach) + DOWN_GAP + 1
    fits_behind = right_x + width <= WIDTH if arrow_is_left else left_x >= 0
    x = right_x if arrow_is_left == fits_behind else left_x
    frame.stamp(label, x, BALL_Y, {"#": WHITE})


def _is_goal_to_go(possession):
    return possession.yards_to_first_down >= possession.yards_to_score


def _ball_x(possession, yards_gained=0):
    yards = possession.yards_to_score - yards_gained
    return _field_x(yards if possession.side is Side.HOME else 100 - yards)


def _field_x(yards_from_left):
    return END_ZONE + round(yards_from_left / 100 * (PLAYING_WIDTH - 1))
