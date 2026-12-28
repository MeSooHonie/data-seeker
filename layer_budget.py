# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Exact allocation of equal-sized expert cache slots across independent layers."""


def allocate(curves: list[list[int]], budget: int) -> list[int]:
    """Choose one slot count per layer to minimize expected file loads.

    curves[i][k-1] gives the cost of k slots at layer i. Each layer must
    receive at least one slot. Break ties by fewer total slots, then by
    lexicographically smaller allocations. Costs can rise or plateau.

    This multiple-choice knapsack uses O(L B K) time and O(L B) space for
    L layers, at most K choices per layer and effective slot budget B.
    Optimality is relative to the supplied additive cost curves.
    """
    if not isinstance(curves, list) or not 1 <= len(curves) <= 128:
        raise ValueError("Provide a list of 1 to 128 layer curves.")
    if type(budget) is not int or budget < len(curves):
        raise ValueError("The integer budget must allow at least one slot per layer.")
    for curve in curves:
        if not isinstance(curve, list) or not 1 <= len(curve) <= 8:
            raise ValueError("Each layer needs a list of 1 to 8 costs.")
        if any(type(cost) is not int or cost < 0 for cost in curve):
            raise ValueError("Each cost must be a nonnegative integer.")

    limit = min(budget, sum(map(len, curves)))
    # For each exact slot total, store the minimum cost of the suffix
    # already processed. The empty suffix costs zero for zero slots.
    suffix = {0: 0}
    decisions = []
    for curve in reversed(curves):
        best = {}
        choice = bytearray(limit + 1)
        for slots, cost in enumerate(curve, 1):
            for used, previous in suffix.items():
                total = slots + used
                if total > limit:
                    continue
                value = cost + previous
                # Ascending slot counts keep the smaller first choice on ties.
                if total not in best or value < best[total]:
                    best[total] = value
                    choice[total] = slots
        decisions.append(choice)
        suffix = best

    remaining = min(suffix, key=lambda total: (suffix[total], total))
    result = []
    for choice in reversed(decisions):
        slots = choice[remaining]
        result.append(slots)
        remaining -= slots
    return result
