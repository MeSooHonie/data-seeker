# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Offline invariants for the document index. No user files required."""
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest import mock

import library_index as lib


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.folder = Path(self.work.name) / "notes"
        self.folder.mkdir()
        # Exercise URL escaping on SQLite paths, including spaces.
        self.db = self.folder.parent / "local #1" / "data.sqlite3"

    def write(self, name, content):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(content.encode() if isinstance(content, str) else content)
        return path

    def build(self, budget=2**20, **kwargs):
        stats = lib.build(self.folder, self.db, budget, **kwargs)
        self.assertEqual(stats, lib.info(self.db))
        self.assertLessEqual(stats["bytes"], budget)
        self.assertEqual(self.db.stat().st_size, stats["bytes"])
        self.assertNotIn(str(self.folder), json.dumps(stats))
        return stats

    def test_duplicate_aliases_and_renaming(self):
        first = self.write("z.md", "cedar spruce")
        second = self.write("a/one.TXT", "cedar spruce")
        s = self.build()
        self.assertEqual((s["files"], s["scanned"], s["source_bytes"]), (1, 2, 12))
        self.assertEqual(s["skipped"]["duplicate"], 1)
        self.assertEqual(lib.search(self.db, "cedar")[0]["path"], "a/one.TXT")
        second.unlink()
        first.rename(self.folder / "moved.rst")
        self.assertEqual(self.build()["reused"], 1)
        self.assertEqual(lib.search(self.db, "spruce")[0]["path"], "moved.rst")

    def test_content_change_same_size_and_timestamp_and_deletion(self):
        path = self.write("tree.txt", "spruce")
        self.write("river.txt", "salmon")
        self.build()
        old = path.stat()
        self.write("tree.txt", "maples")
        os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
        self.assertEqual(self.build()["reused"], 1)
        self.assertFalse(lib.search(self.db, "spruce"))
        self.assertEqual(len(lib.search(self.db, "maples")), 1)
        path.unlink()
        s = self.build()
        self.assertEqual(s["files"], 1)
        self.assertFalse(lib.search(self.db, "maples"))
        self.assertEqual(len(lib.search(self.db, "salmon")), 1)

    def test_topic_change_and_quoted_query(self):
        self.write("north.txt", "Glacier and café. Pluie.")
        self.write("west.txt", "Orchard in summer")
        self.write("east.txt", "Maple syrup")
        s = self.build(topic="the cafe OR orchard")
        self.assertEqual(s["files"], 2)
        self.assertEqual(s["skipped"]["off_topic"], 1)
        self.assertEqual(lib.search(self.db, '"cafe" OR NOT * (:)')[0]["path"], "north.txt")
        self.assertEqual(self.build(topic="orchard")["reused"], 1)
        self.assertEqual(lib.search(self.db, "Glacier"), [])
        self.assertEqual(self.build(topic="maple")["files"], 1)
        self.assertEqual(lib.search(self.db, "orchard"), [])

    def test_line_boundaries_and_precision(self):
        text = "\ufeff\r\n" + "x" * 2401 + "\r\n\r\n" + "mark \n" * 400
        self.write("data.txt", text)
        s = self.build()
        hits = lib.search(self.db, "mark", limit=100)
        self.assertGreaterEqual(s["chunks"], 4)
        self.assertTrue(all(1 <= row["start"] <= row["end"] <= 403 for row in hits))
        self.assertEqual(sum(r["text"].count("mark") for r in hits), 400)
        self.assertTrue(all(0 < len(r["text"]) <= 1200 for r in hits))
        self.assertTrue(all(r["score"] > 0 for r in hits))
        self.assertEqual(len(lib.search(self.db, "mark", limit=1)), 1)

    def test_bm25_and_literal_search(self):
        self.write("one.md", "orchid " * 12)
        self.write("two.md", "orchid " + "daisy " * 11)
        self.build()
        hits = lib.search(self.db, 'orchid"\'); DROP TABLE docs; --')
        self.assertEqual(hits[0]["path"], "one.md")
        self.assertGreater(hits[0]["score"], hits[1]["score"])
        self.assertEqual(lib.info(self.db)["files"], 2)

    def test_exclusions(self):
        self.write("Credentials.md", "ignore")
        self.write("private/a.txt", "ignore")
        self.write("My API_Key.txt", "ignore")
        self.write(".cache/not.txt", "ignore")
        self.write("cache.sqlite3", "ignore")
        self.write("blank.txt", "\r\n  ")
        self.write("binary.txt", b"\0ignore")
        self.write("bad.txt", b"\xff")
        self.write("oversize.txt", "X" * 11)
        self.write("safe.md", "hello")
        skipped = self.build(max_file_bytes=10)["skipped"]
        self.assertEqual(skipped, dict(oversize=1, binary=1, encoding=1, sensitive_name=3,
                                       extension=1, empty=1, hidden=1))
        self.assertEqual(lib.search(self.db, "ignore"), [])

    def test_links_and_specials(self):
        beyond = self.folder.parent / "elsewhere"
        beyond.mkdir()
        note = beyond / "info.md"
        note.write_text("outside")
        try:
            (self.folder / "link.md").symlink_to(note)
            (self.folder / "other").symlink_to(beyond, target_is_directory=True)
            os.link(note, self.folder / "alias.md")
        except OSError:
            self.skipTest("Filesystem lacks link creation permissions")
        if hasattr(os, "mkfifo"):
            os.mkfifo(self.folder / "pipe.txt")
        s = self.build()
        self.assertEqual(s["files"], 0)
        self.assertEqual(s["skipped"]["link"], 2)
        self.assertEqual(s["skipped"]["hardlink"], 1)
        self.assertFalse(lib.search(self.db, "outside"))

    def test_budget_failure_rolls_back_and_can_retry(self):
        original = self.write("a.txt", "old snapshot")
        before = self.build()
        original.unlink()
        new = self.write("b.txt", "tunnel " * 60000)
        with self.assertRaisesRegex(ValueError, "exhausted"):
            self.build(131073)
        self.assertEqual(lib.info(self.db), before)
        self.assertEqual(lib.search(self.db, "snapshot")[0]["path"], "a.txt")
        self.assertFalse(lib.search(self.db, "tunnel"))
        new.write_text("smaller tunnel")
        self.assertEqual(self.build(131073)["files"], 1)
        self.assertEqual(lib.search(self.db, "tunnel")[0]["path"], "b.txt")

    def test_first_build_full_or_interrupted(self):
        self.write("b.txt", "tunnel " * 60000)
        with self.assertRaisesRegex(ValueError, "exhausted"):
            self.build(131072)
        self.assertFalse(self.db.exists())
        with mock.patch.object(lib, "_read", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.build()
        self.assertFalse(self.db.exists())

    def test_collision_and_space_reserve(self):
        with self.assertRaises(ValueError):
            lib.build(self.folder, self.folder / "index.sqlite", 2**20)
        with mock.patch("shutil.disk_usage", return_value=mock.Mock(free=1024)):
            with self.assertRaisesRegex(ValueError, "Insufficient disk space"):
                self.build()
        self.assertFalse(self.db.exists())
        self.db.write_text("other data")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(self.db.read_text(), "other data")
        self.db.unlink()
        con = sqlite3.connect(self.db)
        con.execute("CREATE TABLE unrelated(id INTEGER PRIMARY KEY)")
        con.close()
        before = self.db.read_bytes()
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(self.db.read_bytes(), before)

    def test_another_folder_cannot_overwrite_snapshot(self):
        self.write("sample.md", "orchard")
        self.build()
        other = self.folder.parent / "second"
        other.mkdir()
        with self.assertRaisesRegex(ValueError, "another folder"):
            lib.build(other, self.db, 2**20)
        self.assertEqual(lib.search(self.db, "orchard")[0]["text"], "orchard")

    def test_source_guard_is_read_only(self):
        self.write("one.md", "cedar")
        self.build()
        before = self.db.read_bytes()
        lib.ensure_source(self.folder, self.db)
        alt = self.folder.parent / "other"
        alt.mkdir()
        with self.assertRaisesRegex(ValueError, "another folder"):
            lib.ensure_source(alt, self.db)
        self.assertEqual(self.db.read_bytes(), before)

    def test_validation(self):
        for bad in (0, -1, 1.5, 1024, True):
            with self.assertRaises(ValueError):
                self.build(bad)
        self.build()
        for bad in ("", "*", "a and the", "x" * 97, "1 " * 2000):
            with self.assertRaises(ValueError):
                lib.search(self.db, bad)
        for bad in (0, 101, 2.5, True):
            with self.assertRaises(ValueError):
                lib.search(self.db, "term", bad)


if __name__ == "__main__":
    unittest.main()
