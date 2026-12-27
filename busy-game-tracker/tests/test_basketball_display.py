import unittest
from datetime import datetime, timezone

from busy_game.basketball import BasketballState
from busy_game.basketball_display import CLOCK, LEADING, PERIOD, SCORE_Y, TRAILING, render
from busy_game.fonts import SMALL, text_pattern
from busy_game.frame import BLACK, HEIGHT, WIDTH
from busy_game.games import Game, League, Status
from busy_game.teams import TEAMS

NBA = TEAMS[League.NBA]


def frame(home_score=98, away_score=104, period=4, seconds_left=308, home="CLE", away="WAS"):
    state = BasketballState(home_score, away_score, period, seconds_left)
    tipoff = datetime(2026, 12, 27, 23, tzinfo=timezone.utc)
    return render(Game(League.NBA, NBA[home], NBA[away], tipoff, Status.LIVE, state))[0]


def columns(picture, color, top=0, bottom=HEIGHT):
    return [x for x in range(WIDTH) if any(row[x] == color for row in picture.rows[top:bottom])]


class BasketballDisplayTests(unittest.TestCase):
    def test_only_the_trailing_score_is_dimmed(self):
        away_leads = frame(98, 104)
        self.assertLess(max(columns(away_leads, TRAILING)), min(columns(away_leads, LEADING)))
        home_leads = frame(104, 98)
        self.assertLess(max(columns(home_leads, LEADING)), min(columns(home_leads, TRAILING)))

    def test_neither_score_is_dimmed_when_tied(self):
        self.assertEqual(columns(frame(88, 88), TRAILING), [])

    def test_period_labels(self):
        for period, label in ((1, "Q1"), (4, "Q4"), (5, "OT"), (6, "2OT")):
            with self.subTest(label):
                pattern = text_pattern(SMALL, label)
                lit = columns(frame(period=period), PERIOD)
                left = (WIDTH - len(pattern[0])) // 2
                rows = frame(period=period).rows[: len(pattern)]
                drawn = ["".join("#" if x in lit and row[x] == PERIOD else "." for x in range(WIDTH)) for row in rows]
                self.assertEqual([line[left : left + len(pattern[0])] for line in drawn], pattern)

    def test_widest_scores_stay_clear_of_the_clock(self):
        picture = frame(200, 188, seconds_left=720)
        clock = columns(picture, CLOCK)
        home, away = columns(picture, LEADING, SCORE_Y), columns(picture, TRAILING, SCORE_Y)
        self.assertGreater(min(clock) - max(home), 3)
        self.assertGreater(min(away) - max(clock), 3)

    def test_every_team_name_stays_clear_of_the_longest_period_label(self):
        for abbreviation in NBA:
            with self.subTest(abbreviation):
                picture = frame(period=6, home=abbreviation, away=abbreviation)
                label = columns(picture, PERIOD, 0, 5)
                names = columns(picture, NBA[abbreviation].color, 0, 5)
                self.assertTrue(all(x < min(label) - 2 or x > max(label) + 2 for x in names))
                self.assertTrue(all(pixel == BLACK for pixel in picture.rows[5]))


if __name__ == "__main__":
    unittest.main()
