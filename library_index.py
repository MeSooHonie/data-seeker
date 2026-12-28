# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Local, bounded FTS5 index of a user-selected text tree. No remote calls.

Each successful build is a single snapshot. Content hashes permit unchanged
documents (including renames) to keep their existing FTS rows. A failed refresh
rolls back the entire job. Keep the DB on local disk, outside the source tree.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import unicodedata

_APP_ID = 0x44534B31  # DSK1
_SCHEMA = 1
_RESERVE = 64 * 1024**2
_WORD = re.compile(r"[^\W_]+")
_STOP = frozenset(("a an and are as at be by for from how i in is it of on or that "
                   "the this to what when where which who why with about").split())
_SECRET = re.compile(
    r"(?:^|[.\s_-])(?:secrets?|credentials?|passwords?|passwd|tokens?|private|"
    r"confidential|(?:api|private)[ _-]?keys?|id_rsa|id_ed25519|keys?|"
    r"recovery[ _-]?(?:codes?|phrases?)|seed[ _-]?phrases?)(?:$|[.\s_-])", re.I)
_EXTENSIONS = {".md", ".rst", ".txt"}
_MAX_PASSAGE = 1200
_DEFAULT_FILE_CAP = 8 * 1024**2


def _fold(word):
    return "".join(c for c in unicodedata.normalize("NFD", word.casefold())
                   if not unicodedata.combining(c))


def _terms(value):
    if not isinstance(value, str) or len(value) > 2048:
        raise ValueError("Use at most 2048 characters for the topic or search.")
    terms = {}
    for word in _WORD.findall(value):
        key = _fold(word)
        if key and key not in _STOP:
            terms.setdefault(key, word)
    if len(terms) > 32 or any(len(w) > 96 for w in terms.values()):
        raise ValueError("Use at most 32 search terms of up to 96 characters each.")
    if value.strip() and not terms:
        raise ValueError("Include a specific keyword, such as 'solar' or 'timber'.")
    return terms


def _is_link(meta):
    # Windows junctions are reparse points even on Python 3.11.
    return stat.S_ISLNK(meta.st_mode) or bool(
        getattr(meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _skip(stats, reason):
    skipped = stats["skipped"]
    skipped[reason] = skipped.get(reason, 0) + 1


def _walk(folder, stats, depth=0):
    """Stream directory entries. Never follow a link or open a device."""
    with os.scandir(folder) as entries:
        for entry in entries:
            name = entry.name
            # Windows DirEntry may report zero for device, inode and link count.
            meta = (os.stat(entry.path, follow_symlinks=False) if os.name == "nt"
                    else entry.stat(follow_symlinks=False))
            if _is_link(meta):
                _skip(stats, "link")
            elif name.startswith((".", "~")) or getattr(
                    meta, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_HIDDEN:
                _skip(stats, "hidden")
            elif _SECRET.search(name):
                _skip(stats, "sensitive_name")
            elif stat.S_ISDIR(meta.st_mode):
                if depth >= 64:
                    _skip(stats, "depth")
                else:
                    yield from _walk(entry.path, stats, depth + 1)
            elif not stat.S_ISREG(meta.st_mode):
                _skip(stats, "special")
            elif Path(name).suffix.casefold() not in _EXTENSIONS:
                _skip(stats, "extension")
            elif meta.st_nlink > 1:
                _skip(stats, "hardlink")
            else:
                stats["scanned"] += 1
                yield Path(entry.path), meta


def _read(path, meta, cap, stats):
    if meta.st_size > cap:
        _skip(stats, "oversize")
        return None
    flags = (os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) |
             getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0))
    with os.fdopen(os.open(path, flags), "rb") as stream:
        before = os.fstat(stream.fileno())
        if (not stat.S_ISREG(before.st_mode) or before.st_nlink > 1 or
                not os.path.samestat(before, meta)):
            raise OSError("Source changed during scan. Retry on a stable folder.")
        data = stream.read(min(cap, before.st_size) + 1)
        after = os.fstat(stream.fileno())
        if (len(data) != after.st_size or before.st_size != after.st_size
                or before.st_mtime_ns != after.st_mtime_ns):
            raise OSError("Source changed during read. Retry on a stable folder.")
    if len(data) > cap:
        _skip(stats, "oversize")
        return None
    if b"\x00" in data:
        _skip(stats, "binary")
        return None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        _skip(stats, "encoding")
        return None
    if not text.strip():
        _skip(stats, "empty")
        return None
    return hashlib.sha256(data).digest(), len(data), text


def _passages(text):
    """Keep line references even on lines longer than a passage."""
    chunk, first, last = "", 0, 0
    for number, line in enumerate(io.StringIO(text, newline=None), 1):
        if chunk and len(chunk) + len(line) > _MAX_PASSAGE:
            if chunk.strip():
                yield first, last, chunk.strip()
            chunk = ""
        offset = 0
        while len(line) - offset > _MAX_PASSAGE:
            end = offset + _MAX_PASSAGE
            space = line.rfind(" ", offset + _MAX_PASSAGE // 2, end)
            if space != -1:
                end = space + 1
            if block := line[offset:end].strip():
                yield number, number, block
            offset = end
        rest = line[offset:]
        if not chunk:
            if not rest.strip():
                continue
            first = number
        chunk += rest
        if rest.strip():
            last = number
    if chunk.strip():
        yield first, last, chunk.strip()


def _database_path(db):
    path = Path(db).expanduser()
    if path.name in {"", ".", ".."}:
        raise ValueError("Choose a local database filename.")
    return path.parent.resolve() / path.name


def _check_existing(path):
    meta = path.lstat()
    if not stat.S_ISREG(meta.st_mode) or _is_link(meta) or meta.st_nlink > 1:
        raise ValueError("The index must be a regular local file without links.")
    # Inspect before SQLite opens a potentially unrelated file for writing.
    with path.open("rb") as stream:
        head = stream.read(72)
    if (head[:16] != b"SQLite format 3\x00" or
            int.from_bytes(head[68:72], "big") != _APP_ID or
            int.from_bytes(head[60:64], "big") != _SCHEMA):
        raise ValueError("Choose a new filename or a compatible Data Seeker index.")
    return meta.st_size


def _open(path, mode):
    con = sqlite3.connect(path.as_uri() + "?mode=" + mode, uri=True, timeout=5,
                          isolation_level=None)
    con.execute("PRAGMA trusted_schema=OFF")
    con.execute("PRAGMA cache_size=-8192")
    return con


def _init(con):
    con.execute(f"PRAGMA application_id={_APP_ID}")
    con.execute(f"PRAGMA user_version={_SCHEMA}")
    con.execute("CREATE TABLE snapshot (origin TEXT, generation INTEGER, stats TEXT)")
    con.execute("""CREATE TABLE docs (
        id INTEGER PRIMARY KEY, digest BLOB UNIQUE, path TEXT NOT NULL,
        generation INTEGER, lo INTEGER, hi INTEGER)""")
    con.execute("""CREATE VIRTUAL TABLE passages USING fts5(
        body, doc UNINDEXED, first UNINDEXED, last UNINDEXED,
        tokenize='unicode61 remove_diacritics 2')""")


def _refresh(con, folder, stats, cap, terms, generation):
    for path, meta in _walk(folder, stats):
        rel = path.relative_to(folder).as_posix()
        if any(unicodedata.category(c) in {"Cc", "Cs"} for c in rel):
            _skip(stats, "invalid_path")
            continue
        source = _read(path, meta, cap, stats)
        if source is None:
            continue
        digest, size, text = source
        old = con.execute(
            "SELECT id, generation, lo, hi FROM docs WHERE digest=?", (digest,)
        ).fetchone()
        if old and old[1] == generation:
            # Select a stable citation independently of directory iteration order.
            con.execute("UPDATE docs SET path=min(path,?) WHERE id=?", (rel, old[0]))
            _skip(stats, "duplicate")
            continue
        if terms and not any(_fold(w[0]) in terms for w in _WORD.finditer(text)
                             if w.end() - w.start() <= 96):
            _skip(stats, "off_topic")
            continue
        if old:
            doc, _, lo, hi = old
            con.execute("UPDATE docs SET path=?, generation=? WHERE id=?",
                        (rel, generation, doc))
            stats["reused"] += 1
        else:
            doc = con.execute("INSERT INTO docs(digest,path,generation) VALUES (?,?,?)",
                              (digest, rel, generation)).lastrowid
            lo = hi = None
            for first, last, body in _passages(text):
                hi = con.execute(
                    "INSERT INTO passages(body,doc,first,last) VALUES (?,?,?,?)",
                    (body, doc, first, last)).lastrowid
                if lo is None:
                    lo = hi
            con.execute("UPDATE docs SET lo=?, hi=? WHERE id=?", (lo, hi, doc))
        stats["files"] += 1
        stats["chunks"] += hi - lo + 1
        stats["source_bytes"] += size
    # One contiguous range per document. Never keep stale hits after a refresh.
    for lo, hi in con.execute("SELECT lo,hi FROM docs WHERE generation<>?", (generation,)):
        con.execute("DELETE FROM passages WHERE rowid BETWEEN ? AND ?", (lo, hi))
    con.execute("DELETE FROM docs WHERE generation<>?", (generation,))


def _folder_and_key(root):
    folder = Path(root).expanduser()
    if not folder.is_dir() or _is_link(folder.lstat()):
        raise ValueError("Choose an existing source directory, not a link.")
    folder = folder.resolve(strict=True)
    origin = hashlib.sha256(os.fsencode(os.path.normcase(folder))).hexdigest()
    return folder, origin


def ensure_source(root, db):
    """Check the selected source against an existing index before serving it."""
    _, origin = _folder_and_key(root)
    path = _database_path(db)
    _check_existing(path)
    con = _open(path, "ro")
    try:
        prev = con.execute("SELECT origin FROM snapshot").fetchone()
        if not prev or prev[0] != origin:
            raise ValueError("This index belongs to another folder. Choose a new filename.")
    finally:
        con.close()


def build(root, db, budget_bytes, topic="", *, max_file_bytes=_DEFAULT_FILE_CAP):
    """Refresh the index atomically. The budget covers the main SQLite file.

    Optional topic is an OR filter on non-stop words in the document body.
    All text is reread on each build, but unchanged passages are not reindexed.
    Scanned counts candidate text files. Skips can also count excluded folders.
    """
    if type(budget_bytes) is not int or budget_bytes < 128 * 1024:
        raise ValueError("Use an index budget of at least 128 KiB.")
    if type(max_file_bytes) is not int or not 1 <= max_file_bytes <= 64 * 1024**2:
        raise ValueError("Use a positive file cap no larger than 64 MiB.")
    terms = _terms(topic)
    folder, origin = _folder_and_key(root)
    path = _database_path(db)
    if folder == path or folder in path.parents:
        raise ValueError("Keep the local index outside the source folder.")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    exists = os.path.lexists(path)
    old_size = _check_existing(path) if exists else 0
    if old_size > budget_bytes:
        raise ValueError("Existing index exceeds budget. Choose a new index or increase the budget.")
    for suffix in ("-wal", "-shm", "-journal"):
        sidecar = Path(str(path) + suffix)
        if os.path.lexists(sidecar):
            meta = sidecar.lstat()
            if not exists or _is_link(meta) or meta.st_nlink > 1 or not stat.S_ISREG(meta.st_mode):
                raise ValueError("Unexpected database sidecar. Choose another filename.")
    # Growth and the temporary undo journal share disk space. Never preallocate
    # the budget. SQLite also rejects pages over this ceiling during commit.
    free = shutil.disk_usage(path.parent).free
    growth = free - _RESERVE - old_size - old_size // 16
    if growth < 128 * 1024:
        raise ValueError("Insufficient disk space for the index and rollback journal.")
    cap = min(budget_bytes, old_size + growth)
    stats = dict(files=0, chunks=0, scanned=0, source_bytes=0, reused=0,
                 budget_bytes=budget_bytes, skipped={}, topic=topic.strip())
    created = None
    con = None
    success = False
    try:
        if not exists:
            with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as f:
                created = os.fstat(f.fileno())
        con = _open(path, "rw")
        con.execute("PRAGMA journal_mode=DELETE")
        con.execute("PRAGMA synchronous=FULL")
        con.execute("BEGIN IMMEDIATE")
        page_size = con.execute("PRAGMA page_size").fetchone()[0]
        pages = min(cap // page_size, 4_294_967_294)
        if con.execute(f"PRAGMA max_page_count={pages}").fetchone()[0] > pages:
            raise ValueError("Database grew beyond the budget. Retry with more space.")
        if exists:
            prev = con.execute("SELECT origin,generation FROM snapshot").fetchone()
            if not prev or prev[0] != origin:
                raise ValueError("This index belongs to another folder. Choose a new filename.")
            generation = prev[1] + 1
        else:
            _init(con)
            generation = 1
        _refresh(con, folder, stats, max_file_bytes, terms, generation)
        con.execute("DELETE FROM snapshot")
        con.execute("INSERT INTO snapshot VALUES (?,?,?)",
                    (origin, generation, json.dumps(stats)))
        con.execute("COMMIT")
        success = True
        stats["bytes"] = path.stat().st_size
        return stats
    except sqlite3.Error as error:
        if getattr(error, "sqlite_errorcode", -1) & 255 == sqlite3.SQLITE_FULL:
            raise ValueError("Index budget or free space exhausted. The build was rolled back. "
                             "Use a narrower topic, fewer files or more space.") from error
        if "no such module: fts5" in str(error).lower():
            raise ValueError("This Python installation needs SQLite with FTS5.") from error
        raise
    finally:
        if con is not None:
            con.close()  # Any uncommitted transaction rolls back.
        if not success and created is not None and os.path.lexists(path):
            if os.path.samestat(created, path.lstat()):
                path.unlink()


def info(db):
    """Return counters from the last successful build without disclosing root."""
    path = _database_path(db)
    _check_existing(path)
    con = _open(path, "ro")
    try:
        snapshot = con.execute("SELECT stats FROM snapshot").fetchone()
        if not snapshot:
            raise ValueError("No completed index found.")
        return dict(json.loads(snapshot[0]), bytes=path.stat().st_size)
    finally:
        con.close()


def search(db, query, limit=8):
    """Literal Unicode terms joined by OR. Higher scores rank earlier."""
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Use a result limit from 1 to 100.")
    words = _terms(query)
    if not words:
        raise ValueError("Enter a search term.")
    match = " OR ".join('"' + word + '"' for word in words.values())
    path = _database_path(db)
    _check_existing(path)
    con = _open(path, "ro")
    try:
        rows = con.execute("""
            SELECT docs.path, passages.first, passages.last, passages.body, -passages.rank
            FROM passages JOIN docs ON docs.id=passages.doc
            WHERE passages MATCH ? ORDER BY passages.rank, passages.rowid LIMIT ?
        """, (match, limit))
        return [dict(path=p, start=a, end=b, text=text, score=score)
                for p, a, b, text, score in rows]
    finally:
        con.close()
