import json
import urllib.request

USB = "http://10.0.4.20/api"
EMULATOR = "http://127.0.0.1:8072/api"
APP = "busy_slay_the_spire"
# Below the 60 used by busy-teams-meetings, so meeting reminders cover the party.
PRIORITY = 50
# Removes the picture if the app stops without clearing it.
EXPIRES_SECONDS = 30


class Bar:
    def __init__(self, base):
        self._base = base

    def show(self, frame):
        element = {"id": "party", "type": "xpmbitmap", "data": frame.xpm(), "x": 0, "y": 0, "timeout": EXPIRES_SECONDS}
        self._call("POST", "display/draw", {"application_name": APP, "priority": PRIORITY, "elements": [element]})

    def clear(self):
        self._call("DELETE", f"display/draw?application_name={APP}")

    def _call(self, method, path, body=None):
        data = json.dumps(body).encode() if body else None
        request = urllib.request.Request(
            f"{self._base}/{path}", data=data, headers={"Content-Type": "application/json"}, method=method
        )
        with urllib.request.urlopen(request, timeout=10):
            pass
