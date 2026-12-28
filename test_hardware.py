# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Check power assumptions and every catalog entry without probing equipment."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import math
import unittest
from unittest.mock import patch

import hardware


class HardwareTests(unittest.TestCase):
    def run_cli(self, *args):
        stream = io.StringIO()
        with redirect_stdout(stream):
            hardware.main(args)
        return json.loads(stream.getvalue())

    def test_all_published_profiles(self):
        rows = hardware.profiles()
        listing = self.run_cli("--list")
        self.assertEqual([r["id"] for r in rows], [r["id"] for r in listing])
        for row in rows:
            with self.subTest(system=row["id"]):
                report = hardware.scenario(row["id"])
                self.assertEqual(report["profile"], row)
                self.assertTrue(row["sources"])
                self.assertTrue(all(s["url"].startswith("https://") for s in row["sources"]))
                result = report["estimates"]
                self.assertEqual(result["nas_transfer_seconds"] is None, row["lan"] is None)
                self.assertEqual(result["nas_payload_gb_s"] is None, row["lan"] is None)
                if row["lan"] is not None:
                    self.assertAlmostEqual(result["nas_transfer_seconds"] * row["lan"], 380)
                if row["dcV"] is None or row["id"] == "minisforum-ms-s1-max":
                    self.assertIsNone(result["external_dc_a"])
                else:
                    self.assertAlmostEqual(result["external_dc_a"] * row["dcV"], 108)
                json.dumps(report, allow_nan=False)

    def test_default_ac_and_dc_are_separate(self):
        report = self.run_cli()
        self.assertEqual(report["profile"]["id"], "spark-fe")
        values = report["estimates"]
        self.assertAlmostEqual(values["apparent_va"], 126.3157894736842)
        self.assertAlmostEqual(values["ac_rms_a"], 1.0526315789473684)
        self.assertAlmostEqual(values["wall_energy_kwh"], 2.88)
        self.assertEqual(values["dc_output_w"], 108)
        self.assertEqual(values["conversion_loss_w"], 12)
        self.assertEqual(values["external_dc_a"], 2.25)
        self.assertEqual(values["nas_payload_gb_s"], 1)
        self.assertEqual(values["nas_transfer_seconds"], 38)

    def test_adjustable_inputs(self):
        report = self.run_cli("--system", "spark-fe", "--wall-watts", "184", "--volts", "230",
                              "--pf", "0.8", "--hours", "1.5", "--efficiency", "0.75",
                              "--file-gb", "125", "--payload", "0.5")
        values = report["estimates"]
        self.assertAlmostEqual(values["ac_rms_a"], 1)
        self.assertAlmostEqual(values["external_dc_a"], 2.875)
        self.assertAlmostEqual(values["wall_energy_kwh"], 0.276)
        self.assertAlmostEqual(values["nas_transfer_seconds"], 200)

    def test_internal_supply_and_unknown_links(self):
        internal = hardware.scenario("minisforum-ms-s1-max")
        self.assertIsNone(internal["estimates"]["assumed_external_dc_v"])
        self.assertIsNone(internal["estimates"]["external_dc_a"])
        missing = hardware.scenario("acer-gn100-64")["estimates"]
        self.assertIsNone(missing["nas_transfer_seconds"])
        self.assertIsNone(missing["external_dc_a"])

    def test_zero_scenario_and_invalid_inputs(self):
        values = hardware.scenario(wall_watts=0, file_gb=0, hours=0)["estimates"]
        for key in ("ac_rms_a", "wall_energy_kwh", "external_dc_a", "nas_transfer_seconds"):
            self.assertEqual(values[key], 0)
        for name in ("pf", "volts", "hours", "efficiency", "file_gb", "payload", "wall_watts"):
            invalid = [False, -1, "1", math.nan, math.inf]
            if name in ("pf", "volts", "efficiency", "payload"):
                invalid.append(0)
            if name in ("pf", "efficiency", "payload"):
                invalid.append(1.001)
            for value in invalid:
                with self.subTest(field=name, value=value), self.assertRaises(ValueError):
                    hardware.scenario(**{name: value})
        for case in ({"payload": 5e-324}, {"hours": 1e308}, {"pf": 5e-324}):
            with self.assertRaises(ValueError):
                hardware.scenario(**case)

    def test_no_fallback_and_cli_errors(self):
        with self.assertRaises(ValueError):
            hardware.lookup("missing")
        for args in (("--system", "missing"), ("--pf", "nan"), ("--volts", "0")):
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stopped:
                hardware.main(args)
            self.assertEqual(stopped.exception.code, 2)

    def test_catalog_is_data_only(self):
        row = hardware.lookup("spark-fe")
        prefix = hardware.MARKER
        good = prefix + json.dumps([row]) + ";"
        for raw in ("", good[:-1], good + "fake();", "fake();" + good,
                    prefix + "[];", prefix + json.dumps([row, row]) + ";",
                    prefix + json.dumps([dict(row, lan=-10)]) + ";"):
            with patch.object(hardware, "CATALOG") as catalog:
                catalog.read_text.return_value = raw
                with self.assertRaises(ValueError):
                    hardware.profiles()





class IntegrationTests(unittest.TestCase):
    def test_profile_applies_to_memory_plan(self):
        import subprocess
        import sys
        from pathlib import Path
        for model, slots in [('spark-fe',47), ('asus-gx10-64',18)]:
            cmd = [sys.executable, '-B', str(Path(__file__).with_name('memory_plan.py')), '--system', model]
            result = json.loads(subprocess.check_output(cmd))
            self.assertEqual(result['slots'], slots)

    def test_outside_ratings(self):
        row = hardware.scenario(wall_watts=300)
        self.assertTrue(row['exceeds_listed_output'])
        self.assertIsNone(row['estimates']['external_dc_a'])


if __name__ == "__main__":
    unittest.main()
