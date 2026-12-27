import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .screen import DisplayHeld, InvalidDrawing

PAGE = Path(__file__).with_name("page.html")


def create_server(screen, port):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            path, query = self._target()
            if path == "/":
                self._reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/screen" and query.get("display") == "0":
                pixels = bytes(value for row in screen.pixels() for rgb in row for value in reversed(rgb))
                self._reply(200, base64.b64encode(pixels), "image/bmp")
            else:
                self._not_emulated()

        def do_POST(self):
            body = self._body()
            if self._target()[0] != "/api/display/draw":
                return self._not_emulated()
            try:
                screen.draw(json.loads(body))
            except (InvalidDrawing, ValueError) as error:
                self._reply_json(400, {"error": str(error)})
            except DisplayHeld as error:
                self._reply_json(409, {"error": str(error)})
            else:
                self._reply_json(200, {"result": "OK"})

        def do_DELETE(self):
            body = self._body()
            path, query = self._target()
            if path != "/api/display/draw" or body:
                return self._not_emulated()
            screen.clear(query.get("application_name"))
            self._reply_json(200, {"result": "OK"})

        def _target(self):
            url = urlsplit(self.path)
            return url.path, {name: values[0] for name, values in parse_qs(url.query).items()}

        def _body(self):
            return self.rfile.read(int(self.headers.get("Content-Length", 0)))

        def _not_emulated(self):
            self._reply_json(404, {"error": f"{self.command} {self.path} is not emulated"})

        def _reply_json(self, status, value):
            self._reply(status, json.dumps(value).encode(), "application/json")

        def _reply(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_request(self, code="-", size="-"):
            if int(code) >= 400:
                super().log_request(code, size)

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
