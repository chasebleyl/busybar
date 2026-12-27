DIGITS = {
    "0": "### #.# #.# #.# ###".split(),
    "1": ".# ## .# .# .#".split(),
    "2": "### ..# ### #.. ###".split(),
    "3": "### ..# .## ..# ###".split(),
    "4": "#.# #.# ### ..# ..#".split(),
    "5": "### #.. ### ..# ###".split(),
    "6": "### #.. ### #.# ###".split(),
    "7": "### ..# ..# .#. .#.".split(),
    "8": "### #.# ### #.# ###".split(),
    "9": "### #.# ### ..# ###".split(),
}

SHIELD = "#### #### #### #### .##.".split()
SWORD = "....# ...#. #.#.. .#... #.#..".split()
SKULL = ".###. #.#.# ##### .###. .#.#.".split()
# "o" is the glint.
COIN = ".###. #o### ##### ##### .###.".split()


def number_pattern(value):
    glyphs = [DIGITS[digit] for digit in str(value)]
    return [".".join(lines) for lines in zip(*glyphs)]
