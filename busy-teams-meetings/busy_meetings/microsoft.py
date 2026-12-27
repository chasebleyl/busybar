import time
import urllib.parse
from datetime import datetime, timedelta, timezone

from . import keychain
from .http import send
from .reminders import parse_event

SCOPE = "https://graph.microsoft.com/Calendars.ReadBasic offline_access"
CALENDAR_VIEW = "https://graph.microsoft.com/v1.0/me/calendarView"
FIELDS = "id,subject,start,isAllDay,isCancelled,isReminderOn,reminderMinutesBeforeStart,responseStatus"
LOOK_AHEAD = timedelta(days=8)
REFRESH_TOKEN = "microsoft-refresh-token"


class SignInRequired(Exception):
    pass


class CalendarUnavailable(Exception):
    pass


class Calendar:
    def __init__(self, connection):
        self.name = connection["name"]
        self.client_id = connection["client_id"]
        self.authority = f"https://login.microsoftonline.com/{connection['tenant_id']}/oauth2/v2.0"
        self.access_token = None
        self.expires_at = 0.0

    def sign_in(self):
        status, device = self._post("devicecode", scope=SCOPE)
        if status != 200:
            raise SignInRequired(_reason(device))
        print(f"Open {device['verification_uri']} and enter code {device['user_code']}", flush=True)

        interval = device["interval"]
        deadline = time.monotonic() + device["expires_in"]
        while time.monotonic() < deadline:
            time.sleep(interval)
            status, body = self._post(
                "token",
                grant_type="urn:ietf:params:oauth:grant-type:device_code",
                device_code=device["device_code"],
            )
            if status == 200:
                self._accept(body)
                return
            if body.get("error") == "slow_down":
                interval += 5
            elif body.get("error") != "authorization_pending":
                raise SignInRequired(_reason(body))
        raise SignInRequired("the code expired")

    def upcoming_events(self):
        now = datetime.now(timezone.utc)
        query = urllib.parse.urlencode(
            {
                "startDateTime": (now - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "endDateTime": (now + LOOK_AHEAD).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "$select": FIELDS,
                "$top": "100",
            }
        )
        url = f"{CALENDAR_VIEW}?{query}"
        events = []
        while url:
            page = self._get(url)
            events += [event for raw in page["value"] if (event := parse_event(raw))]
            url = page.get("@odata.nextLink")
        return events

    def _get(self, url):
        if time.time() > self.expires_at - 60:
            self._renew()
        status, body = self._get_once(url)
        if status == 401:
            self._renew()
            status, body = self._get_once(url)
        if status != 200:
            raise CalendarUnavailable(f"HTTP {status} {_reason(body)}")
        return body

    def _get_once(self, url):
        headers = {"Authorization": f"Bearer {self.access_token}", "Prefer": 'outlook.timezone="UTC"'}
        return send("GET", url, headers)

    def _renew(self):
        refresh_token = keychain.read(self.name, REFRESH_TOKEN)
        if not refresh_token:
            raise SignInRequired("not signed in")
        status, body = self._post(
            "token", grant_type="refresh_token", refresh_token=refresh_token, scope=SCOPE
        )
        if status == 200:
            self._accept(body)
        elif status in (400, 401):
            raise SignInRequired(_reason(body))
        else:
            raise CalendarUnavailable(f"HTTP {status} while renewing sign-in")

    def _accept(self, body):
        self.access_token = body["access_token"]
        self.expires_at = time.time() + body["expires_in"]
        if "refresh_token" in body:
            keychain.write(self.name, REFRESH_TOKEN, body["refresh_token"])

    def _post(self, endpoint, **form):
        data = urllib.parse.urlencode({"client_id": self.client_id, **form}).encode()
        return send("POST", f"{self.authority}/{endpoint}", data=data)


def _reason(body):
    error = body.get("error")
    if isinstance(error, dict):
        return error.get("code", "unknown error")
    return (body.get("error_description") or error or "unknown error").splitlines()[0]
