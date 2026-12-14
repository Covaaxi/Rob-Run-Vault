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
# Endpoints we proxy live from MetaForge (public game data only).
PROXY_API = {"servers", "players", "items", "shipments"}
CACHE_DIR = os.path.join(BASE_DIR, "cache")


CTYPES = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
    ".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg",
    ".svg": "image/svg+xml", ".ico": "image/x-icon",
}


def fetch_bytes(url, timeout=12):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "*/*",
        "Referer": "https://metaforge.app/rob-run/",
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.headers.get("Content-Type", "application/octet-stream")


def fetch_json(url, timeout=12):
    return fetch_bytes(url, timeout)[0]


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
        from urllib.parse import urlparse, parse_qs, quote
        parsed = urlparse(self.path)
        path = parsed.path
        query = ("?" + parsed.query) if parsed.query else ""

        # --- live API proxy ----------------------------------------------
        if path.startswith("/api/"):
            name = path[len("/api/"):]
            if name in PROXY_API:
                url = f"{METAFORGE}/{name}{query if name == 'servers' else ''}"
                # items & shipments are cached to data/ so they work offline next time
                cacheable = name in ("items", "shipments")
                data_file = os.path.join(BASE_DIR, "data", name + ".json")
                try:
                    data = fetch_json(url)
                    if cacheable:
                        try:
                            os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
                            with open(data_file, "wb") as fh:
                                fh.write(data)
                        except OSError:
                            pass
                    self._send(200, data)
                except Exception as e:
                    # offline: fall back to the cached snapshot if we have one
                    if cacheable and os.path.isfile(data_file):
                        with open(data_file, "rb") as fh:
                            self._send(200, fh.read())
                    else:
                        self._send(502, json.dumps({"error": "live fetch failed", "detail": str(e)}))
                return
            self._send(404, json.dumps({"error": "unknown api"}))
            return

        # --- image cache proxy: /img?icon=<slug> -------------------------
        if path == "/img":
            qs = parse_qs(parsed.query)
            icon = (qs.get("icon") or [""])[0]
            if not icon or not all(c.isalnum() or c in "_-" for c in icon):
                self._send(400, "bad icon", "text/plain")
                return
            os.makedirs(CACHE_DIR, exist_ok=True)
            cached = os.path.join(CACHE_DIR, icon + ".webp")
            if os.path.isfile(cached):
                with open(cached, "rb") as fh:
                    self._send(200, fh.read(), "image/webp")
                return
            try:
                data, ctype = fetch_bytes(
                    f"https://static.metaforge.app/rob-run/items/{quote(icon)}.webp")
                try:
                    with open(cached, "wb") as fh:
                        fh.write(data)
                except OSError:
                    pass
                self._send(200, data, "image/webp")
            except Exception:
                self._send(404, "image unavailable", "text/plain")
            return

        # --- static files (allows data/ and cache/ subfolders) -----------
        name = path.lstrip("/") or "index.html"
        safe = os.path.normpath(name).replace("\\", "/")
        if safe.startswith("..") or os.path.isabs(safe):
            safe = os.path.basename(safe)
        full = os.path.join(BASE_DIR, *safe.split("/"))
        # only serve inside BASE_DIR
        if os.path.commonpath([os.path.abspath(full), os.path.abspath(BASE_DIR)]) != os.path.abspath(BASE_DIR):
            self._send(403, "forbidden", "text/plain")
            return
        if os.path.isfile(full):
            ext = os.path.splitext(full)[1].lower()
            try:
                with open(full, "rb") as fh:
                    self._send(200, fh.read(), CTYPES.get(ext, "application/octet-stream"))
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
