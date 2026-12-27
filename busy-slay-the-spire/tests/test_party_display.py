import unittest

from busy_spire.frame import HEIGHT, WIDTH
from busy_spire.party import Character, Player
from busy_spire.party_display import (
    BLOCK,
    BLOCK_Y,
    BORDERS,
    COMPANION_BLOCK,
    HP_LOSS,
    HP_LOSS_Y,
    SHIELD_COLOR,
    SKULL_FLASH,
    SWORD_COLOR,
    render,
)
from busy_spire.pixels import SHIELD, SKULL, SWORD, number_pattern

SECTION = WIDTH // 4


def section(flash_step=0, **changes):
    values = {"character": Character.SILENT, "hp": 50, "block": 5, "hp_loss": 8, **changes}
    picture = render([Player(**values)] * 4, flash_step)
    return [row[:SECTION] for row in picture.rows]


def drawn(rows, y, color):
    lines = [[pixel == color for pixel in row[1:-1]] for row in rows[y : y + 5]]
    columns = [x for x in range(SECTION - 2) if any(line[x] for line in lines)]
    if not columns:
        return []
    return ["".join("#" if on else "." for on in line[columns[0] : columns[-1] + 1]) for line in lines]


class PartyDisplayTests(unittest.TestCase):
    def test_sections_split_the_bar_evenly_in_order(self):
        characters = [Character.DEFECT, Character.NECROBINDER, Character.IRONCLAD, Character.SILENT]
        for size in (1, 2, 3, 4):
            with self.subTest(size=size):
                party = [Player(character, hp=50, block=5, hp_loss=8) for character in characters[:size]]
                expected = [BORDERS[character] for character in characters[:size] for _ in range(WIDTH // size)]
                rows = render(party).rows
                self.assertEqual(rows[0], expected)
                self.assertEqual(rows[HEIGHT - 1], expected)

    def test_shows_a_shield_with_block_and_a_sword_with_hp_loss(self):
        rows = section(block=12, hp_loss=8)
        self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), SHIELD)
        self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), number_pattern(12))
        self.assertEqual(drawn(rows, HP_LOSS_Y, SWORD_COLOR), SWORD)
        self.assertEqual(drawn(rows, HP_LOSS_Y, HP_LOSS), number_pattern(8))

    def test_frost_and_osty_are_shown_beside_block(self):
        for character in (Character.DEFECT, Character.NECROBINDER):
            with self.subTest(character):
                rows = section(character=character, block=15, companion_block=37)
                self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), number_pattern(15))
                self.assertEqual(drawn(rows, BLOCK_Y, COMPANION_BLOCK[character]), number_pattern(37))
                self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), [])

    def test_shield_returns_without_frost_or_osty(self):
        rows = section(character=Character.DEFECT, block=6, companion_block=0)
        self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), SHIELD)

    def test_shows_the_total_when_both_numbers_do_not_fit(self):
        rows = section(character=Character.NECROBINDER, block=15, companion_block=120)
        self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), SHIELD)
        self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), number_pattern(135))

    def test_skull_replaces_the_sword_only_when_the_player_would_die(self):
        self.assertEqual(drawn(section(hp=9, hp_loss=8), HP_LOSS_Y, SWORD_COLOR), SWORD)
        for step, color in enumerate(SKULL_FLASH * 2):
            with self.subTest(step=step):
                self.assertEqual(drawn(section(step, hp=8, hp_loss=8), HP_LOSS_Y, color), SKULL)

    def test_three_digit_hp_loss_keeps_the_skull(self):
        rows = section(hp=50, hp_loss=188)
        self.assertEqual(drawn(rows, HP_LOSS_Y, SKULL_FLASH[0]), SKULL)
        self.assertEqual(drawn(rows, HP_LOSS_Y, HP_LOSS), number_pattern(188))


if __name__ == "__main__":
    unittest.main()
