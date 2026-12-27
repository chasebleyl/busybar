import json
from datetime import datetime, timedelta, timezone

from . import keychain
from .http import send
from .reminders import LONGEST_COUNTDOWN
from .teams_icon import TEAMS_ICON

BUSY_TOKEN = "busy-bar-token"
APP = "busy_meetings"
# Above the default 50 used by apps and the 55 used by BUSY's Draw tool.
PRIORITY = 60
CHIME = "shared/calendar_event_starts.snd"
WHITE = "#FFFFFFFF"
AMBER = "#FFB000FF"
RED = "#FF3B30FF"
GREY = "#FFFFFF80"


class Bar:
    """Uses BUSY's cloud when a token is stored, otherwise the USB connection."""

    def __init__(self, connection_name):
        token = keychain.read(connection_name, BUSY_TOKEN)
        self.route = "cloud" if token else "USB"
        self.base = "https://api.busy.app/busybar" if token else "http://10.0.4.20/api"
        self.headers = {"Content-Type": "application/json"}
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    def show(self, alert):
        until = str(int(alert.until.timestamp()))
        elements = _heading(alert.event.title, until)
        if alert.started:
            elements.append(_status("Now", RED, until))
        else:
            elements.append(_status(start_label(alert.event), AMBER, until))
            if alert.event.reminder <= LONGEST_COUNTDOWN:
                elements.append(_countdown(alert.event.start, until))
        return self._draw(elements)

    def show_sign_in_needed(self):
        until = str(int((datetime.now(timezone.utc) + timedelta(seconds=60)).timestamp()))
        return self._draw([*_heading("Outlook", until), _status("Sign in", RED, until)])

    def chime(self):
        return self._call("POST", "audio/play", {"application_name": APP, "stock_path": CHIME})

    def clear(self):
        return self._call("DELETE", f"display/draw?application_name={APP}")

    def _draw(self, elements):
        return self._call(
            "POST",
            "display/draw",
            {"application_name": APP, "priority": PRIORITY, "elements": elements},
        )

    def _call(self, method, path, body=None):
        data = json.dumps(body).encode() if body else None
        return send(method, f"{self.base}/{path}", self.headers, data, timeout=10)[0]


def start_label(event):
    local = event.start.astimezone()
    time = f"{local:%I:%M %p}".lstrip("0")
    return time if event.reminder <= LONGEST_COUNTDOWN else f"{local:%a} {time}"


def _countdown(start, until):
    return {
        "id": "countdown",
        "type": "countdown",
        "timestamp": str(int(start.timestamp())),
        "direction": "time_left",
        "show_hours": "when_non_zero",
        "color": GREY,
        "align": "top_right",
        "x": 71,
        "y": 8,
        "display_until": until,
    }


def _heading(title, until):
    return [
        {"id": "logo", "type": "xpmbitmap", "data": TEAMS_ICON, "x": 0, "y": 0, "display_until": until},
        {
            "id": "title",
            "type": "text",
            "text": title,
            "font": "small",
            "color": WHITE,
            "x": 18,
            "y": 0,
            "width": 54,
            "scroll_rate": 1000,
            "scroll_start_delay": 1500,
            "scroll_repeat_delay": 2500,
            "display_until": until,
        },
    ]


def _status(text, color, until):
    return {"id": "status", "type": "text", "text": text, "font": "small", "color": color, "x": 18, "y": 8, "display_until": until}
