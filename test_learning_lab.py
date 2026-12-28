# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Integration checks for the trained policy, stored browser data and solver seam."""
import json
from pathlib import Path
import unittest

import expert_lab as layer
import learning_lab as lab
from replication import interval, summarize

ROOT = Path(__file__).resolve().parent


def fixture(name):
    text = (ROOT / 'trace.js').read_text(encoding='utf-8')
    line = next(s for s in text.splitlines() if s.startswith('globalThis.' + name + ' = '))
    return json.loads(line.split(' = ', 1)[1].removesuffix(';'))


class LearningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net, cls.count = lab.fit()

    def test_features_are_prefix_only_and_bounded(self):
        self.assertEqual(lab.features((0,) * 50, 1, 0), lab.features((0,) * 32, 1, 0))
        values = lab.features((3, 4, 3), 4, 3)
        self.assertEqual(values, (1, .5, .5, .25, .125, .0625, 1, 0))
        for xs, y in lab.examples():
            self.assertEqual(len(xs), 8)
            self.assertTrue(all(0 <= x <= 1 for x in xs))
            self.assertIn(y, (0, 1))

    def test_cache_exposes_only_preceding_requests(self):
        observed = []

        def inspect(residents, history, incoming):
            observed.append((residents, history, incoming))
            return residents[0]

        with layer._scratch(None) as folder:
            cache = layer._ExpertCache(folder, 2, inspect)
            for i in [3, 4, 3, 0, 1]:
                cache.get(i)
            self.assertEqual(observed, [((4, 3), (3, 4, 3), 0), ((3, 0), (3, 4, 3, 0), 1)])
            bad = layer._ExpertCache(folder, 1, lambda *args: 99)
            bad.get(0)
            with self.assertRaises(ValueError):
                bad.get(1)

    def test_benchmarks_regenerate_all_browser_rows(self):
        data = fixture('DS_COMPARE')
        self.assertEqual(self.count, data['training_examples'])
        self.assertEqual(data['slots'], list(range(1, 9)))
        with layer._scratch(None) as folder:
            for name, vectors in lab.held_out().items():
                for k, row in enumerate(data['results'][name], 1):
                    result, _ = lab.measure(folder, vectors, k, self.net)
                    self.assertLessEqual(result.pop('max_error'), layer.TOLERANCE)
                    self.assertLessEqual(row.pop('max_error'), layer.TOLERANCE)
                    self.assertEqual(result, row, (name, k))

    def test_solver_hook_is_used_by_file_backed_layer(self):
        calls = []

        def solver(problem):
            calls.append(problem)
            return lab.solve(problem)

        with layer._scratch(None) as folder:
            row, policy = lab.measure(folder, lab.held_out()['drift'], 4, self.net, solver)
        self.assertEqual(len(calls), row['neural'] - 4)
        ids, problem = policy.last_problem
        frozen = fixture('DS_DECISION')
        self.assertEqual(frozen['resident_experts'], list(ids))
        self.assertEqual(lab.solve(problem), frozen['classical_bits'])
        for actual, expected in zip(problem['gains'], frozen['qubo']['gains'], strict=True):
            self.assertAlmostEqual(actual, expected)
        with self.assertRaises(ValueError):
            lab.Retention(self.net, lambda q: [0, 0])((2, 3), (1, 2, 3), 7)

    def test_bootstrap_and_replication_table(self):
        self.assertEqual(interval([3, 3, 3]), [3, 3])
        with self.assertRaises(ValueError):
            interval([])
        runs = json.loads((ROOT / 'replication.json').read_text())['runs']
        self.assertEqual(len(runs), 4)
        for group in runs.values():
            rows = group['results']
            self.assertEqual([r['seed'] for r in rows], list(range(2000, 2024)))
            for key in ('lru', 'frequency'):
                self.assertEqual(summarize(rows, key), group['vs_' + key])
        self.assertEqual(runs['wander']['vs_lru']['wins'], 23)
        self.assertEqual(runs['return']['vs_frequency']['losses'], 24)


if __name__ == '__main__':
    unittest.main()
