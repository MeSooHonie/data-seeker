# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Run a small reproducible local index workload, printing actual local timings."""
import argparse
import json
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter

from library_index import build, search


def run(count=1000):
    if not 10 <= count <= 5000:
        raise ValueError("Choose 10 to 5000 documents.")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "sources"
        folder.mkdir()
        db = Path(tmp) / "search.sqlite3"
        for i in range(count):
            rows = [f"Archive record {i:04}. Marker ref{i:06} belongs to shelf {i % 31}."]
            rows += [f"Observation {j}. Routing group {(i+j)%13} retained {(i*j)%47} "
                     "items for the next pass through the sample library." for j in range(30)]
            (folder / f"entry{i:06}.md").write_text("\n".join(rows), encoding="utf8")
        start = perf_counter()
        a = build(folder, db, 64_000_000, "archive")
        first = perf_counter()
        b = build(folder, db, 64_000_000, "archive")
        second = perf_counter()
        attempts, matched, ms = 100, 0, []
        for j in range(attempts):
            i = (j * 313) % count
            before = perf_counter()
            hits = search(db, f"ref{i:06}", limit=1)
            ms.append((perf_counter() - before) * 1000)
            if hits and hits[0]["path"] == f"entry{i:06}.md" and hits[0]["start"] == 1:
                matched += 1
        if a["files"] != count or b["reused"] != count or matched != attempts:
            raise RuntimeError("Mismatch on generated test data.")
        return dict(documents=count, chunks=a["chunks"], source_bytes=a["source_bytes"],
                    index_bytes=b["bytes"], reused=b["reused"], correct_top_hits=matched,
                    queries=attempts, index_seconds=round(first-start, 4),
                    refresh_seconds=round(second-first, 4), median_search_ms=round(median(ms), 4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=1000)
    print(json.dumps(run(parser.parse_args().count), indent=2))
