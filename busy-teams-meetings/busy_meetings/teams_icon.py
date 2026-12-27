"""Microsoft Teams logo as a 16x16 XPM2 image, which the bar accepts inline."""

COLORS = {".": "none", "P": "#7B83EB", "D": "#5059C9", "B": "#3A42B0", "W": "#FFFFFF"}

PIXELS = [
    "......PPPP......",
    ".....PPPPPP.DD..",
    ".....PPPPPPDDDD.",
    "BBBBBBBBBPPDDDD.",
    "BBBBBBBBBP..DD..",
    "BBWWWWWBB.......",
    "BBBBWBBBBPPPPDDD",
    "BBBBWBBBBPPPPDDD",
    "BBBBWBBBBPPPPDDD",
    "BBBBWBBBBPPPPDDD",
    "BBBBWBBBBPPPPDDD",
    "BBBBBBBBBPPPPDDD",
    "....PPPPPPPPPDD.",
    "....PPPPPPPPPD..",
    ".....PPPPPPPP...",
    "......PPPPPP....",
]

TEAMS_ICON = "\n".join(
    [
        "! XPM2",
        f"{len(PIXELS[0])} {len(PIXELS)} {len(COLORS)} 1",
        *(f"{key} c {color}" for key, color in COLORS.items()),
        *PIXELS,
    ]
)
