# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Independent checks of routing, numerical output, paging and scratch-file handling."""

import json
import math
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

import expert_lab as lab


class ExpertLabTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()

    def test_known_workload_and_accounting(self):
        report = lab.run_lab(self.base)
        self.assertEqual(report, json.loads(json.dumps(report, allow_nan=False)))
        self.assertEqual(report, lab.run_lab(self.base))
        self.assertEqual((report["steps"], report["experts"]), (32, 8))
        self.assertEqual((report["hits"], report["misses"]), (55, 9))
        self.assertEqual(report["bytes_read"], 9 * (12 + 2 * 12 * 24 * 4 + 4))
        self.assertTrue(report["verified"])
        self.assertLessEqual(report["max_error"], 1e-12)
        self.assertEqual(report["peak_cached"], 2)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_lru_simulation_across_all_budgets(self):
        for slots in range(1, 9):
            with self.subTest(cache_slots=slots):
                result = lab.run_lab(self.base, slots)
                cached, hits, loads, peak = [], 0, 0, 0
                for step, event in enumerate(result["trace"], 1):
                    self.assertEqual(event["step"], step)
                    self.assertEqual(len(set(event["routes"])), 2)
                    self.assertAlmostEqual(sum(event["weights"]), 1)
                    before = loads
                    for expert in event["routes"]:
                        if expert in cached:
                            hits += 1
                            cached.remove(expert)
                        else:
                            loads += 1
                        cached.append(expert)
                        cached = cached[-slots:]
                        peak = max(peak, len(cached))
                    self.assertEqual(event["cached"], cached)
                    self.assertEqual(event["misses"], loads - before)
                    self.assertEqual(event["hits"], 2 - (loads - before))
                self.assertEqual(peak, result["peak_cached"])
                self.assertLessEqual(peak, slots)
                self.assertEqual((hits, loads), (result["hits"], result["misses"]))
                self.assertEqual(hits + loads, 2 * result["steps"])
                self.assertEqual(result["bytes_read"], loads * lab.FILE_BYTES)
                self.assertTrue(result["verified"])

    def test_cache_hits_do_not_load_files_and_lru_really_evicts(self):
        for i in range(3):
            lab._write(self.base, i)
        cache = lab._ExpertCache(self.base, 2)
        with patch.object(lab, "_read", wraps=lab._read) as reads:
            for i in (0, 1, 0, 2, 0, 1):
                cache.get(i)
            self.assertEqual([call.args[1] for call in reads.call_args_list], [0, 1, 2, 1])
        self.assertEqual(list(cache.loaded), [0, 1])

    def test_invalid_budgets_do_not_touch_disk(self):
        for slots in (0, -1, 9, True, 2.0, "2", None):
            with self.subTest(slots=slots), self.assertRaises(ValueError):
                lab.run_lab(self.base, slots)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_two_slot_comparison_reproduces_advantage_and_counterexample(self):
        with patch.object(lab, "_read", wraps=lab._read) as reads, \
                patch.object(lab, "_project", wraps=lab._project) as projections:
            report = lab.compare_policies(self.base)
        self.assertTrue(report["verified"])
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), report)
        mixed = report["workloads"]["mixed_scan"]
        sequential = report["workloads"]["sequential"]
        self.assertEqual((mixed["lru"]["misses"], mixed["aged_lfu"]["misses"]), (64, 51))
        self.assertEqual((sequential["lru"]["misses"], sequential["aged_lfu"]["misses"]), (9, 21))
        self.assertEqual((mixed["bytes_saved"], sequential["bytes_saved"]), (30160, -27840))
        self.assertEqual(reads.call_count, 64 + 51 + 9 + 21)
        self.assertEqual(projections.call_count, 2 * 2 * 32 * 2)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_comparison_caps_and_equivalence_at_every_capacity(self):
        for slots in range(1, lab.EXPERTS + 1):
            with self.subTest(cache_slots=slots):
                result = lab.compare_policies(self.base, slots)
                self.assertTrue(result["verified"])
                for run in result["workloads"].values():
                    self.assertTrue(run["identical_routes"])
                    self.assertTrue(run["identical_outputs"])
                    for policy in ("lru", "aged_lfu"):
                        row = run[policy]
                        self.assertLessEqual(row["peak_cached"], slots)
                        self.assertEqual(row["hits"] + row["misses"], 2 * row["steps"])
                        self.assertEqual(row["bytes_read"], row["misses"] * lab.FILE_BYTES)
                        self.assertLessEqual(row["max_error"], lab.TOLERANCE)
                    if slots in (1, lab.EXPERTS):
                        self.assertEqual(run["bytes_saved"], 0)

    def test_frequency_counters_age_and_evict_before_read(self):
        for expert in range(3):
            lab._write(self.base, expert)
        cache = lab._ExpertCache(self.base, 2, "aged_lfu")
        original_read = lab._read

        def checked_read(folder, expert):
            self.assertLess(len(cache.loaded), cache.slots)
            return original_read(folder, expert)

        with patch.object(lab, "_read", side_effect=checked_read):
            for _ in range(16):
                cache.get(0)
            self.assertEqual(cache.counts[0], 16)
            cache.get(1)
            self.assertEqual(cache.counts[0], 8)
            cache.get(2)
            self.assertEqual(list(cache.loaded), [0, 2])
            for _ in range(1000):
                cache.get(2)
            self.assertEqual(cache.counts[0], 0)
            self.assertLessEqual(max(cache.counts), 31)
            self.assertEqual(len(cache.counts), lab.EXPERTS)
            cache.get(1)
            self.assertEqual(list(cache.loaded), [2, 1])

    def test_comparison_rejects_errors_and_does_not_mask_bad_results(self):
        with self.assertRaises(ValueError):
            lab.compare_policies(self.base, 0)
        with self.assertRaises(ValueError):
            lab.run_lab(self.base, policy="unknown")
        with patch.object(lab, "_read", side_effect=ValueError("Invalid file")):
            with self.assertRaisesRegex(ValueError, "Invalid file"):
                lab.compare_policies(self.base)
        with patch.object(lab, "_project", return_value=[0.] * lab.WIDTH):
            self.assertFalse(lab.compare_policies(self.base)["verified"])
        with patch.object(lab, "_project", return_value=[math.nan] * lab.WIDTH):
            with self.assertRaisesRegex(ValueError, "Non-finite"):
                lab.compare_policies(self.base)
        self.assertEqual(list(self.base.iterdir()), [])

    def test_router_tie_near_ties_and_large_logits(self):
        self.assertEqual(lab._route([0.0] * lab.WIDTH), ([0, 1], [0.5, 0.5]))
        for shift, order in ((-1e-10, [0, 1]), (1e-10, [1, 0])):
            phi = math.pi / 8 + shift
            ids, weights = lab._route([math.cos(phi), math.sin(phi)] + [0] * (lab.WIDTH - 2))
            self.assertEqual(ids, order)
            self.assertGreater(weights[0], weights[1])
            self.assertAlmostEqual(sum(weights), 1)
        _, weights = lab._route([1e6] + [0] * (lab.WIDTH - 1))
        self.assertEqual(weights, [1.0, 0.0])

    def test_single_nonzero_channel_has_known_projection(self):
        flat = [0.] * (2 * lab.WIDTH * lab.HIDDEN)
        flat[3 * lab.WIDTH + 1] = 0.25
        flat[lab.WIDTH * lab.HIDDEN + 2 * lab.HIDDEN + 3] = -0.125
        x, expected = [0.] * lab.WIDTH, [0.] * lab.WIDTH
        x[1] = 0.5
        expected[2] = -0.125 * math.tanh(0.125)
        self.assertEqual(lab._project(flat, x), expected)

    def test_verifier_catches_a_bad_projection(self):
        with patch.object(lab, "_project", return_value=[0.] * lab.WIDTH):
            report = lab.run_lab(self.base)
        self.assertFalse(report["verified"])
        self.assertGreater(report["max_error"], report["tolerance"])

    def test_invalid_payload_types_and_dimensions(self):
        lab._write(self.base, 0)
        file = lab._path(self.base, 0)
        raw = file.read_bytes()
        self.assertEqual(lab._read(self.base, 0), lab._weights(0))

        def changed(offset, replacement):
            data = raw[:offset] + replacement + raw[offset + len(replacement):-4]
            return data + struct.pack("<I", zlib.crc32(data))

        variants = {
            "truncated": raw[:-1], "extra": raw + b"X",
            "checksum": bytes(raw[:-1]) + bytes([raw[-1] ^ 1]),
            "unknown type": changed(0, b"????"),
            "wrong ID": changed(6, b"\x01"),
            "wrong width": changed(8, b"\x20"),
            "NaN": changed(12, struct.pack("<f", math.nan)),
            "infinity": changed(12, struct.pack("<f", math.inf)),
            "out of bounds": changed(12, struct.pack("<f", 1.0)),
        }
        for name, data in variants.items():
            with self.subTest(name=name), self.assertRaises(ValueError):
                file.write_bytes(data)
                lab._read(self.base, 0)

    def test_unrelated_file_survives_success_and_failure(self):
        sentinel = lab._path(self.base, 0)
        sentinel.write_text("keep", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            lab._write(self.base, 0)
        self.assertTrue(lab.run_lab(self.base)["verified"])
        with patch.object(lab, "_read", side_effect=OSError("read failed")):
            with self.assertRaisesRegex(OSError, "read failed"):
                lab.run_lab(self.base)
        self.assertEqual(list(self.base.iterdir()), [sentinel])
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep")
        with self.assertRaises(ValueError):
            lab.run_lab(sentinel)

    def test_symlinked_mount_path_and_linked_expert_are_rejected(self):
        real = self.base / "real"
        real.mkdir()
        (real / "sub").mkdir()
        lab._write(real, 0)
        alias = self.base / "alias"
        try:
            alias.symlink_to(real, target_is_directory=True)
            lab._path(self.base, 0).symlink_to(lab._path(real, 0))
        except (NotImplementedError, OSError):
            self.skipTest("Symlink creation is unavailable on this system")
        with self.assertRaises(ValueError):
            lab.run_lab(alias / "sub")
        with self.assertRaises(ValueError):
            lab._read(self.base, 0)
        self.assertEqual(list((real / "sub").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
