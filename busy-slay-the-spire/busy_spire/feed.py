import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .party import BlockSource, Character, ExtraBlock, Player, Traveler

PORT = 8073
# The mod repeats itself every 2 seconds, so silence means the game has closed.
STALE_SECONDS = 6


def parse_party(body):
    """Raises ValueError when the message is not a party."""
    try:
        message = json.loads(body)
        parse_player = _parse_fighter if message["in_combat"] else _parse_traveler
        return [parse_player(player) for player in message["players"]]
    except (KeyError, TypeError) as error:
        raise ValueError(f"not a party: {error!r}") from error


def _parse_fighter(player):
    return Player(
        character=_parse_character(player),
        hp=int(player["hp"]),
        max_hp=int(player["max_hp"]),
        block=int(player["block"]),
        hp_loss=int(player["hp_loss"]),
        extra_block=tuple(
            ExtraBlock(BlockSource.__members__.get(extra["source"], BlockSource.OTHER), int(extra["amount"]))
            for extra in player["extra_block"]
        ),
        is_dying=bool(player["is_dying"]),
        is_awaited=bool(player["is_awaited"]),
    )


def _parse_traveler(player):
    return Traveler(
        character=_parse_character(player),
        hp=int(player["hp"]),
        max_hp=int(player["max_hp"]),
        gold=int(player["gold"]),
        damage_dealt=int(player["damage_dealt"]),
        is_awaited=bool(player["is_awaited"]),
    )


def _parse_character(player):
    return Character.__members__.get(player["character"], Character.OTHER)


class PartyFeed:
    """Holds the latest party sent by the game mod."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._changed = threading.Condition()
        self._party = []
        self._received_at = None

    def receive(self, party):
        with self._changed:
            is_new = party != self._party
            self._party, self._received_at = party, self._clock()
            if is_new:
                self._changed.notify_all()

    def current(self):
        """Returns an empty party outside a run and when the game has gone quiet."""
        with self._changed:
            is_fresh = self._received_at is not None and self._clock() - self._received_at < STALE_SECONDS
            return self._party if is_fresh else []

    def wait_for_change(self, seconds):
        with self._changed:
            self._changed.wait(seconds)


def create_server(feed, port=PORT):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            try:
                feed.receive(parse_party(body))
            except ValueError as error:
                self.send_error(400, str(error))
            else:
                self.send_response(204)
                self.end_headers()

        def log_request(self, code="-", size="-"):
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
