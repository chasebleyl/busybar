"""Lays out the party in combat, one equal section per player, in the order given."""

from .frame import HEIGHT, WIDTH, Frame
from .party import Character
from .pixels import SHIELD, SKULL, SWORD, number_pattern

BORDERS = {
    Character.IRONCLAD: "#FF2020",
    Character.SILENT: "#20E000",
    Character.REGENT: "#FF8000",
    Character.NECROBINDER: "#B030FF",
    Character.DEFECT: "#2080FF",
    Character.FOOL: "#FFE000",
}
COMPANION_BLOCK = {Character.DEFECT: "#00E0FF", Character.NECROBINDER: "#FFC060"}
BLOCK = "#FFFFFF"
HP_LOSS = "#FF5050"
ZERO = "#606060"
SHIELD_COLOR = "#30A0FF"
SWORD_COLOR = "#FF2020"
SKULL_FLASH = ("#FFFFFF", "#FF2020")

BLOCK_Y = 2
HP_LOSS_Y = 9
BORDER = 1
MIN_GAP = 2


def render(players, flash_step=0):
    frame = Frame()
    width = WIDTH // len(players)
    for index, player in enumerate(players):
        x = index * width
        _draw_block(frame, x, width, player)
        _draw_hp_loss(frame, x, width, player, SKULL_FLASH[flash_step % len(SKULL_FLASH)])
        _draw_border(frame, x, width, BORDERS[player.character])
    return frame


def _draw_block(frame, x, width, player):
    own = number_pattern(player.block)
    companion = number_pattern(player.companion_block)
    fits = len(own[0]) + MIN_GAP + len(companion[0]) <= width - 2 * BORDER
    if player.companion_block and fits:
        color = COMPANION_BLOCK[player.character]
        _draw_pair(frame, x, width, BLOCK_Y, own, _lit(player.block, BLOCK), companion, color)
    else:
        total = player.block + player.companion_block
        _draw_pair(frame, x, width, BLOCK_Y, SHIELD, SHIELD_COLOR, number_pattern(total), _lit(total, BLOCK))


def _draw_hp_loss(frame, x, width, player, skull_color):
    icon, icon_color = (SKULL, skull_color) if player.is_dying else (SWORD, SWORD_COLOR)
    number = number_pattern(player.hp_loss)
    _draw_pair(frame, x, width, HP_LOSS_Y, icon, icon_color, number, _lit(player.hp_loss, HP_LOSS))


def _draw_pair(frame, x, width, y, left, left_color, right, right_color):
    roomy = len(left[0]) + MIN_GAP + len(right[0]) <= width - 2 * (BORDER + 1)
    margin = BORDER + 1 if roomy else BORDER
    frame.stamp(left, x + margin, y, {"#": left_color})
    frame.stamp(right, x + width - margin - len(right[0]), y, {"#": right_color})


def _draw_border(frame, x, width, color):
    frame.fill(x, 0, width, BORDER, color)
    frame.fill(x, HEIGHT - BORDER, width, BORDER, color)
    frame.fill(x, 0, BORDER, HEIGHT, color)
    frame.fill(x + width - BORDER, 0, BORDER, HEIGHT, color)


def _lit(value, color):
    return color if value else ZERO
