import unittest

from busy_spire.frame import BLACK, HEIGHT, WIDTH
from busy_spire.party import BlockSource, Character, ExtraBlock, Player, Traveler
from busy_spire.party_display import (
    AWAITED_CYCLE,
    BLOCK,
    BLOCK_Y,
    BORDERS,
    DAMAGE_DEALT,
    DAMAGE_DEALT_Y,
    EXTRA_BLOCK,
    GOLD,
    GOLD_Y,
    HP_LOSS,
    HP_LOSS_Y,
    MAX_GOLD,
    SHIELD_COLOR,
    SKULL_FLASH,
    SWORD_COLOR,
    border_path,
    faint,
    render,
)
from busy_spire.pixels import COIN, DAGGER, SHIELD, SKULL, SWORD, number_pattern

SECTION = WIDTH // 4


def section(flash_step=0, **changes):
    values = {"character": Character.SILENT, "hp": 50, "max_hp": 100, "block": 5, "hp_loss": 8, **changes}
    picture = render([Player(**values)] * 4, flash_step)
    return [row[:SECTION] for row in picture.rows]


def gauge(flash_step=0, **changes):
    rows = section(flash_step, **changes)
    return [rows[y][x] for x, y in border_path(0, SECTION)]


def drawn(rows, y, color):
    lines = [[pixel == color for pixel in row[1:-1]] for row in rows[y : y + 5]]
    columns = [x for x in range(SECTION - 2) if any(line[x] for line in lines)]
    if not columns:
        return []
    return ["".join("#" if on else "." for on in line[columns[0] : columns[-1] + 1]) for line in lines]


def travel_rows(flash_step=0, players=4, **changes):
    values = {"character": Character.SILENT, "hp": 50, "max_hp": 100, "gold": 187, "damage_dealt": 2345, **changes}
    return render([Traveler(**values)] * players, flash_step).rows


class TravelDisplayTests(unittest.TestCase):
    def test_shows_gold_above_damage_dealt(self):
        for value in (7, 99, 187, 1045, 9999):
            with self.subTest(value=value):
                rows = [row[:SECTION] for row in travel_rows(gold=value, damage_dealt=value)]
                self.assertEqual(drawn(rows, GOLD_Y, GOLD), number_pattern(value))
                self.assertEqual(drawn(rows, DAMAGE_DEALT_Y, DAMAGE_DEALT), number_pattern(value))

    def test_damage_that_does_not_fit_is_shown_in_thousands(self):
        rows = [row[:SECTION] for row in travel_rows(damage_dealt=12999)]
        self.assertEqual(drawn(rows, DAMAGE_DEALT_Y, DAMAGE_DEALT), number_pattern("12K"))

    def test_up_to_three_players_get_a_coin_and_a_dagger(self):
        for players in (1, 2, 3):
            with self.subTest(players=players):
                rows = travel_rows(players=players, gold=0, damage_dealt=0)
                left = (WIDTH // players - 20) // 2
                for y, pattern in ((GOLD_Y, COIN), (DAMAGE_DEALT_Y, DAGGER)):
                    icon = ["".join(".#"[pixel != BLACK] for pixel in row[left : left + len(pattern[0])]) for row in rows[y : y + 5]]
                    self.assertEqual(icon, [line.replace("o", "#") for line in pattern])

    def test_gold_that_does_not_fit_shows_the_most_that_does(self):
        self.assertEqual(travel_rows(gold=MAX_GOLD + 1), travel_rows(gold=MAX_GOLD))

    def test_border_keeps_showing_hp_while_awaited(self):
        bold = BORDERS[Character.SILENT]
        for step in (0, 1):
            with self.subTest(step=step):
                rows = travel_rows(step, is_awaited=True)
                self.assertEqual([rows[y][x] for x, y in border_path(0, SECTION)], [bold] * 32 + [faint(bold)] * 32)

    def test_only_the_awaited_section_flashes(self):
        party = [Traveler(Character.SILENT, 50, 100, 187, 2345, is_awaited=index == 2) for index in range(4)]
        steady, flashed = render(party, 0).rows, render(party, 1).rows
        changed = {x // SECTION for y in range(HEIGHT) for x in range(WIDTH) if steady[y][x] != flashed[y][x]}
        self.assertEqual(changed, {2})
        left = 2 * SECTION
        self.assertEqual(flashed[1][left + 1 : left + SECTION - 1], [BORDERS[Character.SILENT]] * (SECTION - 2))
        rows = [row[left : left + SECTION] for row in flashed]
        self.assertEqual(drawn(rows, GOLD_Y, BLACK), number_pattern(187))


class PartyDisplayTests(unittest.TestCase):
    def test_sections_split_the_bar_evenly_in_order(self):
        characters = [Character.DEFECT, Character.NECROBINDER, Character.IRONCLAD, Character.SILENT]
        for size in (1, 2, 3, 4):
            with self.subTest(size=size):
                party = [Player(character, hp=50, max_hp=50, block=5, hp_loss=0) for character in characters[:size]]
                expected = [BORDERS[character] for character in characters[:size] for _ in range(WIDTH // size)]
                rows = render(party).rows
                self.assertEqual(rows[0], expected)
                self.assertEqual(rows[HEIGHT - 1], expected)

    def test_smaller_parties_center_the_four_player_layout(self):
        player = Player(Character.SILENT, hp=50, max_hp=100, block=12, hp_loss=8)
        expected = [row[1:-1] for row in section(block=12, hp_loss=8)[1:-1]]
        for size in (1, 2, 3):
            width = WIDTH // size
            left = (width - SECTION) // 2
            for index in range(size):
                with self.subTest(size=size, index=index):
                    start = index * width + left
                    rows = render([player] * size).rows[1:-1]
                    self.assertEqual([row[start + 1 : start + SECTION - 1] for row in rows], expected)

    def test_border_runs_counter_clockwise_from_the_bottom_left(self):
        path = border_path(0, SECTION)
        right, bottom = SECTION - 1, HEIGHT - 1
        corners = [path.index(corner) for corner in ((0, bottom), (right, bottom), (right, 0), (0, 0))]
        self.assertEqual(corners, sorted(corners))
        self.assertEqual(path[0], (0, bottom))
        self.assertEqual(len(set(path)), 2 * (SECTION + HEIGHT) - 4)

    def test_border_shows_hp_and_flashes_what_will_be_lost(self):
        bold = BORDERS[Character.SILENT]
        cases = [
            ("no loss", {"hp": 32, "hp_loss": 0}, 32, 32),
            ("some loss", {"hp": 32, "hp_loss": 8}, 32, 24),
            ("fatal", {"hp": 8, "hp_loss": 20, "is_dying": True}, 8, 0),
            ("fatal but revived", {"hp": 8, "hp_loss": 20}, 8, 1),
            ("smaller than a pixel", {"hp": 640, "max_hp": 640, "hp_loss": 1}, 64, 63),
        ]
        for name, changes, current, remaining in cases:
            for step, lit in enumerate((current, remaining)):
                with self.subTest(name, step=step):
                    expected = [bold] * lit + [faint(bold)] * (64 - lit)
                    self.assertEqual(gauge(step, **{"max_hp": 64, **changes}), expected)

    def test_shows_a_shield_with_block_and_a_sword_with_hp_loss(self):
        rows = section(block=12, hp_loss=8)
        self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), SHIELD)
        self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), number_pattern(12))
        self.assertEqual(drawn(rows, HP_LOSS_Y, SWORD_COLOR), SWORD)
        self.assertEqual(drawn(rows, HP_LOSS_Y, HP_LOSS), number_pattern(8))

    def test_a_dead_player_has_an_empty_border_and_no_skull(self):
        for step in (0, 1):
            with self.subTest(step=step):
                dead = {"hp": 0, "block": 0, "hp_loss": 0}
                self.assertEqual(set(gauge(step, **dead)), {faint(BORDERS[Character.SILENT])})
                self.assertEqual(drawn(section(step, **dead), HP_LOSS_Y, SWORD_COLOR), SWORD)

    def test_extra_block_is_shown_beside_block_for_any_character(self):
        for source in BlockSource:
            with self.subTest(source):
                rows = section(character=Character.IRONCLAD, block=15, extra_block=(ExtraBlock(source, 37),))
                self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), number_pattern(15))
                self.assertEqual(drawn(rows, BLOCK_Y, EXTRA_BLOCK[source]), number_pattern(37))
                self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), [])

    def test_several_sources_are_added_in_the_color_of_the_largest(self):
        rows = section(extra_block=(ExtraBlock(BlockSource.OSTY, 4), ExtraBlock(BlockSource.FROST, 6)))
        self.assertEqual(drawn(rows, BLOCK_Y, EXTRA_BLOCK[BlockSource.FROST]), number_pattern(10))

    def test_shows_a_shield_without_extra_block(self):
        rows = section(character=Character.DEFECT, block=6)
        self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), SHIELD)

    def test_shows_the_total_when_both_numbers_do_not_fit(self):
        rows = section(block=15, extra_block=(ExtraBlock(BlockSource.OSTY, 120),))
        self.assertEqual(drawn(rows, BLOCK_Y, SHIELD_COLOR), SHIELD)
        self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), number_pattern(135))

    def test_skull_replaces_the_sword_only_when_the_player_would_die(self):
        self.assertEqual(drawn(section(hp=8, hp_loss=8), HP_LOSS_Y, SWORD_COLOR), SWORD)
        for step, color in enumerate(SKULL_FLASH * 2):
            with self.subTest(step=step):
                self.assertEqual(drawn(section(step, hp=8, hp_loss=8, is_dying=True), HP_LOSS_Y, color), SKULL)

    def test_the_last_player_to_end_their_turn_lights_up_for_two_seconds_in_six(self):
        background = BORDERS[Character.SILENT]
        for step in range(2 * AWAITED_CYCLE):
            with self.subTest(step=step):
                rows = section(step, block=12, hp_loss=8, is_awaited=True)
                is_lit = step % 12 >= 8
                self.assertEqual(rows[1][1], background if is_lit else BLACK)
                self.assertEqual(drawn(rows, BLOCK_Y, BLOCK), [] if is_lit else number_pattern(12))
                self.assertEqual(gauge(step, is_awaited=True), gauge(step))

    def test_three_digit_hp_loss_keeps_the_skull(self):
        rows = section(hp=50, hp_loss=188, is_dying=True)
        self.assertEqual(drawn(rows, HP_LOSS_Y, SKULL_FLASH[0]), SKULL)
        self.assertEqual(drawn(rows, HP_LOSS_Y, HP_LOSS), number_pattern(188))


if __name__ == "__main__":
    unittest.main()
