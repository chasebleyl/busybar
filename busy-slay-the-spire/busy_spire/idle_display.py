"""The screen shown when there is no run to show, after the game's own banner."""

from math import hypot

from .frame import HEIGHT, WIDTH, Frame

# From the sky around the edges to the glow behind the spire.
SKY = ("#180410", "#300818", "#501018", "#802010", "#B84008", "#E87808", "#FFB818", "#FFE868")
GLOW_X, GLOW_Y = 41, 5
GLOW_RADIUS = 25

SPIRE_COLOR = "#080410"
WINDOW = "#C06010"
FLAMES = ("#40F0FF", "#B0FFFF")
EMBER = "#FFD060"
TITLE = "#FFC820"
OUTLINE = "#100408"
NUMERAL = "#30D0E8"
NUMERAL_SHADE = "#1888A8"

SLAY_THE = [
    "### #.. .#. #.#  ### #.# ###",
    "#.. #.. #.# #.#  .#. #.# #..",
    "### #.. ### .#.  .#. ### ##.",
    "..# #.. #.# .#.  .#. #.# #..",
    "### ### #.# .#.  .#. #.# ###",
]
SPIRE = [
    ".#### ####. ### ####. ####",
    "##... ##.## .#. ##.## ##..",
    "##... ##.## .#. ##.## ##..",
    ".###. ####. .#. ####. ###.",
    "...## ##... .#. ##.#. ##..",
    "...## ##... .#. ##.## ##..",
    "####. ##... ### ##.## ####",
]
TOWER = [
    "....#....",
    "....#....",
    "...###...",
    "...###...",
    "...#o#...",
    "..#####..",
    "..###o#..",
    "..#####..",
    "..#o###..",
    ".#######.",
    ".###o###.",
    ".#######.",
    "####o####",
    "#########",
]
TWO = [
    "################",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "..##o......##o..",
    "################",
]

# Where each ember starts, and how many steps it lags behind the others.
EMBERS = ((33, 0), (50, 5), (35, 9), (47, 12), (52, 16), (31, 19))
EMBER_CYCLE = 22


def render_idle(step=0):
    frame = Frame()
    for y in range(HEIGHT):
        for x in range(WIDTH):
            frame.fill(x, y, 1, 1, _sky(x, y))
    for x, lag in EMBERS:
        y = HEIGHT - 1 - (step + lag) % EMBER_CYCLE
        if y >= 0:
            frame.fill(x + (y // 3) % 2, y, 1, 1, EMBER)
    frame.stamp(TOWER, 37, 2, {"#": SPIRE_COLOR, "o": WINDOW})
    frame.fill(41, 0, 1, 2, FLAMES[step % len(FLAMES)])
    _draw_title(frame, SLAY_THE, 2, 1)
    _draw_title(frame, SPIRE, 2, 8)
    _stamp_outlined(frame, TWO, 54, 2, {"#": NUMERAL, "o": NUMERAL_SHADE})
    return frame


def _sky(x, y):
    closeness = 1 - hypot(x - GLOW_X, 1.6 * (y - GLOW_Y)) / GLOW_RADIUS
    return SKY[max(0, min(len(SKY) - 1, int(closeness * len(SKY))))]


def _draw_title(frame, pattern, x, y):
    pattern = [line.replace(" ", ".") for line in pattern]
    _stamp_outlined(frame, pattern, x, y, {"#": TITLE})


def _stamp_outlined(frame, pattern, x, y, colors):
    outline = {key: OUTLINE for key in colors}
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        frame.stamp(pattern, x + dx, y + dy, outline)
    frame.stamp(pattern, x, y, colors)
