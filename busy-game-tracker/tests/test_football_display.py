import unittest
from datetime import datetime, timezone

from busy_game import football_display
from busy_game.fonts import DIGITS, LARGE_DIGITS, LETTERS, SMALL, text_pattern
from busy_game.football import FootballState, Possession, Side
from busy_game.football_display import (
    BALL_Y,
    BROWN,
    CLOCK,
    CLOCK_Y,
    FIELD_Y,
    FIRST_DOWN,
    LINE_Y,
    PERIOD,
    PERIOD_AHEAD,
    PERIOD_Y,
    RED_ZONE,
    SCRIMMAGE,
    TURF,
    WHITE,
)
from busy_game.frame import WIDTH
from busy_game.games import Game, League, Status, Team
from busy_game.teams import TEAMS

GOLD = "#FFB612"
BLUE = "#468CFF"
KICKOFF = datetime(2027, 1, 3, 18, tzinfo=timezone.utc)


def game(side=None, yards_to_score=0, down=1, to_go=10, period=1, seconds_left=900):
    possession = Possession(side, yards_to_score, down, to_go) if side else None
    state = FootballState(17, 24, period, seconds_left, possession)
    return Game(League.NFL, Team("WSH", GOLD), Team("DAL", BLUE), KICKOFF, Status.LIVE, state)


def render(game):
    return football_display.render(game)[0]


def columns(frame, color):
    ball_rows = frame.rows[BALL_Y : BALL_Y + 5]
    return [x for x in range(WIDTH) if any(row[x] == color for row in ball_rows)]


def shows(frame, text, color, y):
    pattern = text_pattern(SMALL, text)
    width = len(pattern[0])
    lit = [[pixel == color for pixel in row] for row in frame.rows[y : y + len(pattern)]]
    expected = [[key == "#" for key in line] for line in pattern]
    return any([row[x : x + width] for row in lit] == expected for x in range(WIDTH - width + 1))


class DisplayTests(unittest.TestCase):
    def test_home_moves_left_as_it_gains_yards(self):
        far, near = (columns(render(game(Side.HOME, yards)), BROWN) for yards in (60, 20))
        self.assertLess(max(near), min(far))

    def test_away_moves_right_as_it_gains_yards(self):
        far, near = (columns(render(game(Side.AWAY, yards)), BROWN) for yards in (60, 20))
        self.assertGreater(min(near), max(far))

    def test_arrow_leads_the_ball_in_the_color_of_the_team_that_has_it(self):
        left = render(game(Side.HOME, 40))
        self.assertLess(max(columns(left, GOLD)), min(columns(left, BROWN)))
        self.assertEqual(columns(left, BLUE), [])
        right = render(game(Side.AWAY, 40))
        self.assertGreater(min(columns(right, BLUE)), max(columns(right, BROWN)))
        self.assertEqual(columns(right, GOLD), [])

    def test_ball_stays_put_on_a_turnover(self):
        before, after = render(game(Side.HOME, 40)), render(game(Side.AWAY, 60))
        self.assertEqual(columns(before, BROWN), columns(after, BROWN))

    def test_ball_and_arrow_fit_at_both_goal_lines(self):
        for side, color in ((Side.HOME, GOLD), (Side.AWAY, BLUE)):
            for yards in (0, 100):
                with self.subTest(side=side, yards=yards):
                    frame = render(game(side, yards))
                    self.assertEqual(len(columns(frame, BROWN)), 7)
                    self.assertEqual(len(columns(frame, color)), 3)

    def test_down_and_distance_is_complete_at_every_yard_line(self):
        for side, color in ((Side.HOME, GOLD), (Side.AWAY, BLUE)):
            for yards in range(1, 100):
                with self.subTest(side=side, yards=yards):
                    frame = render(game(side, yards, down=4, to_go=28))
                    self.assertTrue(shows(frame, "4-28" if yards > 28 else "4-G", WHITE, BALL_Y))
                    self.assertEqual(len(columns(frame, BROWN)), 7)
                    self.assertEqual(len(columns(frame, color)), 3)

    def test_flashes_the_scoring_end_inside_the_25(self):
        for side, color, end in ((Side.HOME, GOLD, slice(0, 21)), (Side.AWAY, BLUE, slice(WIDTH - 21, WIDTH))):
            with self.subTest(side=side):
                steady, red = football_display.render(game(side, 25))
                self.assertEqual(steady, render(game(side, 25)))
                self.assertEqual(steady.rows[FIELD_Y].count(RED_ZONE), 1)
                self.assertEqual(set(red.rows[FIELD_Y][end]), {RED_ZONE, FIRST_DOWN})
                self.assertEqual(set(red.rows[FIELD_Y + 1][end]), {RED_ZONE, FIRST_DOWN})
                self.assertIn(TURF, red.rows[FIELD_Y])
                self.assertNotIn(color, red.rows[FIELD_Y])

    def test_does_not_flash_outside_the_25(self):
        for state in (game(Side.HOME, 26), game(Side.AWAY, 75), game()):
            self.assertEqual(len(football_display.render(state)), 1)

    def test_lines_mark_scrimmage_and_first_down(self):
        for side, toward_goal in ((Side.HOME, -1), (Side.AWAY, 1)):
            for to_go, pixels in ((10, (5, 6)), (1, (1,))):
                with self.subTest(side=side, to_go=to_go):
                    frame = render(game(side, 60, to_go=to_go))
                    ball = columns(frame, BROWN)
                    scrimmage = frame.rows[LINE_Y].index(SCRIMMAGE)
                    self.assertEqual(scrimmage, (min(ball) + max(ball)) // 2)
                    first_down = frame.rows[LINE_Y].index(FIRST_DOWN)
                    self.assertIn((first_down - scrimmage) * toward_goal, pixels)

    def test_no_first_down_line_on_goal_to_go(self):
        frame = render(game(Side.HOME, 8, to_go=8))
        self.assertIn(SCRIMMAGE, frame.rows[LINE_Y])
        self.assertNotIn(FIRST_DOWN, frame.rows[LINE_Y])

    def test_scrimmage_line_rises_above_the_red_flash(self):
        red = football_display.render(game(Side.HOME, 18))[1]
        self.assertEqual(red.rows[LINE_Y].count(SCRIMMAGE), 1)

    def test_goal_to_go(self):
        self.assertTrue(shows(render(game(Side.HOME, 8, down=1, to_go=8)), "1-G", WHITE, BALL_Y))
        self.assertTrue(shows(render(game(Side.HOME, 8, down=3, to_go=2)), "3-2", WHITE, BALL_Y))

    def test_clock(self):
        for seconds, text in ((900, "15:00"), (308, "5:08"), (45, "0:45"), (0, "0:00")):
            with self.subTest(text):
                self.assertTrue(shows(render(game(seconds_left=seconds)), text, CLOCK, CLOCK_Y))

    def test_one_bar_per_quarter_and_a_solid_bar_in_overtime(self):
        for period, lit, ahead in ((1, 3, 9), (4, 12, 0), (5, 15, 0), (6, 15, 0)):
            with self.subTest(period=period):
                row = render(game(period=period)).rows[PERIOD_Y]
                self.assertEqual((row.count(PERIOD), row.count(PERIOD_AHEAD)), (lit, ahead))

    def test_no_ball_or_arrow_without_possession(self):
        frame = render(game())
        self.assertEqual(columns(frame, BROWN) + columns(frame, GOLD) + columns(frame, BLUE), [])

    def test_every_team_name_leaves_room_for_the_clock(self):
        for team in TEAMS[League.NFL].values():
            with self.subTest(team.abbreviation):
                self.assertLessEqual(len(text_pattern(LETTERS, team.abbreviation)[0]), 15)

    def test_team_colors_are_bright_enough(self):
        for teams in TEAMS.values():
            for team in teams.values():
                with self.subTest(team.abbreviation):
                    self.assertGreaterEqual(max(bytes.fromhex(team.color[1:])), 180)

    def test_glyphs_are_rectangular(self):
        for font, height in ((LETTERS, 5), (DIGITS, 7), (LARGE_DIGITS, 9), (SMALL, 5)):
            for character, glyph in font.items():
                with self.subTest(character):
                    self.assertEqual(len(glyph), height)
                    self.assertEqual(len({len(line) for line in glyph}), 1)


if __name__ == "__main__":
    unittest.main()
