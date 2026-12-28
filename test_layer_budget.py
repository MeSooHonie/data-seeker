# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Cross-check layer allocation against enumeration of feasible plans."""

from itertools import product
import random
import unittest

from layer_budget import allocate


def _brute_force(curves, budget):
    def rank(plan):
        loads = sum(curve[k - 1] for curve, k in zip(curves, plan, strict=True))
        return loads, sum(plan), plan

    plans = product(*(range(1, len(curve) + 1) for curve in curves))
    return list(min((plan for plan in plans if sum(plan) <= budget), key=rank))


class LayerBudgetTests(unittest.TestCase):
    def test_small_instances_match_exhaustive_search(self):
        rng = random.Random(128)
        for _ in range(80):
            curves = [[rng.randrange(8) for _ in range(rng.randint(1, 4))]
                      for _ in range(rng.randint(1, 5))]
            for budget in range(len(curves), sum(map(len, curves)) + 2):
                self.assertEqual(allocate(curves, budget), _brute_force(curves, budget),
                                 (curves, budget))

    def test_greedy_improvement_misses_a_delayed_benefit(self):
        # Greedy saves four loads, then one. Spending both extra slots on
        # the first layer saves nine because its second improvement is larger.
        curves = [[10, 9, 1], [10, 6, 6]]
        self.assertEqual(allocate(curves, 3), [1, 2])
        self.assertEqual(allocate(curves, 4), [3, 1])

    def test_unused_slots_and_ties(self):
        self.assertEqual(allocate([[3, 6, 1, 1], [2, 5]], 10**50), [3, 1])
        self.assertEqual(allocate([[9, 9], [4, 4, 4]], 5), [1, 1])
        self.assertEqual(allocate([[5, 1], [5, 1]], 3), [1, 2])
        self.assertEqual(allocate([[10**50, 10**50 - 1]], 2), [2])

    def test_maximum_sizes(self):
        curves = [list(range(7, -1, -1)) for _ in range(128)]
        self.assertEqual(allocate(curves, 128), [1] * 128)
        self.assertEqual(allocate(curves, 1024), [8] * 128)

    def test_invalid_curves_and_budgets(self):
        for curves in (None, [], [1], [[]], [[0]] * 129, [[0] * 9],
                       [[-1]], [[False]], [[1.0]], [["2"]], [[None]]):
            with self.assertRaises(ValueError):
                allocate(curves, 200)
        for budget in (None, True, 1.0, "1", -1, 0):
            with self.assertRaises(ValueError):
                allocate([[1]], budget)
        with self.assertRaises(ValueError):
            allocate([[1], [2]], 1)


if __name__ == "__main__":
    unittest.main()
