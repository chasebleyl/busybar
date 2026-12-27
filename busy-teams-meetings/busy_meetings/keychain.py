"""Secrets in the macOS login Keychain, one set per connection."""

import re
import subprocess

SERVICE = "busy-meetings"


def read(connection, secret):
    result = subprocess.run(
        ["security", "find-generic-password", "-s", SERVICE, "-a", f"{connection}/{secret}", "-w"],
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else None


def write(connection, secret, value):
    if not re.fullmatch(r"[\x21-\x7e]+", value) or re.search(r"[\"'\\]", value):
        raise ValueError(f"{secret} contains unexpected characters")
    # `security -i` reads the command from stdin, which keeps the secret out of the process list.
    command = f'add-generic-password -U -s {SERVICE} -a "{connection}/{secret}" -w "{value}"\n'
    subprocess.run(["security", "-i"], input=command, capture_output=True, text=True)
    if read(connection, secret) != value:
        raise RuntimeError(f"Keychain did not store {secret}")
