import subprocess
from pathlib import Path

APP = Path(__file__).parent.parent / "mac_app/BUSY Meetings.app/Contents/MacOS/notifier"
SCRIPT = """on run argv
display notification (item 2 of argv) with title (item 1 of argv)
end run"""


def notify(title, body) -> bool:
    return _run([APP, title, body]) or _run(["osascript", "-e", SCRIPT, title, body])


def _run(command) -> bool:
    try:
        return subprocess.run(command, capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False
