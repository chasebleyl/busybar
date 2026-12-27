import unittest

from busy_spire.frame import HEIGHT, WIDTH
from busy_spire.idle_display import EMBER_CYCLE, render_idle


class IdleDisplayTests(unittest.TestCase):
    def test_every_step_fits_the_screen_and_the_picture_format(self):
        for step in range(EMBER_CYCLE * 2):
            with self.subTest(step=step):
                frame = render_idle(step)
                self.assertEqual({len(row) for row in frame.rows}, {WIDTH})
                self.assertEqual(len(frame.rows), HEIGHT)
                # The format has one printable character per color, starting from "a".
                self.assertLessEqual(len({color for row in frame.rows for color in row}), 26)


if __name__ == "__main__":
    unittest.main()
