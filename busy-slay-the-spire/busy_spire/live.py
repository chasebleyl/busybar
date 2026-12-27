import threading
import time

from .bar import IDLE_PRIORITY, PRIORITY
from .feed import create_server
from .idle_display import render_idle
from .party_display import render

FLASH_SECONDS = 0.5
# Well inside the bar's own expiry, so an unchanged picture stays up.
REDRAW_SECONDS = 10


class LiveDisplay:
    """Draws only when the picture changes, and keeps going when the bar is unavailable."""

    def __init__(self, bar, clock=time.monotonic):
        self._bar = bar
        self._clock = clock
        self._shown = None
        self._priority = None
        self._drawn_at = 0
        self._problem = None

    def update(self, party):
        now = self._clock()
        step = int(now / FLASH_SECONDS)
        picture, priority = (render(party, step), PRIORITY) if party else (render_idle(step), IDLE_PRIORITY)
        if picture.rows == self._shown and now - self._drawn_at < REDRAW_SECONDS:
            return
        try:
            if self._priority == PRIORITY and priority == IDLE_PRIORITY:
                # The bar refuses a lower priority while the last picture is still up.
                self._bar.clear()
            self._bar.show(picture, priority)
        except OSError as error:
            self._report(f"Could not draw on the bar: {error}")
        else:
            self._shown, self._priority, self._drawn_at = picture.rows, priority, now
            self._report(None)

    def close(self):
        try:
            self._bar.clear()
        except OSError as error:
            self._report(f"Could not clear the bar: {error}")

    def _report(self, problem):
        if problem != self._problem:
            print(problem or "Drawing on the bar again.", flush=True)
            self._problem = problem


def run(bar, feed):
    server = create_server(feed)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Waiting for the game. Press Ctrl-C to stop.", flush=True)
    display = LiveDisplay(bar)
    try:
        while True:
            display.update(feed.current())
            feed.wait_for_change(FLASH_SECONDS / 2)
    finally:
        server.shutdown()
        display.close()
