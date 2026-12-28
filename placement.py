# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Small equal-size expert placement problems with a replaceable solver.

No SDK, simulator, remote execution or network access. A backend is an
explicitly supplied, trusted Python callable returning bits in candidate order.
See SCIENCE.md for the QUBO, spin convention and constraints.
"""
from copy import deepcopy
from itertools import combinations
import math


def _number(value):
    if type(value) not in (int, float) or not 0 <= value <= 1e9:
        raise ValueError("Use finite benefits between 0 and 1e9.")
    return float(value)


def make_problem(gains, slots, *, bonuses=()):
    """One benefit per resident and optional extra benefit per resident pair."""
    gains = [_number(gain) for gain in gains]
    n = len(gains)
    if not 1 <= n <= 14 or type(slots) is not int or not 0 <= slots <= n:
        raise ValueError("Choose between zero and n slots for 1 to 14 candidates.")
    extra = {}
    for i, j, value in bonuses:
        if (type(i) is not int or type(j) is not int or
                not 0 <= i < j < n or (i, j) in extra):
            raise ValueError("Pair indices must be unique and satisfy 0 <= i < j < n.")
        extra[i, j] = _number(value)
    penalty = 1.0 + math.fsum([*gains, *extra.values()])
    return {
        "size": n, "slots": slots, "gains": gains, "penalty": penalty,
        "bonuses": [(i, j, b) for (i, j), b in sorted(extra.items())],
        "constant": penalty * slots**2,
        "linear": [penalty * (1 - 2 * slots) - g for g in gains],
        "pairs": [(i, j, 2 * penalty - extra.get((i, j), 0.0))
                  for i, j in combinations(range(n), 2)],
    }


def _bits(problem, values):
    if (not isinstance(values, (list, tuple)) or len(values) != problem["size"]
            or any(type(x) is not int or x not in (0, 1) for x in values)):
        raise ValueError("Return one integer bit per candidate.")
    return list(values)


def energy(problem, bits):
    """QUBO value including the offset, even for infeasible choices."""
    x = _bits(problem, bits)
    terms = [problem["constant"]]
    terms.extend(a * bit for a, bit in zip(problem["linear"], x, strict=True))
    terms.extend(b * x[i] * x[j] for i, j, b in problem["pairs"])
    return math.fsum(terms)


def ising(problem):
    """Equivalent Ising coefficients with z_i = 1 - 2*x_i (+1 means absent)."""
    fields = [-a / 2 for a in problem["linear"]]
    offsets = [problem["constant"], *(a / 2 for a in problem["linear"])]
    couplings = []
    for i, j, b in problem["pairs"]:
        fields[i] -= b / 4
        fields[j] -= b / 4
        offsets.append(b / 4)
        couplings.append((i, j, b / 4))
    return {"constant": math.fsum(offsets), "fields": fields, "couplings": couplings}


def _reward(problem, selected):
    terms = [problem["gains"][i] for i in selected]
    terms.extend(b for i, j, b in problem["bonuses"] if i in selected and j in selected)
    return math.fsum(terms)


def solve(problem, backend=None):
    """Score on the original rewards to avoid cancellation in penalized energies."""
    n, k = problem["size"], problem["slots"]
    if problem["bonuses"]:
        best = max(combinations(range(n), k), key=lambda chosen: _reward(problem, chosen))
    else:
        best = sorted(range(n), key=problem["gains"].__getitem__, reverse=True)[:k]
    if backend is None:
        return [int(i in best) for i in range(n)]
    answer = _bits(problem, backend(deepcopy(problem)))
    chosen = [i for i, bit in enumerate(answer) if bit]
    if len(chosen) != k or _reward(problem, chosen) != _reward(problem, best):
        raise ValueError("Solver returned an infeasible or suboptimal placement.")
    return answer


def exchange(problem):
    """Portable coefficients and a checkable solution. No provider is contacted."""
    return {"schema": "data-seeker.placement.v1", "spin": "z=1-2x",
            "qubo": problem, "ising": ising(problem), "classical_bits": solve(problem)}


if __name__ == "__main__":
    import json
    # A pair bonus can outweigh a higher individual score.
    demo = make_problem([0.9, 0.8, 0.7, 0.6], 2, bonuses=[(2, 3, 0.5)])
    print(json.dumps(exchange(demo), indent=2, allow_nan=False))
