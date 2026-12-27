"""Lays out the party, one equal section per player, in the order given."""

from math import ceil

from .frame import BLACK, HEIGHT, WIDTH, Frame
from .party import BlockSource, Character, Traveler
from .pixels import COIN, SHIELD, SKULL, SWORD, number_pattern

BORDERS = {
    Character.IRONCLAD: "#FF2020",
    Character.SILENT: "#20E000",
    Character.REGENT: "#FF8000",
    Character.NECROBINDER: "#B030FF",
    Character.DEFECT: "#2080FF",
    Character.FOOL: "#FFE000",
    Character.OTHER: "#A0A0A0",
}
FAINT = 0.3
EXTRA_BLOCK = {BlockSource.FROST: "#00E0FF", BlockSource.OSTY: "#FFC060", BlockSource.OTHER: "#C0C0C0"}
BLOCK = "#FFFFFF"
HP_LOSS = "#FF5050"
ZERO = "#606060"
SHIELD_COLOR = "#30A0FF"
SWORD_COLOR = "#FF2020"
SKULL_FLASH = ("#FFFFFF", "#FF2020")
GOLD = "#FFC800"
GLINT = "#FFFFFF"

BLOCK_Y = 2
HP_LOSS_Y = 9
COIN_Y = 3
GOLD_Y = 9
# The most that fits a four-player section.
MAX_GOLD = 9999
BORDER = 1
MIN_GAP = 2
# Smaller parties get wider sections, but the numbers keep their four-player spacing.
CONTENT_WIDTH = WIDTH // 4


def render(players, flash_step=0):
    frame = Frame()
    width = WIDTH // len(players)
    for index, player in enumerate(players):
        x = index * width
        if isinstance(player, Traveler):
            _draw_gold(frame, x, width, player, flash_step)
            _draw_hp_gauge(frame, x, width, player, 0, flash_step)
            continue
        content_x = x + (width - CONTENT_WIDTH) // 2
        _draw_block(frame, content_x, player)
        _draw_hp_loss(frame, content_x, player, SKULL_FLASH[flash_step % len(SKULL_FLASH)])
        _draw_hp_gauge(frame, x, width, player, player.hp_loss, flash_step)
    return frame


def _draw_gold(frame, x, width, player, flash_step):
    coin_color, glint_color = GOLD, GLINT
    number_color = _lit(player.gold, GOLD)
    if player.is_awaited and flash_step % 2:
        background = BORDERS[player.character]
        frame.fill(x + BORDER, BORDER, width - 2 * BORDER, HEIGHT - 2 * BORDER, background)
        coin_color, glint_color, number_color = BLACK, background, BLACK
    number = number_pattern(min(player.gold, MAX_GOLD))
    frame.stamp(COIN, x + _centered(COIN, width), COIN_Y, {"#": coin_color, "o": glint_color})
    frame.stamp(number, x + _centered(number, width), GOLD_Y, {"#": number_color})


def _centered(pattern, width):
    return (width - len(pattern[0]) + 1) // 2


def _draw_block(frame, x, player):
    own = number_pattern(player.block)
    extra_total = sum(extra.amount for extra in player.extra_block)
    extra = number_pattern(extra_total)
    fits = len(own[0]) + MIN_GAP + len(extra[0]) <= CONTENT_WIDTH - 2 * BORDER
    if extra_total and fits:
        largest = max(player.extra_block, key=lambda extra: extra.amount)
        _draw_pair(frame, x, BLOCK_Y, own, _lit(player.block, BLOCK), extra, EXTRA_BLOCK[largest.source])
    else:
        total = player.block + extra_total
        _draw_pair(frame, x, BLOCK_Y, SHIELD, SHIELD_COLOR, number_pattern(total), _lit(total, BLOCK))


def _draw_hp_loss(frame, x, player, skull_color):
    icon, icon_color = (SKULL, skull_color) if player.is_dying else (SWORD, SWORD_COLOR)
    number = number_pattern(player.hp_loss)
    _draw_pair(frame, x, HP_LOSS_Y, icon, icon_color, number, _lit(player.hp_loss, HP_LOSS))


def _draw_pair(frame, x, y, left, left_color, right, right_color):
    roomy = len(left[0]) + MIN_GAP + len(right[0]) <= CONTENT_WIDTH - 2 * (BORDER + 1)
    margin = BORDER + 1 if roomy else BORDER
    frame.stamp(left, x + margin, y, {"#": left_color})
    frame.stamp(right, x + CONTENT_WIDTH - margin - len(right[0]), y, {"#": right_color})


def _draw_hp_gauge(frame, x, width, player, hp_loss, flash_step):
    path = border_path(x, width)
    current, remaining = _gauge_lengths(player, hp_loss, len(path))
    lit = remaining if flash_step % 2 else current
    bold = BORDERS[player.character]
    for index, (pixel_x, pixel_y) in enumerate(path):
        frame.fill(pixel_x, pixel_y, BORDER, BORDER, bold if index < lit else faint(bold))


def border_path(x, width):
    """The border's pixels, counter-clockwise from the bottom left corner."""
    right, bottom = x + width - 1, HEIGHT - 1
    return (
        [(column, bottom) for column in range(x, right)]
        + [(right, row) for row in range(bottom, 0, -1)]
        + [(column, 0) for column in range(right, x, -1)]
        + [(x, row) for row in range(bottom)]
    )


def _gauge_lengths(player, hp_loss, length):
    current = ceil(length * player.hp / player.max_hp)
    if not hp_loss:
        return current, current
    remaining = ceil(length * max(0, player.hp - hp_loss) / player.max_hp)
    # Even the smallest loss has to flash.
    return current, min(remaining, current - 1)


def faint(color):
    channels = (int(color[start : start + 2], 16) for start in (1, 3, 5))
    return "#" + "".join(f"{round(channel * FAINT):02X}" for channel in channels)


def _lit(value, color):
    return color if value else ZERO
