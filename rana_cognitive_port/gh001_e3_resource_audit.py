"""Independent GH-001 E3 resource-boundary tests for Increment 018.

These tests are intentionally separate from the engineering test module.
They import the exact frozen cognitive_port.py from the audited mirror branch.
"""
import hashlib
import json
import pathlib
import sys
import time
import tracemalloc
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cognitive_port as cp


class GH001ResourceAudit(unittest.TestCase):
    def setUp(self):
        self.original_limit = cp.MAX_CANONICAL_JSON_STRING_CHARS

    def tearDown(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = self.original_limit

    def test_01_exact_aggregate_boundary_and_limit_plus_one(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 5
        self.assertTrue(cp.compute_integrity_ref({"k": "1234"}).startswith("sha256:"))
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
            cp.compute_integrity_ref({"k": "12345"})

    def test_02_four_byte_unicode_is_counted_as_code_points_not_utf8_bytes(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 5
        value = "😀" * 4
        digest = cp.compute_integrity_ref({"k": value})
        self.assertTrue(digest.startswith("sha256:"))
        self.assertEqual(len(value), 4)
        self.assertEqual(len(value.encode("utf-8")), 16)

    def test_03_control_character_json_escape_expansion(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 5
        value = "\x01" * 4
        observed = {}
        original_dumps = json.dumps

        def recording_dumps(*args, **kwargs):
            rendered = original_dumps(*args, **kwargs)
            observed["rendered"] = rendered
            return rendered

        with mock.patch.object(cp.json, "dumps", side_effect=recording_dumps):
            digest = cp.compute_integrity_ref({"k": value})
        self.assertTrue(digest.startswith("sha256:"))
        self.assertEqual(len(value) + 1, 5)  # key + value code points
        self.assertGreater(len(observed["rendered"]), len(value) + 1)
        self.assertGreater(len(observed["rendered"].encode("utf-8")), 5 * 4)

    def test_04_over_limit_rejected_before_json_serialization(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 4
        with mock.patch.object(cp.json, "dumps", side_effect=AssertionError("serializer reached")):
            with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
                cp.compute_integrity_ref({"k": "1234"})

    def test_05_surrogate_code_point_fails_closed_during_utf8_encoding(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 4
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"k": "\ud800"})

    def test_06_depth_limit_boundary(self):
        accepted = "leaf"
        for _ in range(cp.MAX_CANONICAL_JSON_DEPTH - 1):
            accepted = [accepted]
        self.assertTrue(cp.compute_integrity_ref({"x": accepted}).startswith("sha256:"))
        rejected = [accepted]
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_DEPTH_LIMIT"):
            cp.compute_integrity_ref({"x": rejected})

    def test_07_cyclic_container_is_bounded_by_depth_guard(self):
        value = []
        value.append(value)
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_DEPTH_LIMIT"):
            cp.compute_integrity_ref({"x": value})

    def test_08_top_level_wide_map_hits_node_limit_after_shallow_copy(self):
        # The descriptor is pre-built outside the measurement. compute_integrity_ref
        # first scans top-level keys and constructs a shallow canonical copy, then
        # invokes the iterative node/string validator. Record the incremental cost.
        value = {f"field-{i:06d}": None for i in range(50_001)}
        tracemalloc.start()
        started = time.perf_counter()
        try:
            with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NODE_LIMIT"):
                cp.compute_integrity_ref(value)
            elapsed = time.perf_counter() - started
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        print(
            "GH001_WIDE_MAP_METRIC "
            f"entries={len(value)} elapsed_seconds={elapsed:.6f} "
            f"tracemalloc_current_bytes={current} tracemalloc_peak_bytes={peak}"
        )
        self.assertGreater(peak, 0)

    def test_09_top_level_key_budget_is_checked_after_shallow_copy(self):
        # 10,001 keys × 101 code points exceed the string budget while staying
        # below the node budget. The current implementation copies this mapping
        # before the iterative validator detects the key-string overflow.
        value = {("k" * 96) + f"{i:05d}": None for i in range(10_001)}
        tracemalloc.start()
        started = time.perf_counter()
        try:
            with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
                cp.compute_integrity_ref(value)
            elapsed = time.perf_counter() - started
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        print(
            "GH001_TOPLEVEL_STRING_METRIC "
            f"entries={len(value)} elapsed_seconds={elapsed:.6f} "
            f"tracemalloc_current_bytes={current} tracemalloc_peak_bytes={peak}"
        )
        self.assertGreater(peak, 0)

    def test_10_nested_and_sibling_string_aggregation(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 8
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
            cp.compute_integrity_ref({"a": "12", "b": {"c": "1234"}})

    def test_11_non_json_custom_container_rejected(self):
        class DictSubclass(dict):
            pass

        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NON_JSON_VALUE"):
            cp.compute_integrity_ref({"x": DictSubclass(a=1)})

    def test_12_canonical_digest_matches_independent_reference(self):
        descriptor = {
            "z": [1, True, None, "é"],
            "a": {"inner": "value"},
            "integrity_ref": "excluded-from-digest",
        }
        canonical = {k: v for k, v in descriptor.items() if k != "integrity_ref"}
        payload = json.dumps(
            canonical, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
        expected = "sha256:" + hashlib.sha256(payload).hexdigest()
        self.assertEqual(cp.compute_integrity_ref(descriptor), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
