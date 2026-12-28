# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Check every binary assignment on small instances, including infeasible ones."""

from itertools import product
from math import fsum, inf, nan
import unittest

from placement import energy, exchange, ising, make_problem, solve


def quadratic(offset, linear, pairs, values):
    terms = [a * x for a, x in zip(linear, values, strict=True)]
    terms.extend(c * values[i] * values[j] for i, j, c in pairs)
    return fsum([offset, *terms])


class PlacementTests(unittest.TestCase):
    def test_qubo_ising_and_ground_states(self):
        for gains in ([0.0], [0.75], [0.0] * 4, [0.75, 0.5, 1.0, 0.5, 0.125, 0.0]):
            n = len(gains)
            for slots in range(n + 1):
                with self.subTest(gains=gains, slots=slots):
                    q = make_problem(gains, slots)
                    self.assertEqual((q["size"], q["slots"], q["gains"]), (n, slots, gains))
                    h = ising(q)
                    for edges in (q["pairs"], h["couplings"]):
                        self.assertTrue(all(0 <= i < j < n for i, j, _ in edges))
                    # Recover P independently from the energy of a one-slot violation.
                    if slots:
                        penalty = q["constant"] / slots**2
                    else:
                        penalty = q["linear"][0] + gains[0]
                    self.assertGreater(penalty, fsum(gains))
                    results = {}
                    for assignment in product((0, 1), repeat=n):
                        bits = list(assignment)
                        benefit = fsum(g for g, b in zip(gains, bits) if b)
                        expected = penalty * (sum(bits) - slots)**2 - benefit
                        binary = quadratic(q["constant"], q["linear"], q["pairs"], bits)
                        spins = [1 - 2*b for b in bits]
                        spin = quadratic(h["constant"], h["fields"], h["couplings"], spins)
                        self.assertAlmostEqual(binary, expected)
                        self.assertAlmostEqual(spin, expected)
                        self.assertAlmostEqual(energy(q, bits), expected)
                        results[assignment] = expected
                    optimum = min(results.values())
                    self.assertTrue(all(sum(b) == slots for b, e in results.items() if e == optimum))
                    self.assertAlmostEqual(optimum, -fsum(sorted(gains, reverse=True)[:slots]))
                    solution = solve(q)
                    self.assertIsInstance(solution, list)
                    self.assertTrue(all(type(x) is int for x in solution))
                    self.assertEqual(results[tuple(solution)], optimum)

    def test_pair_bonuses_and_export(self):
        q = make_problem([0.75, 0.5, 0.25, 0.25], 2, bonuses=[(2, 3, 1.0), (1, 3, 0.25)])
        exported = exchange(q)
        self.assertEqual(exported["classical_bits"], [0, 0, 1, 1])
        self.assertEqual(exported["qubo"], q)
        h = exported["ising"]
        for x in product((0, 1), repeat=4):
            z = [1 - 2*b for b in x]
            expected = q["penalty"] * (sum(x) - 2)**2 - sum(a*b for a, b in zip(q["gains"], x))
            expected -= x[2] * x[3] + 0.25 * x[1] * x[3]
            self.assertAlmostEqual(energy(q, list(x)), expected)
            self.assertAlmostEqual(quadratic(h["constant"], h["fields"], h["couplings"], z), expected)
        with self.assertRaises(ValueError):
            solve(q, backend=lambda _: [1, 1, 0, 0])

    def test_reject_invalid_bonuses(self):
        for bonuses in ([(0, 0, 1)], [(1, 0, 1)], [(0, 2, 1)], [(0, 1, -1)],
                        [(0, 1, 0.5), (0, 1, 0.25)], [(0, 1, nan)]):
            with self.subTest(bonuses=bonuses), self.assertRaises(ValueError):
                make_problem([1.0, 1.0], 1, bonuses=bonuses)

    def test_largest_supported_problem(self):
        q = make_problem([i / 16 for i in range(14)], 7)
        self.assertEqual(solve(q), [0] * 7 + [1] * 7)

    def test_invalid_problems(self):
        for gains, slots in (([], 0), ([1.0]*15, 3), ([-0.01], 1), ([nan], 0),
                             ([inf], 1), ([-inf], 1), ([1.0], -1), ([1.0], 2),
                             ([1.0], 0.5), ([1.0], True)):
            with self.subTest(gains=gains, slots=slots), self.assertRaises(ValueError):
                make_problem(gains, slots)

    def test_reject_malformed_samples(self):
        q = make_problem([0.3, 0.4, 0.2], 2)
        for sample in ([], [1, 1], [1, 1, 0, 0], [2, 0, 0], [1, -1, 2], [1, 0.5, 0.5]):
            with self.subTest(sample=sample):
                with self.assertRaises(ValueError):
                    energy(q, sample)
                with self.assertRaises(ValueError):
                    solve(q, backend=lambda _: sample)

    def test_reject_wrong_capacity_and_feasible_but_inferior(self):
        q = make_problem([0.25, 0.75, 0.5], 2)
        for sample in ([1, 1, 1], [0, 0, 0], [1, 1, 0]):
            with self.subTest(sample=sample), self.assertRaises(ValueError):
                solve(q, backend=lambda _: sample)

    def test_accept_distinct_optimal_backend_choices(self):
        q = make_problem([0.5, 0.75, 0.5], 2)
        for sample in ([1, 1, 0], [0, 1, 1]):
            def backend(problem):
                self.assertEqual(problem, q)
                return sample

            self.assertEqual(solve(q, backend=backend), sample)


if __name__ == "__main__":
    unittest.main()
