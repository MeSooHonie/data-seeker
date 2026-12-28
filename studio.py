# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""A private UI for one preselected document root and one local index."""
import hashlib
import os
import http.server
import json
from pathlib import Path
import re
import secrets
import sqlite3
import threading
import webbrowser

from briefing import parse_request, packet
from library_index import build, info, search

HERE = Path(__file__).resolve().parent
ASSETS = {"/": ("index.html", "text/html"), "/studio.css": ("studio.css", "text/css"),
          "/LICENSE": ("LICENSE", "text/plain"),
          **{"/" + n: (n, "text/javascript") for n in ("trace.js", "engine.js", "systems.js", "hardware.js", "app.js")}}
POLICY = ("default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
          "img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Do not log searches, selected filenames or client data.

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def send(self, status, payload, kind="application/json"):
        if isinstance(payload, dict):
            payload = json.dumps(payload).encode("utf8")
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", POLICY)
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        # Static Pages and the desktop share one document. Accept fingerprinted
        # browser assets without extending the local file allowlist.
        path = self.path
        if match := re.fullmatch(r"(/[a-z]+\.(?:js|css))\?v=[a-f0-9]{12}", path):
            path = match[1]
        if self.headers.get("Host") != self.server.authority or path not in ASSETS:
            return self.send(404, {"error": "Not found."})
        name, kind = ASSETS[path]
        data = (HERE / name).read_bytes()
        if path == "/":
            data = data.replace(b'data-session=""', b'data-session="' + self.server.token.encode() + b'"', 1)
        self.send(200, data, kind)

    def do_POST(self):
        s = self.server
        if (self.headers.get("Host") != s.authority or self.headers.get("Origin") != "http://" + s.authority
                or self.headers.get("X-Data-Seeker") != s.token
                or self.headers.get_content_type() != "application/json" or "Transfer-Encoding" in self.headers):
            return self.send(403, {"error": "Use the local studio window."})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 20_000:
                return self.send(413, {"error": "Invalid request size."})
            body = json.loads(self.rfile.read(n).decode("utf8"))
            if not isinstance(body, dict):
                raise ValueError("Send an object.")
            if not s.lock.acquire(blocking=False):
                return self.send(409, {"error": "An operation is in progress. Try again after it finishes."})
            try:
                response = self.api(body)
            finally:
                s.lock.release()
        except (ValueError, UnicodeError, RecursionError) as exc:
            return self.send(400, {"error": str(exc)[:350]})
        except (OSError, sqlite3.Error, RuntimeError):
            return self.send(500, {"error": "Cannot read the selected source or local index. Check disk space and access."})
        self.send(200, response)

    def api(self, body):
        s = self.server
        if self.path in ("/api/info", "/api/search") and s.db.exists():
            from library_index import ensure_source
            ensure_source(s.source, s.db)
        if self.path == "/api/info":
            return {"name": s.source.name or "Chosen folder", "stats": info(s.db) if s.db.exists() else None}
        if self.path == "/api/plan":
            return parse_request(body.get("request"))
        if self.path == "/api/build":
            params = parse_request(body.get("request"))
            return build(s.source, s.db, params["budget_bytes"],
                         "" if body.get("all") is True else params["topic"])
        if self.path == "/api/search":
            q = body.get("question")
            if not isinstance(q, str) or not 1 <= len(q) <= 1024:
                raise ValueError("Enter a question up to 1024 characters.")
            return packet(q, search(s.db, q, limit=24))
        raise ValueError("Unknown operation.")


def server(source, db):
    source, db = Path(source).expanduser().absolute(), Path(db).expanduser().absolute()
    if not source.is_dir() or source.is_symlink() or db.resolve().is_relative_to(source.resolve()):
        raise ValueError("Choose a document directory and keep the local index outside it.")
    if db.exists():
        from library_index import ensure_source
        ensure_source(source, db)
    service = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    service.authority = "127.0.0.1:" + str(service.server_port)
    service.source, service.db = source, db
    service.token, service.lock = secrets.token_hex(24), threading.Lock()
    return service


def serve(source, db, launch=True):
    if not source:
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            source = filedialog.askdirectory(title="Data Seeker · Choose a folder of approved text sources")
            root.destroy()
        except Exception as exc:
            raise ValueError("Use --source with a folder path if no folder picker is available.") from exc
        if not source:
            return 0
    if db is None:
        home = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "share"))
        finger = hashlib.sha256(os.fsencode(os.path.normcase(Path(source).expanduser().resolve()))).hexdigest()[:24]
        db = home / "DataSeeker" / ("library-" + finger + ".sqlite3")
    print("Local database", db)
    with server(source, db) as s:
        url = "http://" + s.authority + "/"
        print("Local Data Seeker studio", url, "\nPress Ctrl+C to close this session.")
        if launch:
            webbrowser.open(url)
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            pass
    return 0
