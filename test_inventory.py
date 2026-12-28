# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Tiny synthetic headers and bytes only. No model or network needed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import inventory as inv


def tensor(dtype, shape, start, end):
    return dict(dtype=dtype, shape=shape, data_offsets=[start, end])


class InventoryTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)

    def file(self, obj, size=0, name="model.safetensors"):
        raw = obj if isinstance(obj, bytes) else json.dumps(obj).encode("utf-8")
        raw += b" " * (-len(raw) % 8)
        path = self.folder / name
        path.write_bytes(len(raw).to_bytes(8, "little") + raw + b"\0" * size)
        return path

    def test_mixed_shapes_order_and_groups(self):
        file = self.file({
            "__metadata__": {"format": "pt"},
            "model.layers.12.mlp.experts.1.down": tensor("F4", [2, 6], 12, 18),
            "model.layers.12.mlp.experts.1.up": tensor("BF16", [2, 3], 0, 12),
            "model.layers.12.router": tensor("U8", [2], 18, 20),
            "model.layers.13.zero": tensor("F16", [5, 0], 12, 12),
            "embed.bias": tensor("F32", [], 20, 24),
        }, 24)
        before = file.read_bytes()
        result = inv.inspect_model(file)
        self.assertEqual(result["tensors"], 5)
        self.assertEqual(result["file_bytes"], len(before))
        self.assertEqual(result["payload_bytes"], 24)
        self.assertEqual(result["stored_elements"], 21)
        self.assertEqual(result["largest_tensor"]["bytes"], 12)
        self.assertEqual(result["layer_bytes"], {"model.layers.12": 20, "model.layers.13": 0})
        self.assertEqual(result["expert_bytes"], {"model.layers.12.mlp.experts.1": 18})
        self.assertEqual(result["outside_named_layers_bytes"], 4)
        self.assertEqual(result["outside_named_experts_bytes"], 6)
        self.assertEqual(result["minimum_nonresident_bytes"], 0)
        self.assertEqual(result["available_bytes"], 112_000_000_000)
        self.assertEqual(file.read_bytes(), before)

    def test_hypothetical_300b_without_a_large_file_or_tensor_read(self):
        # Simulate file metadata only. No sparse allocation and no real weights.
        n = 300_000_000_000
        file = self.file({"weight": tensor("F4", [n], 0, n // 2)})
        actual_fstat = os.fstat
        actual_read = os.fdopen
        reads = []

        def virtual_size(fd):
            fields = list(actual_fstat(fd))
            fields[6] += n // 2
            return os.stat_result(fields)

        def reader(*args, **kwargs):
            stream = actual_read(*args, **kwargs)
            proxy = mock.MagicMock()
            proxy.__enter__.return_value = proxy
            proxy.__exit__.side_effect = lambda *_: stream.close()
            proxy.fileno.side_effect = stream.fileno

            def track(size):
                reads.append(size)
                return stream.read(size)
            proxy.read.side_effect = track
            return proxy

        with mock.patch.object(os, "fstat", virtual_size), mock.patch.object(os, "fdopen", reader):
            report = inv.inspect_model(file)
        self.assertEqual(reads, [8, file.stat().st_size - 8])
        self.assertEqual(report["payload_bytes"], 150_000_000_000)
        self.assertEqual(report["minimum_nonresident_bytes"], 38_000_000_000)

    def test_shards_with_validated_map_and_overlap_rejection(self):
        a, b = "net-00001-of-00002.safetensors", "net-00002-of-00002.safetensors"
        path = self.file({"net.h.0.w": tensor("F16", [2], 0, 4)}, 4, a)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            inv.inspect_model(path)
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            inv.inspect_model(self.folder)
        self.file({"net.h.0.q": tensor("U8", [3], 0, 3)}, 3, b)
        manifest = self.folder / "net.safetensors.index.json"
        manifest.write_text(json.dumps({"weight_map": {"net.h.0.w": a, "net.h.0.q": b}}))
        report = inv.inspect_model(self.folder)
        self.assertEqual(report["files"], 2)
        self.assertTrue(report["checked_weight_map"])
        self.assertEqual(report["layer_bytes"], {"net.h.0": 7})
        manifest.write_text(json.dumps({"weight_map": {"net.h.0.w": "../other"}}))
        with self.assertRaisesRegex(ValueError, "weight_map"):
            inv.inspect_model(self.folder)
        manifest.unlink()
        self.file({"net.h.0.w": tensor("U8", [3], 0, 3)}, 3, b)
        with self.assertRaisesRegex(ValueError, "Duplicate tensor"):
            inv.inspect_model(self.folder)
        self.file({"bias": tensor("I8", [3], 0, 3)}, 3)
        with self.assertRaisesRegex(ValueError, "Mixed"):
            inv.inspect_model(self.folder)

    def test_invalid_shape_dtype_offsets_and_uncovered_bytes(self):
        for row in [
            tensor("F16", [-1], 0, 2), tensor("F16", [True], 0, 2),
            tensor("F16", [1.0], 0, 2), tensor("I8", [2], 1, 3),
            tensor("I8", [1], 0, 1), tensor("F4", [3], 0, 2),
            tensor("F32", [], 0, 2), tensor("F16", [1], 2, 0),
            tensor("F16", [1], False, 2), tensor("BF16", [1] * 33, 0, 2),
            tensor("F16", [2**64], 0, 2), tensor("unsupported", [1], 0, 2),
            tensor([], [1], 0, 2), {"dtype": "F16"}
        ]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                inv.inspect_model(self.file({"weight": row}, 2))
        with self.assertRaisesRegex(ValueError, "overlapping"):
            inv.inspect_model(self.file({"a": tensor("U8", [2], 0, 2),
                                         "b": tensor("U8", [1], 1, 2)}, 2))

    def test_bad_json_and_header_bounds(self):
        for raw in [b"{}", b"{\xff}", b"[]", b'{"w":{},"w":{}}', b'{"x":NaN}',
                    b'{"__metadata__":{"flag":true}}', b' {"w":{}}', b'{"x":{} }junk']:
            with self.subTest(data=raw), self.assertRaises(ValueError):
                inv.inspect_model(self.file(raw))
        path = self.folder / "model.safetensors"
        for raw in [b"abc", (2**63).to_bytes(8, "little"), (1024).to_bytes(8, "little") + b"{}"]:
            path.write_bytes(raw)
            with self.assertRaises(ValueError):
                inv.inspect_model(path)

    def test_unrelated_formats_and_symlink_rejected(self):
        wrong = self.file({"w": tensor("F16", [1], 0, 2)}, 2, "untrusted.bin")
        for path in [wrong, self.folder]:
            with self.assertRaises(ValueError):
                inv.inspect_model(path)
        alias = self.folder / "alias.safetensors"
        try:
            alias.symlink_to(wrong)
        except OSError:
            self.skipTest("Link creation not permitted")
        for path in [alias, self.folder]:
            with self.assertRaises(ValueError):
                inv.inspect_model(path)

    def test_exact_ram_boundaries_and_cli_json(self):
        f = self.file({"w": tensor("F6_E3M2", [4], 0, 3)}, 3)
        self.assertEqual(inv.inspect_model(f, "0.000000003", 0)["minimum_nonresident_bytes"], 0)
        self.assertEqual(inv.inspect_model(f, "0.000000003", "0.000000001")["minimum_nonresident_bytes"], 1)
        for bad in ["-1", "nan", "inf", "1.0000000005", 0, 16, True]:
            with self.assertRaises(ValueError):
                inv.inspect_model(f, bad, 16)
        run = subprocess.run([sys.executable, inv.__file__, str(f), "--json"],
                             capture_output=True, text=True, timeout=10, check=True)
        self.assertEqual(json.loads(run.stdout), inv.inspect_model(f))
        self.assertIn("3 bytes", inv.summary(inv.inspect_model(f)))


if __name__ == "__main__":
    unittest.main()
