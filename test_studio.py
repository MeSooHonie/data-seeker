# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Exercise the real loopback studio with a disposable document collection."""

import hashlib
import http.client
import re
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

import studio


class StudioTests(unittest.TestCase):
    brief = "Use 1 MB to study photons"

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.root / "reference"
        self.source.mkdir()
        self.db = self.root / "local" / "catalog.db"
        (self.source / "light.md").write_text("Optics\nA sensor counts photons.\n", encoding="utf-8")
        (self.source / "other.txt").write_text("Coastal tides.\n", encoding="utf-8")
        self.service = studio.server(self.source, self.db)
        self.addCleanup(self.service.server_close)
        thread = threading.Thread(target=self.service.serve_forever,
                                  kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 3)
        self.addCleanup(self.service.shutdown)

    def request(self, path, body=None, *, method="POST", headers=None, status=200):
        service = self.service
        self.assertEqual(service.server_address[0], "127.0.0.1")
        defaults = {"Host": service.authority}
        if method == "POST":
            defaults.update({"Origin": "http://" + service.authority,
                             "X-Data-Seeker": service.token,
                             "Content-Type": "application/json"})
        for key, value in (headers or {}).items():
            if value is None:
                del defaults[key]
            else:
                defaults[key] = value
        if body is None and method == "POST":
            body = {}
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
        conn = http.client.HTTPConnection(*service.server_address, timeout=5)
        try:
            conn.request(method, path, body=body, headers=defaults)
            response = conn.getresponse()
            raw = response.read()
            self.assertEqual(response.status, status, f"{method} {path}")
            self.assertEqual(response.getheader("Cache-Control"), "no-store")
            self.assertEqual(response.getheader("Cross-Origin-Resource-Policy"), "same-origin")
            self.assertIn("frame-ancestors 'none'", response.getheader("Content-Security-Policy"))
            self.assertEqual(len(raw), int(response.getheader("Content-Length")))
            if method == "GET" and status == 200:
                return raw
            self.assertNotIn(service.token.encode(), raw)
            data = json.loads(raw)
            if status >= 400:
                self.assertTrue(data["error"])
            return data
        finally:
            conn.close()

    def test_shipped_assets_and_session(self):
        page = self.request("/", method="GET")
        self.assertIn(b'data-session="' + self.service.token.encode() + b'"', page)
        for name in ("app.js", "engine.js", "trace.js", "systems.js", "hardware.js", "studio.css"):
            self.assertIn(name.encode(), page)
            self.assertGreater(len(self.request("/" + name, method="GET")), 256)
        self.request("/library.sqlite3", method="GET", status=404)

    def test_browser_assets_have_current_cache_keys(self):
        page = self.request("/", method="GET").decode("utf-8")
        assets = re.findall(r'(?:src|href)="([^"]+\.(?:js|css))(?:\?v=([^"]+))?"', page)
        self.assertEqual({name for name, _ in assets},
                         {"app.js", "engine.js", "trace.js", "hardware.js", "systems.js", "studio.css"})
        for name, version in assets:
            data = self.request("/" + name, method="GET")
            digest = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()[:12]
            self.assertEqual(version, digest, f"Update the {name} cache key in index.html to {digest}")
            self.assertEqual(self.request(f"/{name}?v={version}", method="GET"), data)
        for path in ("/studio.py?v=aaaaaaaaaaaa", "/?v=aaaaaaaaaaaa", "/app.js?v=../../", "/app.js?token=1"):
            self.request(path, method="GET", status=404)

    def test_session_is_ephemeral_and_assets_are_allowlisted(self):
        # Test the substitution even when running without optional static assets.
        assets = self.root / "assets"
        assets.mkdir()
        (assets / "index.html").write_bytes(b'<html data-session=""></html>')
        with patch.object(studio, "HERE", assets):
            page = self.request("/", method="GET")
            self.assertIn(b'data-session="' + self.service.token.encode() + b'"', page)
            self.request("/", method="GET", headers={"Host": "example.invalid"}, status=404)
            for path in ("/../reference/light.md", "/%2e%2e/reference/light.md",
                         "/studio.py", "/api/info", "/local/catalog.db"):
                self.request(path, method="GET", status=404)
        with studio.server(self.source, self.db) as other:
            self.assertNotEqual(other.token, self.service.token)
            self.request("/api/info", headers={"X-Data-Seeker": other.token}, status=403)

    def test_rejects_foreign_and_incomplete_posts_before_work(self):
        bad = [{"Host": "example.invalid"}, {"Origin": "https://example.invalid"},
               {"Origin": None}, {"Origin": "null"}, {"X-Data-Seeker": None},
               {"X-Data-Seeker": "wrong"}, {"Content-Type": "text/plain"},
               {"Transfer-Encoding": "chunked"}]
        for headers in bad:
            with self.subTest(field=next(iter(headers))):
                self.request("/api/build", {"request": self.brief}, headers=headers, status=403)
        self.assertFalse(self.db.exists())

    def test_invalid_payloads_and_limits_release_operation_lock(self):
        for body in (b"{", b"\xff", [], {"request": "Study photons"},
                     {"request": "Use 1 MB and 2 GB to study photons"}):
            self.request("/api/plan", body, status=400)
        self.request("/api/plan", b"", status=413)
        self.request("/api/plan", b" " * 20_001, status=413)
        self.request("/api/build", {"request": "Use 0.01 MB to study photons"}, status=400)
        self.request("/api/unrecognized", status=400)
        for q in (None, "", "a" * 1025):
            self.request("/api/search", {"question": q}, status=400)
        with self.service.lock:
            self.request("/api/build", {"request": self.brief}, status=409)
        self.assertIsNone(self.request("/api/info")["stats"])
        self.assertFalse(self.db.exists())

    def test_brief_to_evidence_uses_only_the_chosen_folder(self):
        outside = self.root / "elsewhere"
        outside.mkdir()
        (outside / "outside.txt").write_text("Unrelated photons.\n", encoding="utf-8")
        payload = {"request": self.brief, "source": str(outside), "db": str(outside / "wrong.db")}
        self.assertEqual(self.request("/api/plan", payload),
                         {"topic": "photons", "budget_bytes": 1_000_000})
        self.assertFalse(self.db.exists())
        built = self.request("/api/build", payload)
        self.assertEqual(built["files"], 1)
        self.assertLessEqual(built["bytes"], 1_000_000)
        self.assertEqual(built["bytes"], self.db.stat().st_size)
        self.assertFalse((outside / "wrong.db").exists())
        meta = self.request("/api/info")
        self.assertEqual(meta["name"], self.source.name)
        self.assertEqual(meta["stats"], built)
        evidence = self.request("/api/search", {"question": "What counts photons?"})
        self.assertNotIn(str(self.root), str(evidence))
        self.assertEqual(len(evidence["sources"]), 1)
        source = evidence["sources"][0]
        self.assertEqual((source["id"], source["path"], source["start"], source["end"]),
                         ("S1", "light.md", 1, 2))
        self.assertIn("A sensor counts photons.", evidence["prompt"])
        self.assertIn("S1", evidence["prompt"])
        self.assertFalse(self.request("/api/search", {"question": "tides"})["sources"])
        self.assertEqual(self.request("/api/build", {**payload, "all": True})["files"], 2)
        tide = self.request("/api/search", {"question": "tides"})
        self.assertEqual(tide["sources"][0]["path"], "other.txt")

    def test_failed_refresh_after_disconnect_keeps_the_local_snapshot(self):
        old = self.request("/api/build", {"request": self.brief})
        self.source.rename(self.root / "temporarily-unavailable")
        try:
            self.request("/api/build", {"request": self.brief}, status=400)
            self.assertEqual(self.db.stat().st_size, old["bytes"])
        finally:
            (self.root / "temporarily-unavailable").rename(self.source)
        self.assertEqual(self.request("/api/info")["stats"], old)
        results = self.request("/api/search", {"question": "photons"})
        self.assertEqual(len(results["sources"]), 1)

    def test_cannot_attach_unrelated_source_or_put_index_in_source(self):
        self.request("/api/build", {"request": self.brief})
        other = self.root / "different-source"
        other.mkdir()
        for root, db in ((other, self.db), (self.root / "missing", self.db),
                         (self.source, self.source / "in-tree.db")):
            with self.subTest(source=root.name), self.assertRaises(ValueError):
                with studio.server(root, db):
                    self.fail("An invalid source and index pair was accepted.")

    def test_source_binding_rechecked_if_local_database_is_replaced(self):
        self.request("/api/build", {"request": self.brief})
        unrelated = self.root / "separate-source"
        unrelated.mkdir()
        (unrelated / "paper.md").write_text("Photons from a different library.", encoding="utf-8")
        another_db = self.root / "another.db"
        studio.build(unrelated, another_db, 1_000_000)
        another_db.replace(self.db)
        for path in ("/api/info", "/api/search"):
            with self.subTest(path=path):
                response = self.request(path, {"question": "photons"}, status=400)
                self.assertEqual(set(response), {"error"})
                self.assertNotIn("different library", response["error"])


if __name__ == "__main__":
    unittest.main()
