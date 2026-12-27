import threading
import time

from .feed import create_server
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
        self._drawn_at = 0
        self._problem = None

    def update(self, party):
        now = self._clock()
        picture = render(party, int(now / FLASH_SECONDS)) if party else None
        pixels = picture.rows if picture else None
        if pixels == self._shown and (pixels is None or now - self._drawn_at < REDRAW_SECONDS):
            return
        try:
            if picture:
                self._bar.show(picture)
            else:
                self._bar.clear()
        except OSError as error:
            self._report(f"Could not draw on the bar: {error}")
        else:
            self._shown, self._drawn_at = pixels, now
            self._report(None)

    def _report(self, problem):
        if problem != self._problem:
            print(problem or "Drawing on the bar again.", flush=True)
            self._problem = problem


def run(bar, feed):
    server = create_server(feed)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("Waiting for a fight. Press Ctrl-C to stop.", flush=True)
    display = LiveDisplay(bar)
    try:
        while True:
            display.update(feed.current())
            feed.wait_for_change(FLASH_SECONDS / 2)
    finally:
        server.shutdown()
        display.update([])
