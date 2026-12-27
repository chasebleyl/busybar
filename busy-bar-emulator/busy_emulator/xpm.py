NAMED = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "cyan": (0, 255, 255),
    "magenta": (255, 0, 255),
    "none": None,
}
MAX_COLORS = 32
MAX_KEY_LENGTH = 4


def parse_xpm(source, max_width, max_height):
    """Returns rows of (red, green, blue), or None where transparent. Raises ValueError."""
    signature, header, *lines = source.splitlines() if source.count("\n") else ("", "")
    if signature.strip() != "! XPM2":
        raise ValueError("data must begin with a ! XPM2 line")
    width, height, color_count, key_length = (int(field) for field in header.split())
    if not (0 < width <= max_width and 0 < height <= max_height):
        raise ValueError(f"picture is {width}x{height}, larger than the display")
    if not (0 < color_count <= MAX_COLORS and 0 < key_length <= MAX_KEY_LENGTH):
        raise ValueError(f"at most {MAX_COLORS} colors and {MAX_KEY_LENGTH} characters per pixel are allowed")
    if len(lines) != color_count + height:
        raise ValueError("the number of lines does not match the header")
    colors = dict(_color(line, key_length) for line in lines[:color_count])
    return [_row(line, width, key_length, colors) for line in lines[color_count:]]


def _color(line, key_length):
    visual, value = line[key_length:].split()
    if visual != "c":
        raise ValueError(f"the emulator only supports c colors, not {visual}")
    if value.lower() in NAMED:
        return line[:key_length], NAMED[value.lower()]
    if not (value.startswith("#") and len(value) == 7):
        raise ValueError(f"the emulator does not support the color {value}")
    return line[:key_length], tuple(bytes.fromhex(value[1:]))


def _row(line, width, key_length, colors):
    keys = [line[index : index + key_length] for index in range(0, len(line), key_length)]
    if len(keys) != width or any(key not in colors for key in keys):
        raise ValueError("a pixel row has the wrong length or an unknown color")
    return [colors[key] for key in keys]
