"""Morning Timekeeper - tiny web server for the Synology NAS.

Serves the app from ./static and keeps its data in /data:
  settings.json  - schedule, language, colours, children
  stars.json     - stars per day and child, e.g. {"2026-12-08": {"k1a2b3c": true}}
Uses only the Python standard library, so the container needs no installs.
"""
import json
import os
import re
import tempfile
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

APP_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(APP_DIR, "static")
DATA_DIR = os.environ.get("DATA_DIR", "/data")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
STARS_FILE = os.path.join(DATA_DIR, "stars.json")
PORT = int(os.environ.get("PORT", "8700"))
MAX_BYTES = 64 * 1024

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
KID_RE = re.compile(r"^[a-z0-9]{1,12}$")
LOCK = threading.Lock()


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def write_json(path, data):
    os.makedirs(DATA_DIR, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=DATA_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
    os.replace(tmp_path, path)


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

    def _body(self):
        """Return the request body as a dict, or None if it is missing/invalid/too big."""
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length <= 0 or length > MAX_BYTES:
            return None
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            return None
        return data if isinstance(data, dict) else None

    def do_GET(self):
        route = self._route()
        if route == "/health":
            return self._json(200, {"ok": True})
        if route == "/api/settings":
            return self._json(200, read_json(SETTINGS_FILE))
        if route == "/api/stars":
            return self._json(200, read_json(STARS_FILE))
        return super().do_GET()

    def do_PUT(self):
        if self._route() != "/api/settings":
            return self._json(404, {"error": "not found"})
        data = self._body()
        if data is None:
            return self._json(400, {"error": "invalid settings"})
        with LOCK:
            write_json(SETTINGS_FILE, data)
        return self._json(200, {"ok": True})

    def do_POST(self):
        # Give or remove one star: {"date": "2026-12-08", "kid": "k1a2b3c", "star": true}
        if self._route() != "/api/stars":
            return self._json(404, {"error": "not found"})
        data = self._body()
        if (
            data is None
            or not DATE_RE.match(str(data.get("date", "")))
            or not KID_RE.match(str(data.get("kid", "")))
            or not isinstance(data.get("star"), bool)
        ):
            return self._json(400, {"error": "invalid star"})
        date, kid = data["date"], data["kid"]
        with LOCK:
            stars = read_json(STARS_FILE)
            day = stars.get(date) if isinstance(stars.get(date), dict) else {}
            if data["star"]:
                day[kid] = True
            else:
                day.pop(kid, None)
            if day:
                stars[date] = day
            else:
                stars.pop(date, None)
            write_json(STARS_FILE, stars)
        return self._json(200, {"ok": True})

    def log_message(self, fmt, *args):
        # Keep the container log quiet except for saves and errors.
        first = str(args[0]) if args else ""
        if "PUT" in first or "POST" in first or (len(args) > 1 and str(args[1]).startswith(("4", "5"))):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    print(f"Morning Timekeeper running on port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
