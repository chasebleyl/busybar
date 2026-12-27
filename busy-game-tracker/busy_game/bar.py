import http.client
import json
import urllib.request

from .ports import DisplayUnavailable

BASE = "http://10.0.4.20/api"
APP = "busy_game"
# Below the 60 used by busy-teams-meetings, so meeting reminders cover the game.
PRIORITY = 50
# Removes the picture if the tracker stops without clearing it.
EXPIRES_SECONDS = 30


class UsbBar:
    def show(self, frame):
        element = {"id": "game", "type": "xpmbitmap", "data": frame.xpm(), "x": 0, "y": 0, "timeout": EXPIRES_SECONDS}
        self._call("POST", "display/draw", {"application_name": APP, "priority": PRIORITY, "elements": [element]})

    def clear(self):
        self._call("DELETE", f"display/draw?application_name={APP}")

    def _call(self, method, path, body=None):
        data = json.dumps(body).encode() if body else None
        request = urllib.request.Request(
            f"{BASE}/{path}", data=data, headers={"Content-Type": "application/json"}, method=method
        )
        try:
            with urllib.request.urlopen(request, timeout=10):
                pass
        except (OSError, http.client.HTTPException) as error:
            raise DisplayUnavailable(str(error)) from error
