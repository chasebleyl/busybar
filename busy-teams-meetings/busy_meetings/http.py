import http.client
import json
import urllib.error
import urllib.request
from typing import Any

NETWORK_ERRORS = (OSError, http.client.HTTPException)
# BUSY's cloud rejects urllib's default User-Agent with a 403.
USER_AGENT = "busy-meetings/0.1"


def send(method, url, headers=None, data=None, timeout=15) -> tuple[int, dict[str, Any]]:
    headers = {"User-Agent": USER_AGENT, **(headers or {})}
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, _parse(response.read())
    except urllib.error.HTTPError as error:
        return error.code, _parse(error.read())


def _parse(body):
    try:
        parsed = json.loads(body)
    except ValueError:
        return {}
    return parsed if isinstance(parsed, dict) else {}
