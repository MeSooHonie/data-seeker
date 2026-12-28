# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Paired held-out replications of the small expert retention experiment."""
import json
import math
import random
from statistics import mean

import expert_lab as layer
from learning_lab import fit, measure, stream


def interval(differences, *, resamples=4000):
    """Percentile pairs bootstrap. Each draw resamples whole runs, never tokens."""
    if not differences or type(resamples) is not int or resamples < 2:
        raise ValueError("Need observations and at least two resamples.")
    rng = random.Random(38233)
    n = len(differences)
    draws = sorted(sum(rng.choices(differences, k=n)) / n for _ in range(resamples))
    return [draws[math.ceil(p * resamples) - 1] for p in (.025, .975)]


def summarize(rows, baseline):
    delta = [r[baseline] - r["neural"] for r in rows]
    return {"mean_loads_saved": mean(delta), "interval": interval(delta),
            "wins": sum(v > 0 for v in delta), "ties": delta.count(0),
            "losses": sum(v < 0 for v in delta)}


def repeat():
    net, count = fit()
    result = {"examples": count, "slots": 2, "vectors_per_run": 128, "runs": {}}
    with layer._scratch(None) as folder:
        for mode in ("wander", "scatter", "return", "sweep"):
            rows = []
            for seed in range(2000, 2024):
                row, _ = measure(folder, tuple(stream(seed, 128, mode)), 2, net)
                rows.append({"seed": seed, **row})
            result["runs"][mode] = {
                "vs_lru": summarize(rows, "lru"),
                "vs_frequency": summarize(rows, "frequency"),
                "results": rows,
            }
    return result


if __name__ == "__main__":
    print(json.dumps(repeat(), indent=2, allow_nan=False))
