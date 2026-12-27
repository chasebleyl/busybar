import unittest

from busy_game.fonts import DIGITS, LETTERS, SMALL, text_pattern
from busy_game.football import FootballGame, Possession, Side, Team
from busy_game.football_display import BALL_Y, BROWN, CLOCK, CLOCK_Y, PERIOD, PERIOD_AHEAD, PERIOD_Y, WHITE, render
from busy_game.frame import WIDTH
from busy_game.ports import DisplayUnavailable
from busy_game.tracker import track

GOLD = "#FFB612"
BLUE = "#468CFF"


def game(side=None, yards_to_score=0, down=1, to_go=10, period=1, seconds_left=900):
    possession = Possession(side, yards_to_score, down, to_go) if side else None
    return FootballGame(Team("WSH", GOLD), Team("DAL", BLUE), 17, 24, period, seconds_left, possession)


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
    def test_left_team_moves_left_as_it_gains_yards(self):
        far, near = (columns(render(game(Side.LEFT, yards)), BROWN) for yards in (60, 20))
        self.assertLess(max(near), min(far))

    def test_right_team_moves_right_as_it_gains_yards(self):
        far, near = (columns(render(game(Side.RIGHT, yards)), BROWN) for yards in (60, 20))
        self.assertGreater(min(near), max(far))

    def test_arrow_leads_the_ball_in_the_color_of_the_team_that_has_it(self):
        left = render(game(Side.LEFT, 40))
        self.assertLess(max(columns(left, GOLD)), min(columns(left, BROWN)))
        self.assertEqual(columns(left, BLUE), [])
        right = render(game(Side.RIGHT, 40))
        self.assertGreater(min(columns(right, BLUE)), max(columns(right, BROWN)))
        self.assertEqual(columns(right, GOLD), [])

    def test_ball_stays_put_on_a_turnover(self):
        before, after = render(game(Side.LEFT, 40)), render(game(Side.RIGHT, 60))
        self.assertEqual(columns(before, BROWN), columns(after, BROWN))

    def test_ball_and_arrow_fit_at_both_goal_lines(self):
        for side, color in ((Side.LEFT, GOLD), (Side.RIGHT, BLUE)):
            for yards in (0, 100):
                with self.subTest(side=side, yards=yards):
                    frame = render(game(side, yards))
                    self.assertEqual(len(columns(frame, BROWN)), 7)
                    self.assertEqual(len(columns(frame, color)), 3)

    def test_down_and_distance_is_complete_at_every_yard_line(self):
        for side, color in ((Side.LEFT, GOLD), (Side.RIGHT, BLUE)):
            for yards in range(1, 100):
                with self.subTest(side=side, yards=yards):
                    frame = render(game(side, yards, down=4, to_go=28))
                    self.assertTrue(shows(frame, "4-28" if yards > 28 else "4-G", WHITE, BALL_Y))
                    self.assertEqual(len(columns(frame, BROWN)), 7)
                    self.assertEqual(len(columns(frame, color)), 3)

    def test_goal_to_go(self):
        self.assertTrue(shows(render(game(Side.LEFT, 8, down=1, to_go=8)), "1-G", WHITE, BALL_Y))
        self.assertTrue(shows(render(game(Side.LEFT, 8, down=3, to_go=2)), "3-2", WHITE, BALL_Y))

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

    def test_glyphs_are_rectangular(self):
        for font, height in ((LETTERS, 5), (DIGITS, 7), (SMALL, 5)):
            for character, glyph in font.items():
                with self.subTest(character):
                    self.assertEqual(len(glyph), height)
                    self.assertEqual(len({len(line) for line in glyph}), 1)


class FakeSource:
    def __init__(self, *games):
        self.games = iter(games)

    def current(self):
        return next(self.games, None)


class FakeDisplay:
    def __init__(self, refusals=0):
        self.refusals = refusals
        self.calls = []

    def show(self, frame):
        if self.refusals:
            self.refusals -= 1
            raise DisplayUnavailable("HTTP 409")
        self.calls.append("show")

    def clear(self):
        self.calls.append("clear")


class TrackerTests(unittest.TestCase):
    def test_shows_each_update_then_clears(self):
        display = FakeDisplay()
        track(FakeSource(game(), game()), display, 0)
        self.assertEqual(display.calls, ["show", "show", "clear"])

    def test_keeps_going_when_the_bar_refuses(self):
        display = FakeDisplay(refusals=1)
        with self.assertLogs("busy_game", "WARNING"):
            track(FakeSource(game(), game()), display, 0)
        self.assertEqual(display.calls, ["show", "clear"])


if __name__ == "__main__":
    unittest.main()
