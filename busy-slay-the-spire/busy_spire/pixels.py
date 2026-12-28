GLYPHS = {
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
    "K": "#.# #.# ##. #.# #.#".split(),
}

SHIELD = "#### #### #### #### .##.".split()
SWORD = "....# ...#. #.#.. .#... #.#..".split()
# Narrower than the sword for incoming damage, to leave room for longer numbers.
DAGGER = "...# ..#. #.#. .#.. #.#.".split()
SKULL = ".###. #.#.# ##### .###. .#.#.".split()
# "o" is the glint.
COIN = ".##. #o## #### #### .##.".split()


def number_pattern(value):
    glyphs = [GLYPHS[character] for character in str(value)]
    return [".".join(lines) for lines in zip(*glyphs)]
