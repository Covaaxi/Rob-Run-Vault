#!/usr/bin/env python3
"""
Rob Run Command Center - local launcher.

Serves the offline dashboard (index.html) from a tiny local web server and,
when you're online, proxies MetaForge's public server/player endpoints
server-side -- which sidesteps the browser's cross-origin (CORS) block, so the
"Servers & Wipe" tab shows a live, auto-refreshing list.

Pure Python standard library: no pip installs, works offline (the dashboard
falls back to its bundled snapshot if the live fetch fails).

Usage:
    python robrun_app.py                # opens http://localhost:8755 in your browser
    python robrun_app.py --port 9000    # choose a port
    python robrun_app.py --no-browser   # don't auto-open the browser
"""
import argparse
import json
import os
import sys
import threading
import webbrowser
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Base directory: works both as a plain script and as a PyInstaller one-file exe.
BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))

METAFORGE = "https://metaforge.app/api/rob-run"
# A real browser User-Agent: MetaForge serves bot-like clients a 403, so we
# present as a normal browser. We send no personal data of any kind.
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

ALLOWED_STATIC = {"", "index.html", "favicon.ico"}


def fetch_json(url, timeout=10):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/json,text/plain,*/*",
        "Referer": "https://metaforge.app/rob-run/servers",
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):  # quiet console
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        query = self.path[len(path):]  # keeps leading '?'

        # --- live proxy ---------------------------------------------------
        if path == "/api/servers" or path == "/api/players":
            endpoint = "servers" if path.endswith("servers") else "players"
            url = f"{METAFORGE}/{endpoint}{query if endpoint == 'servers' else ''}"
            try:
                data = fetch_json(url)
                self._send(200, data)
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as e:
                self._send(502, json.dumps({"error": "live fetch failed", "detail": str(e)}))
            return

        # --- static files -------------------------------------------------
        name = path.lstrip("/")
        if name == "":
            name = "index.html"
        # prevent path traversal; only serve files that sit next to this script
        safe = os.path.normpath(name).replace("\\", "/")
        if safe.startswith("..") or "/" in safe and safe not in ("index.html",):
            # allow only files directly in BASE_DIR
            safe = os.path.basename(safe)
        full = os.path.join(BASE_DIR, safe)
        if os.path.isfile(full):
            ctype = "text/html; charset=utf-8" if full.endswith(".html") else "application/octet-stream"
            try:
                with open(full, "rb") as fh:
                    self._send(200, fh.read(), ctype)
            except OSError:
                self._send(500, "read error", "text/plain")
        else:
            self._send(404, "Not found", "text/plain")


def main():
    ap = argparse.ArgumentParser(description="Rob Run Command Center launcher")
    ap.add_argument("--port", type=int, default=8755)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()

    index = os.path.join(BASE_DIR, "index.html")
    if not os.path.isfile(index):
        print("ERROR: index.html not found next to this program:", BASE_DIR)
        sys.exit(1)

    # Pick a free port if the preferred one is taken.
    port = args.port
    httpd = None
    for p in range(args.port, args.port + 20):
        try:
            httpd = ThreadingHTTPServer((args.host, p), Handler)
            port = p
            break
        except OSError:
            continue
    if httpd is None:
        print("ERROR: could not bind a port in range", args.port, "-", args.port + 19)
        sys.exit(1)

    url = f"http://{args.host}:{port}/"
    print("=" * 56)
    print("  ROB RUN  Command Center")
    print("  Serving:", url)
    print("  Live server/player data: proxied when you're online")
    print("  Offline: the dashboard uses its bundled snapshot")
    print("  Press Ctrl+C to stop.")
    print("=" * 56)

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        httpd.shutdown()


if __name__ == "__main__":
    main()
