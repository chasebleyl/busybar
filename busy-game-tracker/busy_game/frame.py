WIDTH = 72
HEIGHT = 16
BLACK = "#000000"


class Frame:
    """A full picture for the bar's front screen."""

    def __init__(self):
        self.rows = [[BLACK] * WIDTH for _ in range(HEIGHT)]

    def __eq__(self, other):
        return isinstance(other, Frame) and self.rows == other.rows

    def fill(self, x, y, width, height, color):
        for row in self.rows[y : y + height]:
            row[x : x + width] = [color] * width

    def stamp(self, pattern, x, y, colors):
        for dy, line in enumerate(pattern):
            for dx, key in enumerate(line):
                if key != ".":
                    self.rows[y + dy][x + dx] = colors[key]

    def xpm(self):
        colors = sorted({color for row in self.rows for color in row})
        keys = {color: chr(ord("a") + index) for index, color in enumerate(colors)}
        return "\n".join(
            [
                "! XPM2",
                f"{WIDTH} {HEIGHT} {len(colors)} 1",
                *(f"{key} c {color}" for color, key in keys.items()),
                *("".join(keys[color] for color in row) for row in self.rows),
            ]
        )
