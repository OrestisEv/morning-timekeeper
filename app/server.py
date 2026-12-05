"""Morning Timekeeper - tiny web server for the Synology NAS.

Serves the app from ./static and keeps the settings in /data/settings.json.
Uses only the Python standard library, so the container needs no installs.
"""
import json
import os
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(APP_DIR, "static")
DATA_DIR = os.environ.get("DATA_DIR", "/data")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
PORT = int(os.environ.get("PORT", "8700"))
MAX_BYTES = 64 * 1024


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def end_headers(self):
        # Always fetch the newest version, so edits show up right away.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def list_directory(self, path):
        self.send_error(404)
        return None

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _route(self):
        return self.path.split("?", 1)[0]

    def do_GET(self):
        route = self._route()
        if route == "/health":
            return self._json(200, {"ok": True})
        if route == "/api/settings":
            try:
                with open(SETTINGS_FILE, encoding="utf-8") as f:
                    return self._json(200, json.load(f))
            except (FileNotFoundError, json.JSONDecodeError):
                return self._json(200, {})
        return super().do_GET()

    def do_PUT(self):
        if self._route() != "/api/settings":
            return self._json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BYTES:
            return self._json(413, {"error": "settings too large or empty"})
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except Exception:
            return self._json(400, {"error": "invalid settings"})
        os.makedirs(DATA_DIR, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, SETTINGS_FILE)
        return self._json(200, {"ok": True})

    def log_message(self, fmt, *args):
        # Keep the container log quiet except for settings saves and errors.
        first = str(args[0]) if args else ""
        if "PUT" in first or (len(args) > 1 and str(args[1]).startswith(("4", "5"))):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    print(f"Morning Timekeeper running on port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
