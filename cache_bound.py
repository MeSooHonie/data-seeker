# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Compute the minimum number of expert file loads for a known request trace."""

from collections.abc import Iterable

from expert_lab import EXPERTS


def optimal_misses(requests: Iterable[int], slots: int) -> int:
    """Bélády's offline optimum with a cold cache and equal-sized experts.

    Honor request order, including within a routing step. Every miss must
    install the requested expert, so a full cache evicts an incumbent first.
    The rule uses future information and serves only as an evaluation bound.

    For n requests and k slots the cost is O(n k) time and O(n + EXPERTS)
    space. Each eviction only scans the k resident next-use positions.
    """
    if type(slots) is not int or not 1 <= slots <= EXPERTS:
        raise ValueError(f"slots must be an integer between 1 and {EXPERTS}.")
    trace = []
    for expert in requests:
        if type(expert) is not int or not 0 <= expert < EXPERTS:
            raise ValueError(f"Expert IDs must be integers from 0 to {EXPERTS - 1}.")
        trace.append(expert)

    never = len(trace)
    next_use = [never] * never
    nearest = [never] * EXPERTS
    for i in range(never - 1, -1, -1):
        expert = trace[i]
        next_use[i] = nearest[expert]
        nearest[expert] = i

    resident = {}
    misses = 0
    for expert, future in zip(trace, next_use, strict=True):
        if expert not in resident:
            misses += 1
            if len(resident) == slots:
                # A tie means neither incumbent is ever used again.
                victim = max(resident, key=resident.__getitem__)
                del resident[victim]
        resident[expert] = future
    return misses
