# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Profile equal-sized expert blocks without reading actual model weights."""
import argparse
import json
from pathlib import Path
import stat

from layer_budget import allocate
from learning_lab import request_ids, stream

EXPERTS = 8


def lru_curve(requests):
    """All 8 LRU capacities in one pass using the distinct reuse distance."""
    stack = []
    histogram = [0] * (EXPERTS + 1)
    for expert in requests:
        if type(expert) is not int or not 0 <= expert < EXPERTS:
            raise ValueError("Expected integer expert IDs from 0 to 7.")
        if expert in stack:
            distance = stack.index(expert)
            stack.pop(distance)
        else:
            distance = EXPERTS
        histogram[distance] += 1
        stack.insert(0, expert)
    return [sum(histogram[k:]) for k in range(1, EXPERTS + 1)]


def synthetic():
    modes = ["wander", "scatter", "return", "sweep"] * 2
    return [request_ids(stream(3100 + i, 128, mode)) +
            request_ids(stream(4100 + i, 128, mode)) for i, mode in enumerate(modes)]


def profile(traces):
    if not isinstance(traces, list) or not 1 <= len(traces) <= 128:
        raise ValueError("Supply a JSON array of 1 to 128 per-layer request lists.")
    train, test = [], []
    for requests in traces:
        if not isinstance(requests, list) or len(requests) < 2 or len(requests) % 2:
            raise ValueError("Use an even number of requests per layer, at least two.")
        half = len(requests) // 2
        train.append(lru_curve(requests[:half]))
        test.append(lru_curve(requests[half:]))
    return train, test


def evaluate(train, test, slots):
    """Both plans use the first half only. Both evaluations start cold."""
    slots = min(slots, EXPERTS * len(train))
    chosen = allocate(train, slots)
    base, remainder = divmod(slots, len(train))
    # Give the extra slots to the largest calibration improvements among
    # equal splits. This strengthens the baseline without using test data.
    even = [base] * len(train)
    if remainder:
        priority = sorted(range(len(train)),
                          key=lambda i: train[i][base-1] - train[i][base], reverse=True)
        for i in priority[:remainder]:
            even[i] += 1

    def cost(curves, plan):
        return sum(curve[k - 1] for curve, k in zip(curves, plan, strict=True))

    return {"slots": slots, "allocation": chosen, "balanced": even,
            "calibration": cost(train, chosen), "balanced_calibration": cost(train, even),
            "holdout": cost(test, chosen), "balanced_holdout": cost(test, even)}


def plan(traces, ram_mb=128000, reserved_mb=16000, shared_mb=6000, block_mb=2250):
    """Decimal MB. The reserve includes runtime, staging and scratch space."""
    if (any(type(n) is not int or n < 0 for n in (ram_mb, reserved_mb, shared_mb, block_mb))
            or block_mb == 0):
        raise ValueError("Use nonnegative integer MB and positive block size.")
    train, test = profile(traces)
    budget = ram_mb - reserved_mb - shared_mb
    if budget < len(train) * block_mb:
        raise ValueError("Insufficient RAM for one resident expert per layer.")
    row = evaluate(train, test, budget // block_mb)
    return dict(row, cache_budget_mb=budget, block_mb=block_mb,
                unassigned_mb=budget - sum(row["allocation"]) * block_mb,
                estimated_read_mb=row["holdout"] * block_mb,
                balanced_read_mb=row["balanced_holdout"] * block_mb)


def read_traces(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Choose a regular JSON file.")
    with path.open("rb") as source:
        data = source.read(4_000_001)
    if len(data) > 4_000_000:
        raise ValueError("Route logs must fit within 4 MB.")
    return json.loads(data.decode("utf-8"), parse_float=lambda _: None)


def browser_rows():
    train, test = profile(synthetic())
    return [evaluate(train, test, slots) for slots in range(8, 65)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, help="Local UTF-8 JSON array of arrays of IDs.")
    ram = parser.add_mutually_exclusive_group()
    ram.add_argument("--ram-mb", type=int)
    ram.add_argument("--system", help="System ID from hardware.py --list. Uses nominal decimal MB.")
    parser.add_argument("--reserved-mb", type=int, default=16000)
    parser.add_argument("--shared-mb", type=int, default=6000)
    parser.add_argument("--block-mb", type=int, default=2250)
    try:
        args = parser.parse_args()
        traces = synthetic() if args.trace is None else read_traces(args.trace)
        capacity = 128000 if args.ram_mb is None else args.ram_mb
        if args.system is not None:
            from hardware import lookup
            system_row = lookup(args.system)
            capacity = system_row["ram"] * 1000
        result = plan(traces, capacity, args.reserved_mb, args.shared_mb, args.block_mb)
        if args.system is not None:
            result["system"] = system_row["name"]
            result["ram_mb"] = capacity
            result["scope"] = "Nominal shared memory. Check runtime limits and reservations."
        result["source"] = "synthetic" if args.trace is None else "user-supplied IDs"
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
