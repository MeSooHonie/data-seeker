# Data Seeker · Jordan Holmes · See LICENSE for terms.
import json
from pathlib import Path
import random
import tempfile
import unittest

import memory_plan as planner


class AllocationTests(unittest.TestCase):
    def test_histogram_against_eight_independent_replays(self):
        rng = random.Random(913)
        for n in (0, 1, 2, 7, 29, 1024):
            trace = [rng.randrange(8) for _ in range(n)]
            for k, estimated in enumerate(planner.lru_curve(trace), 1):
                resident = {}
                count = 0
                for t, expert in enumerate(trace):
                    if expert not in resident:
                        count += 1
                        if len(resident) == k:
                            del resident[min(resident, key=resident.get)]
                    resident[expert] = t
                self.assertEqual(estimated, count)

    def test_snapshot_and_all_slider_positions(self):
        sample = planner.synthetic()
        rows = planner.browser_rows()
        text = Path(__file__).with_name('trace.js').read_text(encoding='utf-8')
        self.assertEqual(rows, json.loads(text.split('globalThis.DS_PLANS = ')[1].split(';')[0]))
        for k, row in enumerate(rows, 8):
            self.assertLessEqual(row['calibration'], row['balanced_calibration'])
            self.assertLessEqual(sum(row['allocation']), k)
            self.assertEqual(sum(row['balanced']), k)
            self.assertLessEqual(max(row['balanced'])-min(row['balanced']), 1)
        result = planner.plan(sample)
        self.assertEqual(result['slots'], 47)
        self.assertEqual(result['unassigned_mb'], 250)
        self.assertEqual((result['holdout'], result['balanced_holdout']), (289, 430))

    def test_allocation_does_not_depend_on_future(self):
        traces = planner.synthetic()
        a = planner.plan(traces)
        for seq in traces:
            seq[len(seq)//2:] = [2] * (len(seq)//2)
        b = planner.plan(traces)
        for key in ('allocation', 'balanced', 'calibration'):
            self.assertEqual(a[key], b[key])
        self.assertEqual(b['holdout'], 8)

    def test_input_limits_and_real_file(self):
        for invalid in ([], [[]], [[1]], [[1, 9]], [[True, 1]], [[0.0, 0]], [[1, 1]]*129):
            with self.assertRaises(ValueError):
                planner.plan(invalid)
        for kw in ({'block_mb':0}, {'reserved_mb':-1}, {'ram_mb':23000}):
            with self.assertRaises(ValueError):
                planner.plan([[0, 1]], **kw)
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / 'test.json'
            f.write_text('[[0,1,0,1],[1,1,1,1]]')
            self.assertEqual(planner.plan(planner.read_traces(f))['holdout'], 3)
            f.write_bytes(b' '*4_000_001)
            with self.assertRaises(ValueError):
                planner.read_traces(f)
