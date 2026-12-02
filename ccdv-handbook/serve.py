#!/usr/bin/env python3
"""Dev server (cross-platform, stdlib only).

- Builds index.html, serves the project at http://127.0.0.1:8760/
- Watches the files in src/; on any change it rebuilds automatically and
  the open page reloads itself (live reload via the /_live endpoint).
"""
import http.server
import pathlib
import threading
import time
import webbrowser

import build

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
PORT = 8760
WATCHED = ["handbook.md", "mock-exam.md", "template.html", "marked.min.js"]

state = {"stamp": time.time()}


def newest_mtime() -> float:
    return max((SRC / f).stat().st_mtime for f in WATCHED)


def watcher() -> None:
    last = newest_mtime()
    while True:
        time.sleep(1)
        try:
            now = newest_mtime()
            if now != last:
                last = now
                build.build()
                state["stamp"] = time.time()
                print("[watch] change detected -> rebuilt index.html", flush=True)
        except Exception as exc:  # keep watching even if a build fails
            print(f"[watch] error: {exc}", flush=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self) -> None:
        if self.path == "/_live":
            body = str(state["stamp"]).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def log_message(self, *args) -> None:  # keep the console quiet
        pass


def main() -> None:
    n = build.build()
    print(f"[build] index.html ready ({n:,} bytes)")
    threading.Thread(target=watcher, daemon=True).start()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"[serve] {url}  (watching src/{', '.join(WATCHED)})", flush=True)
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[serve] stopped")


if __name__ == "__main__":
    main()
