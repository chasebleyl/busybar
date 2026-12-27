import json
import threading
import unittest
import urllib.error
import urllib.request

from busy_spire.feed import STALE_SECONDS, PartyFeed, create_server, parse_party
from busy_spire.live import FLASH_SECONDS, REDRAW_SECONDS, LiveDisplay
from busy_spire.party import BlockSource, Character, ExtraBlock, Player

SAFE = Player(Character.IRONCLAD, hp=61, max_hp=80, block=12, hp_loss=8)
DYING = Player(Character.IRONCLAD, hp=8, max_hp=80, block=12, hp_loss=8)


def message(**changes):
    player = {"character": "IRONCLAD", "hp": 61, "max_hp": 80, "block": 12, "extra_block": [], "hp_loss": 8, **changes}
    return json.dumps({"players": [player]})


class FakeBar:
    def __init__(self):
        self.calls = []
        self.is_available = True

    def show(self, frame):
        self._call("show")

    def clear(self):
        self._call("clear")

    def _call(self, name):
        if not self.is_available:
            raise OSError("unplugged")
        self.calls.append(name)


class FeedTests(unittest.TestCase):
    def test_reads_the_mods_message(self):
        self.assertEqual(parse_party(message()), [SAFE])

    def test_reads_extra_block_even_from_a_source_it_does_not_know(self):
        sent = [{"source": "OSTY", "amount": 37}, {"source": "SOMETHING_NEW", "amount": 2}]
        expected = (ExtraBlock(BlockSource.OSTY, 37), ExtraBlock(BlockSource.OTHER, 2))
        self.assertEqual(parse_party(message(extra_block=sent))[0].extra_block, expected)

    def test_a_character_added_by_another_mod_still_shows(self):
        self.assertEqual(parse_party(message(character="WATCHER"))[0].character, Character.OTHER)

    def test_party_disappears_when_the_game_goes_quiet(self):
        now = 0
        feed = PartyFeed(clock=lambda: now)
        feed.receive([SAFE])
        self.assertEqual(feed.current(), [SAFE])
        now = STALE_SECONDS
        self.assertEqual(feed.current(), [])

    def test_server_accepts_a_party_and_rejects_anything_else(self):
        feed = PartyFeed()
        server = create_server(feed, port=0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/party"
        urllib.request.urlopen(url, message().encode(), timeout=5).close()
        self.assertEqual(feed.current(), [SAFE])
        for body in (b"{}", b"not json"):
            with self.subTest(body), self.assertRaises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(url, body, timeout=5)
            self.assertEqual(caught.exception.code, 400)
            caught.exception.close()


class LiveDisplayTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.bar = FakeBar()
        self.display = LiveDisplay(self.bar, clock=lambda: self.now)

    def test_draws_changes_and_refreshes_before_the_bar_forgets(self):
        self.display.update([SAFE])
        self.display.update([SAFE])
        self.assertEqual(self.bar.calls, ["show"])
        self.now = REDRAW_SECONDS
        self.display.update([SAFE])
        self.assertEqual(self.bar.calls, ["show", "show"])

    def test_redraws_to_flash(self):
        self.display.update([DYING])
        self.now = FLASH_SECONDS
        self.display.update([DYING])
        self.assertEqual(self.bar.calls, ["show", "show"])

    def test_clears_once_when_the_fight_ends(self):
        self.display.update([SAFE])
        self.display.update([])
        self.display.update([])
        self.assertEqual(self.bar.calls, ["show", "clear"])

    def test_leaves_the_bar_alone_before_the_first_fight(self):
        self.display.update([])
        self.assertEqual(self.bar.calls, [])

    def test_tries_again_after_the_bar_was_unavailable(self):
        self.bar.is_available = False
        self.display.update([SAFE])
        self.bar.is_available = True
        self.display.update([SAFE])
        self.assertEqual(self.bar.calls, ["show"])


if __name__ == "__main__":
    unittest.main()
