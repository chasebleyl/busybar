import time
from dataclasses import dataclass
from threading import Lock

from .xpm import parse_xpm

WIDTH = 72
HEIGHT = 16
DEFAULT_PRIORITY = 50
# Settings the real bar honors but the emulator would silently draw wrongly.
REQUIRED_VALUES = {"type": "xpmbitmap", "display": "front", "align": "top_left", "opacity": 100}


class InvalidDrawing(Exception):
    pass


class DisplayHeld(Exception):
    pass


@dataclass(frozen=True)
class Element:
    rows: list
    x: int
    y: int
    z_index: int
    expires_at: float


class Screen:
    """The front display, following the bar's rules for who may draw and for how long."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = Lock()
        self._app = None
        self._priority = 0
        self._elements = {}

    def draw(self, request):
        try:
            app = request["application_name"]
            priority = request.get("priority", DEFAULT_PRIORITY)
            elements = {element["id"]: self._parse(element) for element in request["elements"]}
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            raise InvalidDrawing(f"{type(error).__name__}: {error}") from error
        if not elements or not 1 <= priority <= 100:
            raise InvalidDrawing("at least one element and a priority from 1 to 100 are required")
        with self._lock:
            self._expire()
            same_app = app == self._app
            if self._elements and (priority < self._priority or (priority == self._priority and not same_app)):
                raise DisplayHeld(f"{self._app} is drawing at priority {self._priority}")
            self._elements = {**(self._elements if same_app else {}), **elements}
            self._app, self._priority = app, priority

    def clear(self, app=None):
        with self._lock:
            if app in (None, self._app):
                self._elements = {}

    def pixels(self):
        with self._lock:
            self._expire()
            elements = sorted(self._elements.values(), key=lambda element: element.z_index)
        picture = [[(0, 0, 0)] * WIDTH for _ in range(HEIGHT)]
        for element in elements:
            for y, row in enumerate(element.rows, element.y):
                for x, color in enumerate(row, element.x):
                    if color and 0 <= x < WIDTH and 0 <= y < HEIGHT:
                        picture[y][x] = color
        return picture

    def _parse(self, element):
        for field, required in REQUIRED_VALUES.items():
            if element.get(field, required) != required:
                raise ValueError(f"the emulator only supports {field} {required}, not {element[field]}")
        if "display_until" in element:
            raise ValueError("the emulator does not support display_until")
        timeout = element.get("timeout", 0)
        return Element(
            rows=parse_xpm(element["data"], WIDTH, HEIGHT),
            x=element.get("x", 0),
            y=element.get("y", 0),
            z_index=element.get("z_index", 0),
            expires_at=self._clock() + timeout if timeout else float("inf"),
        )

    def _expire(self):
        now = self._clock()
        self._elements = {id: element for id, element in self._elements.items() if element.expires_at > now}
