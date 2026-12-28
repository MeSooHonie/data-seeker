# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Learn expert retention from synthetic routes and measure logical reads."""
import argparse
import json
import random

import expert_lab as layer
from cache_bound import optimal_misses
from placement import make_problem, solve, exchange
from reuse_net import ReuseNet

WINDOW, HORIZON = 32, 4


def features(history, incoming, candidate):
    """Only the observed prefix, incoming request and current resident are visible."""
    past = tuple(reversed(history[-WINDOW:]))
    hits = [i + 1 for i, item in enumerate(past) if item == candidate]
    # Adjacent directions are useful signals for this particular circular router.
    distance = abs(incoming - candidate)
    return (1 / hits[0] if hits else 0.0,
            1 / (hits[1] - hits[0]) if len(hits) > 1 else 0.0,
            *(past[:width].count(candidate) / width for width in (4, 8, 16, 32)),
            float(distance in (1, layer.EXPERTS - 1)),
            float(len(past) >= 2 and past[1] == candidate))


def stream(seed, steps, mode):
    rng = random.Random(seed)
    focus = rng.randrange(layer.EXPERTS)
    for t in range(steps):
        if mode == "wander":
            if t % 16 == 0:
                focus = rng.randrange(layer.EXPERTS)
            sector = focus if rng.random() < 0.68 else rng.randrange(layer.EXPERTS)
        elif mode == "scatter":
            sector = rng.randrange(layer.EXPERTS)
        elif mode == "sweep":
            sector = (focus + t // 4) % layer.EXPERTS
        elif mode == "return":
            sector = focus if t % 2 == 0 else (focus + 2 + t // 2 % 4) % layer.EXPERTS
        else:
            raise ValueError("Unknown synthetic workload.")
        yield layer._vector(sector, rng.uniform(-0.49, 0.49))


def request_ids(vectors):
    return [i for x in vectors for i in layer._route(x)[0]]


def examples():
    """Supervise on complete lookahead windows within training sequences only."""
    for seed, mode in enumerate(("wander", "scatter", "sweep", "return"), 101):
        ids = request_ids(stream(seed, 80, mode))
        for t in range(1, len(ids) - HORIZON):
            history = ids[max(0, t - WINDOW):t]
            future = ids[t + 1:t + 1 + HORIZON]
            for candidate in sorted(set(history) - {ids[t]}):
                yield features(history, ids[t], candidate), int(candidate in future)


def fit():
    data = list(examples())
    net = ReuseNet(width=8, hidden=8, seed=27)
    net.fit(data, epochs=8, batch_size=32)
    return net, len(data)


class Retention:
    """Score actual incumbents. Reserve one slot for the requested expert."""
    def __init__(self, net, backend=None):
        self.net = net
        self.backend = backend
        self.last_problem = None

    def __call__(self, residents, history, incoming):
        # Newest first, so equal scores preserve the more recent candidate.
        ids = residents[::-1]
        scores = [self.net.predict(features(history, incoming, i)) for i in ids]
        q = make_problem(scores, len(ids) - 1)
        self.last_problem = (ids, q)
        return ids[solve(q, self.backend).index(0)]


def measure(folder, vectors, slots, net, backend=None):
    vectors = tuple(vectors)
    ids = request_ids(vectors)
    retention = Retention(net, backend)
    counts = {}
    first = None
    high = 0.0
    for name, policy in (("lru", "lru"), ("frequency", "aged_lfu"), ("neural", retention)):
        out, row = layer._paged(folder, slots, lambda: iter(vectors), policy)
        if first is None:
            first = out
        if (out != first or row["peak_cached"] > slots or
                [i for step in row["trace"] for i in step["routes"]] != ids):
            raise RuntimeError("Policy changed the projection, capacity or request order.")
        layer._validate(out, layer._reference(lambda: iter(vectors)), row)
        if not row["verified"]:
            raise RuntimeError("Numerical reference mismatch.")
        counts[name] = row["misses"]
        high = max(high, row["max_error"])
    # Only after all three runs may evaluation use the complete request sequence.
    bound = optimal_misses(ids, slots)
    if min(counts.values()) < bound:
        raise RuntimeError("Policy outperformed the offline optimum. Check assumptions.")
    return dict(counts, optimum=bound, requests=len(ids), max_error=high), retention


def held_out():
    return {"mixed": tuple(layer._mixed_scan()), "sequential": tuple(layer._inputs()),
            "drift": tuple(stream(901, 128, "wander")),
            "scatter": tuple(stream(902, 128, "scatter"))}


def experiment(directory=None, slots=(2,)):
    net, count = fit()
    report = {"training_examples": count, "bytes_per_load": layer.FILE_BYTES,
              "results": {}}
    with layer._scratch(directory) as folder:
        for name, vectors in held_out().items():
            report["results"][name] = [measure(folder, vectors, k, net)[0] for k in slots]
    report["slots"] = list(slots)
    return report


def export_decision():
    net, _ = fit()
    with layer._scratch(None) as folder:
        _, policy = measure(folder, held_out()["drift"], 4, net)
    residents, problem = policy.last_problem
    return {"resident_experts": residents, **exchange(problem)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--slots", type=int, choices=range(1, 9))
    group.add_argument("--all-slots", action="store_true")
    group.add_argument("--exchange", action="store_true",
                       help="Export one four-slot eviction in binary and spin form.")
    parser.add_argument("--directory", help="Existing trusted lab scratch directory.")
    args = parser.parse_args()
    if args.exchange and args.directory:
        parser.error("--exchange uses an isolated local scratch directory.")
    try:
        result = (export_decision() if args.exchange else
                  experiment(args.directory, tuple(range(1, 9)) if args.all_slots
                             else (args.slots or 2,)))
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
