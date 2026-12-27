import argparse

from .screen import Screen
from .server import create_server

DEFAULT_PORT = 8072


def main():
    parser = argparse.ArgumentParser(prog="busy_emulator", description="A BUSY Bar display in your browser")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    port = parser.parse_args().port
    server = create_server(Screen(), port)
    print(f"Open http://127.0.0.1:{port} to see the bar. Press Ctrl-C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
