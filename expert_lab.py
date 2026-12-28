# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""A reproducible, synthetic sparse mixture-of-experts paging experiment.

This is one CPU layer with generated weights. It cannot read a language model,
select arbitrary layers from a dense model or measure network throughput.
Run `python expert_lab.py` to compare the paged layer with a resident reference.
Add `--compare` to compare LRU and aged LFU on two synthetic route patterns.
"""

from __future__ import annotations

import argparse
from collections import OrderedDict, deque
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import random
import stat
import struct
import tempfile
import zlib

EXPERTS, WIDTH, HIDDEN = 8, 12, 24
TOLERANCE = 1e-12
_HEADER = struct.Struct("<4sHHHH")  # signature, format, expert, width, expansion
_MATRICES = struct.Struct(f"<{2 * WIDTH * HIDDEN}f")
_CHECK = struct.Struct("<I")
FILE_BYTES = _HEADER.size + _MATRICES.size + _CHECK.size
_ROUTER = tuple((math.cos(math.tau * i / EXPERTS), math.sin(math.tau * i / EXPERTS))
                for i in range(EXPERTS))


def _weights(expert):
    """Generate binary32 weights, with a separate fixed seed per expert."""
    rng = random.Random(7049 + expert)
    flat = [0.25 * (2 * rng.random() - 1) for _ in range(2 * WIDTH * HIDDEN)]
    return _MATRICES.unpack(_MATRICES.pack(*flat))


def _path(folder, expert):
    if type(expert) is not int or not 0 <= expert < EXPERTS:
        raise ValueError("Unknown expert ID.")
    return Path(folder) / f"expert-{expert:02}.bin"


def _write(folder, expert):
    header = _HEADER.pack(b"DSMX", 1, expert, WIDTH, HIDDEN)
    data = header + _MATRICES.pack(*_weights(expert))
    with _path(folder, expert).open("xb") as stream:
        stream.write(data + _CHECK.pack(zlib.crc32(data)))


def _link(info):
    return (stat.S_ISLNK(info.st_mode) or
            bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT))


def _read(folder, expert):
    path = _path(folder, expert)

    def check(info):
        if _link(info) or not stat.S_ISREG(info.st_mode) or info.st_size != FILE_BYTES:
            raise ValueError("Expected a regular expert file of the correct size.")

    check(path.lstat())
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    flags |= getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        check(os.fstat(stream.fileno()))
        raw = stream.read(FILE_BYTES + 1)
    if len(raw) != FILE_BYTES:
        raise ValueError("Expert file changed during read.")
    if _HEADER.unpack_from(raw) != (b"DSMX", 1, expert, WIDTH, HIDDEN):
        raise ValueError("Invalid expert identity, format or dimensions.")
    # Detect accidental corruption. The checksum does not authenticate a source.
    if _CHECK.unpack_from(raw, FILE_BYTES - _CHECK.size)[0] != zlib.crc32(raw[:-_CHECK.size]):
        raise ValueError("Corrupt expert payload.")
    values = _MATRICES.unpack_from(raw, _HEADER.size)
    if any(not math.isfinite(w) or abs(w) > 0.25 for w in values):
        raise ValueError("Invalid synthetic weight.")
    return values


def _slots(value):
    if type(value) is not int or not 1 <= value <= EXPERTS:
        raise ValueError(f"cache_slots must be an integer between 1 and {EXPERTS}.")
    return value


class _ExpertCache:
    """Evict before decoding. Ordered keys run from least to most recent.

    In aged LFU mode, protect the most frequently requested incumbents and
    reuse the remaining slot for the arriving expert. A one-slot cache has
    no protected residents. Each expert gets a byte of history, independent
    of residency. Halving every 16 accesses keeps every count at most 31.
    """

    def __init__(self, folder, slots, policy="lru"):
        self.choose = policy if callable(policy) else None
        self.recent = deque(maxlen=32) if self.choose is not None else None
        if self.choose is None and policy not in ("lru", "aged_lfu"):
            raise ValueError("Choose lru or aged_lfu.")
        self.folder = folder
        self.slots = _slots(slots)
        self.loaded = OrderedDict()
        self.hits = self.misses = self.peak = 0
        self.counts = bytearray(EXPERTS) if policy == "aged_lfu" else None

    def get(self, expert):
        if self.counts is not None:
            accesses = self.hits + self.misses
            if accesses and accesses % 16 == 0:
                for i in range(EXPERTS):
                    self.counts[i] //= 2
            self.counts[expert] += 1
        if expert in self.loaded:
            self.loaded.move_to_end(expert)
            self.hits += 1
        else:
            if len(self.loaded) == self.slots:
                if self.choose is not None:
                    # No future requests, weights or cache internals cross this boundary.
                    victim = self.choose(tuple(self.loaded), tuple(self.recent), expert)
                    if type(victim) is not int or victim not in self.loaded:
                        raise ValueError("A policy must evict one resident.")
                    del self.loaded[victim]
                elif self.counts is None:
                    self.loaded.popitem(last=False)
                else:
                    # min returns the first key at a tie, so older keys go first.
                    victim = min(self.loaded, key=self.counts.__getitem__)
                    del self.loaded[victim]
            self.loaded[expert] = _read(self.folder, expert)
            self.misses += 1
            self.peak = max(self.peak, len(self.loaded))
        if self.recent is not None:
            self.recent.append(expert)
        return self.loaded[expert]


def _vector(sector, shift):
    angle = math.tau * (sector + shift) / EXPERTS
    return (math.cos(angle), math.sin(angle),
            *(math.sin(j * angle) for j in range(2, WIDTH)))


def _inputs():
    """Four vectors per angular sector. Include a near-tie for the two routes."""
    for sector in range(EXPERTS):
        for shift in (0.18, 0.61, 0.499999999999, 0.32):
            yield _vector(sector, shift)


def _mixed_scan():
    """An adversarial scan interleaved with repeated visits near one direction.

    Alternate either side of direction zero, then visit a cold sector.
    Every vector runs through the same router. The cache sees only each
    requested expert ID, never future routes or which workload is running.
    """
    for turn in range(16):
        shift = 0.15 + 0.01 * turn
        yield _vector(0, shift if turn % 2 == 0 else -shift)
        yield _vector(2 + turn % 4, shift)


def _route(x):
    scores = [4.0 * (x[0] * a + x[1] * b) for a, b in _ROUTER]
    # A stable sort ranks a tied lower ID first. Subtract the maximum to
    # prevent overflow without changing normalized softmax probabilities.
    ids = sorted(range(EXPERTS), key=lambda i: -scores[i])[:2]
    exps = [math.exp(scores[i] - scores[ids[0]]) for i in ids]
    total = sum(exps)
    return ids, [e / total for e in exps]


def _project(flat, x):
    """W_out tanh(W_in x), both matrices in row-major order."""
    hidden = [math.tanh(math.fsum(flat[r * WIDTH + c] * x[c] for c in range(WIDTH)))
              for r in range(HIDDEN)]
    base = HIDDEN * WIDTH
    return [math.fsum(flat[base + r * HIDDEN + c] * hidden[c] for c in range(HIDDEN))
            for r in range(WIDTH)]


def _paged(folder, slots, inputs=_inputs, policy="lru"):
    cache = _ExpertCache(folder, slots, policy)
    output, trace = [], []
    for step, x in enumerate(inputs(), 1):
        ids, gates = _route(x)
        y = list(x)
        before = cache.hits
        for i, gate in zip(ids, gates):
            # Keep only the projected vector after this call, so even a
            # one-slot cache works with two experts selected per vector.
            delta = _project(cache.get(i), x)
            for j in range(WIDTH):
                y[j] += gate * delta[j]
        output.append(y)
        hits = cache.hits - before
        trace.append({"step": step, "routes": ids, "weights": gates, "hits": hits,
                      "misses": len(ids) - hits, "cached": list(cache.loaded)})
    stats = {
        "steps": len(output), "experts": EXPERTS, "cache_slots": slots,
        "hits": cache.hits, "misses": cache.misses, "peak_cached": cache.peak,
        "bytes_read": FILE_BYTES * cache.misses, "bytes_per_expert": FILE_BYTES,
        "trace": trace,
    }
    return output, stats


def _reference(inputs=_inputs):
    """Independent resident pass with row vectors and two-way logistic gates.

    Regenerate each expert in memory. Do not read back a damaged file as its
    own ground truth. Do not call the paged router or projection routines.
    """
    all_weights = []
    for i in range(EXPERTS):
        values = _weights(i)
        split = HIDDEN * WIDTH
        up = [values[k:k + WIDTH] for k in range(0, split, WIDTH)]
        down = [values[k:k + HIDDEN] for k in range(split, len(values), HIDDEN)]
        all_weights.append((up, down))

    def dot(row, vector):
        return sum(a * b for a, b in zip(row, vector, strict=True))

    result = []
    for x in inputs():
        logits = [4 * dot(direction, x[:2]) for direction in _ROUTER]
        first = max(range(EXPERTS), key=logits.__getitem__)
        second = max((i for i in range(EXPERTS) if i != first), key=logits.__getitem__)
        p = 1 / (1 + math.exp(logits[second] - logits[first]))
        deltas = []
        for i in (first, second):
            up, down = all_weights[i]
            hidden = [math.tanh(dot(row, x)) for row in up]
            deltas.append([dot(row, hidden) for row in down])
        result.append([v + p * a + (1 - p) * b for v, a, b in zip(x, *deltas, strict=True)])
    return result


@contextmanager
def _scratch(directory):
    if directory is not None:
        directory = Path(directory).absolute()
        for part in (*reversed(directory.parents), directory):
            info = part.lstat()
            if _link(info) or not stat.S_ISDIR(info.st_mode):
                raise ValueError("Use an existing directory without links or junctions.")

    with tempfile.TemporaryDirectory(prefix="data-seeker-lab-", dir=directory) as folder:
        for i in range(EXPERTS):
            _write(folder, i)
        yield folder


def _validate(observed, expected, report):
    error = 0.0
    for row, ref in zip(observed, expected, strict=True):
        for a, b in zip(row, ref, strict=True):
            difference = abs(a - b)
            if not math.isfinite(difference):
                raise ValueError("Non-finite projection difference.")
            error = max(error, difference)
    report.update(max_error=error, verified=error <= TOLERANCE, tolerance=TOLERANCE)


def run_lab(directory=None, cache_slots=2, *, policy="lru"):
    """Run the synthetic test under a fresh scratch folder, then remove it.

    Pass an existing, trusted writable directory to place the temporary files
    on a mounted share. Paths containing symlinks or junctions are rejected.
    Metrics describe the paged pass only. They count logical file bytes, not
    physical NAS transfers, process RAM or operating system file caches.
    """
    slots = _slots(cache_slots)
    with _scratch(directory) as folder:
        observed, report = _paged(folder, slots, policy=policy)

    # This second pass intentionally holds all experts. It runs only after
    # the paged function and temporary folder have been released.
    _validate(observed, _reference(), report)
    return report


def compare_policies(directory=None, cache_slots=2):
    """Cold-start both policies on the same files and vectors, one at a time.

    Positive bytes_saved means aged LFU read fewer logical bytes than LRU.
    The workloads are deliberately contrasting examples, not benchmarks of a
    trained model or forecasts of NAS speed. Counts exclude file generation.
    """
    slots = _slots(cache_slots)
    workloads = {}
    verified = True
    with _scratch(directory) as folder:
        for name, inputs in (("mixed_scan", _mixed_scan), ("sequential", _inputs)):
            ordinary, lru = _paged(folder, slots, inputs, "lru")
            adaptive, aged = _paged(folder, slots, inputs, "aged_lfu")
            # Neither paged cache is alive while the full reference runs.
            expected = _reference(inputs)
            _validate(ordinary, expected, lru)
            _validate(adaptive, expected, aged)
            same_routes = all(a["routes"] == b["routes"]
                              for a, b in zip(lru.pop("trace"), aged.pop("trace"), strict=True))
            same_output = ordinary == adaptive
            verified &= lru["verified"] and aged["verified"] and same_routes and same_output
            workloads[name] = {
                "lru": lru, "aged_lfu": aged,
                "bytes_saved": lru["bytes_read"] - aged["bytes_read"],
                "identical_outputs": same_output, "identical_routes": same_routes,
            }
    return {"cache_slots": slots, "workloads": workloads, "verified": verified}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", help="Existing writable scratch folder, optionally on a mount.")
    parser.add_argument("--cache-slots", type=int, choices=range(1, EXPERTS + 1), default=2)
    parser.add_argument("--compare", action="store_true",
                        help="Run both online cache policies on both synthetic workloads.")
    args = parser.parse_args()
    try:
        run = compare_policies if args.compare else run_lab
        report = run(args.directory, args.cache_slots)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2, allow_nan=False))
    raise SystemExit(0 if report["verified"] else 1)
