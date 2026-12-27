import base64
import json
import threading
import unittest
import urllib.error
import urllib.request

from busy_emulator.screen import HEIGHT, WIDTH, DisplayHeld, InvalidDrawing, Screen
from busy_emulator.server import create_server

RED, BLUE, BLACK = (255, 0, 0), (0, 0, 255), (0, 0, 0)


def dot(color="#FF0000"):
    return f"! XPM2\n1 1 1 1\na c {color}\na"


def drawing(app="spire", priority=50, **element):
    return {
        "application_name": app,
        "priority": priority,
        "elements": [{"id": "dot", "type": "xpmbitmap", "data": dot(), **element}],
    }


class ScreenTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
        self.screen = Screen(clock=lambda: self.now)

    def test_draws_at_the_given_position_and_clips_at_the_edge(self):
        wide = "! XPM2\n2 1 2 1\na c #FF0000\nb c #0000FF\nab"
        self.screen.draw(drawing(data=wide, x=WIDTH - 1, y=HEIGHT - 1))
        self.assertEqual(self.screen.pixels()[HEIGHT - 1][WIDTH - 2 :], [BLACK, RED])

    def test_transparent_pixels_show_the_element_below(self):
        self.screen.draw(drawing())
        self.screen.draw(drawing(id="top", data=dot("none"), z_index=1))
        self.assertEqual(self.screen.pixels()[0][0], RED)

    def test_the_same_app_updates_its_drawing(self):
        self.screen.draw(drawing())
        self.screen.draw(drawing(data=dot("#0000FF")))
        self.assertEqual(self.screen.pixels()[0][0], BLUE)

    def test_another_app_needs_a_higher_priority(self):
        self.screen.draw(drawing())
        with self.assertRaises(DisplayHeld):
            self.screen.draw(drawing(app="meetings", data=dot("#0000FF")))
        self.screen.draw(drawing(app="meetings", priority=60, data=dot("#0000FF")))
        self.assertEqual(self.screen.pixels()[0][0], BLUE)

    def test_a_drawing_disappears_at_its_timeout(self):
        self.screen.draw(drawing(timeout=30))
        self.now = 29
        self.assertEqual(self.screen.pixels()[0][0], RED)
        self.now = 30
        self.assertEqual(self.screen.pixels()[0][0], BLACK)

    def test_clearing_only_affects_the_named_app(self):
        self.screen.draw(drawing())
        self.screen.clear("meetings")
        self.assertEqual(self.screen.pixels()[0][0], RED)
        self.screen.clear("spire")
        self.assertEqual(self.screen.pixels()[0][0], BLACK)

    def test_rejects_what_the_bar_or_emulator_cannot_draw(self):
        too_many_colors = "! XPM2\n1 1 33 1\n" + "\n".join(f"{chr(48 + i)} c #FF0000" for i in range(33)) + "\n0"
        for problem in (
            {"type": "text"},
            {"align": "center"},
            {"data": "not a picture"},
            {"data": "! XPM2\n73 1 1 1\na c #FF0000\n" + "a" * 73},
            {"data": too_many_colors},
        ):
            with self.subTest(problem), self.assertRaises(InvalidDrawing):
                self.screen.draw(drawing(**problem))


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(Screen(), port=0)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def call(self, method, path, body=None):
        data = json.dumps(body).encode() if body else None
        request = urllib.request.Request(f"http://127.0.0.1:{self.server.server_port}{path}", data=data, method=method)
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.read()

    def test_draw_read_back_and_clear(self):
        self.call("POST", "/api/display/draw", drawing())
        pixels = base64.b64decode(self.call("GET", "/api/screen?display=0"))
        self.assertEqual(len(pixels), WIDTH * HEIGHT * 3)
        self.assertEqual(pixels[:3], bytes(reversed(RED)))
        self.call("DELETE", "/api/display/draw?application_name=spire")
        self.assertFalse(any(base64.b64decode(self.call("GET", "/api/screen?display=0"))))

    def test_uses_the_bars_status_codes(self):
        self.call("POST", "/api/display/draw", drawing())
        for body, status in ((drawing(app="other"), 409), (drawing(type="text"), 400)):
            with self.subTest(status), self.assertRaises(urllib.error.HTTPError) as caught:
                self.call("POST", "/api/display/draw", body)
            self.assertEqual(caught.exception.code, status)
            caught.exception.close()


if __name__ == "__main__":
    unittest.main()
