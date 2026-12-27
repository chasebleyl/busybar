"""Decides when a league's feed is worth asking again. No network or clock access."""

from datetime import timedelta

from .games import Status

LIVE_INTERVAL = timedelta(seconds=10)
SOON_INTERVAL = timedelta(seconds=30)
IDLE_INTERVAL = timedelta(hours=1)


def next_check(games, now):
    if any(game.status is Status.LIVE for game in games):
        return now + LIVE_INTERVAL
    starts = [game.starts_at for game in games if game.status is Status.SCHEDULED]
    idle = now + IDLE_INTERVAL
    return min(idle, max(min(starts, default=idle), now + SOON_INTERVAL))
