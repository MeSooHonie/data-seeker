# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Check the offline file-load bound against exhaustive cache-state search."""

from itertools import product
import unittest

from cache_bound import optimal_misses


def _exhaustive(trace, slots):
    """Keep the cheapest path to each possible set of resident experts."""
    costs = {frozenset(): 0}
    for expert in trace:
        updated = {}
        for cache, loads in costs.items():
            if expert in cache:
                choices = [cache]
            else:
                loads += 1
                if len(cache) < slots:
                    choices = [cache | {expert}]
                else:
                    choices = [(cache - {victim}) | {expert} for victim in cache]
            for state in choices:
                if state not in updated or loads < updated[state]:
                    updated[state] = loads
        costs = updated
    return min(costs.values())


class CacheBoundTests(unittest.TestCase):
    def test_all_short_traces(self):
        for length in range(7):
            for trace in product(range(3), repeat=length):
                for slots in range(1, 4):
                    self.assertEqual(optimal_misses(trace, slots),
                                     _exhaustive(trace, slots), (trace, slots))

    def test_miss_must_replace_a_resident(self):
        # Bypassing 2 would cost three loads, which this lab cannot do.
        self.assertEqual(optimal_misses([0, 1, 2, 0, 1], 2), 4)
        self.assertEqual(optimal_misses([7, 0, 7], 1), 3)

    def test_one_shot_input_and_repeated_hits(self):
        self.assertEqual(optimal_misses(iter([]), 8), 0)
        self.assertEqual(optimal_misses((7 for _ in range(1000)), 1), 1)
        trace = list(range(8)) * 4
        self.assertEqual(optimal_misses(iter(trace), 8), 8)
        for slots in range(1, 9):
            self.assertEqual(optimal_misses(trace, slots), _exhaustive(trace, slots))

    def test_reject_invalid_ids_and_slots(self):
        for invalid in (-1, 8, False, True, 1.0, "1", None, []):
            with self.assertRaises(ValueError):
                optimal_misses([1, 1, invalid], 2)
        for invalid in (-1, 0, 9, False, True, 1.0, "1", None, []):
            with self.assertRaises(ValueError):
                optimal_misses([], invalid)


if __name__ == "__main__":
    unittest.main()
