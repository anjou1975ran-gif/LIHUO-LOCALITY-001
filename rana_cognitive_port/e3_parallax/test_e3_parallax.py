"""PARALLAX independent E3 tests for RANA Increment 018.

Imports the frozen mirror module unchanged. The interleaving test is a
deterministic schedule harness for concurrent mutation between validation
and serialization; it does not modify production source.
"""
import hashlib
import threading
import time
import tracemalloc
import unittest
from unittest.mock import patch

import cognitive_port as cp


class ParallaxIncrement018E3(unittest.TestCase):
    def setUp(self):
        self.original_limit = cp.MAX_CANONICAL_JSON_STRING_CHARS
        self.original_depth = cp.MAX_CANONICAL_JSON_DEPTH
        self.original_nodes = cp.MAX_CANONICAL_JSON_NODES

    def tearDown(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = self.original_limit
        cp.MAX_CANONICAL_JSON_DEPTH = self.original_depth
        cp.MAX_CANONICAL_JSON_NODES = self.original_nodes

    def test_key_and_value_share_inclusive_aggregate_budget(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 5
        self.assertTrue(cp.compute_integrity_ref({"k": "1234"}).startswith("sha256:"))
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
            cp.compute_integrity_ref({"k": "12345"})

    def test_sibling_and_nested_strings_are_aggregated(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 5
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
            cp.compute_integrity_ref({"a": "12", "b": "123"})
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
            cp.compute_integrity_ref({"a": {"b": "1234"}})

    def test_unicode_codepoint_boundary_and_control_character_escaping(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 3
        self.assertTrue(cp.compute_integrity_ref({"k": "💩💩"}).startswith("sha256:"))

        cp.MAX_CANONICAL_JSON_STRING_CHARS = 100
        original_sha256 = cp.hashlib.sha256
        captured = {}

        def capture(payload):
            captured["payload"] = payload
            return original_sha256(payload)

        with patch.object(cp.hashlib, "sha256", side_effect=capture):
            digest = cp.compute_integrity_ref({"k": "\x00" * 99})

        self.assertTrue(digest.startswith("sha256:"))
        self.assertGreater(len(captured["payload"]), 4 * 100)
        self.assertEqual(captured["payload"].count(b"\\u0000"), 99)

    def test_depth_limit_inclusive_boundary_and_overflow(self):
        cp.MAX_CANONICAL_JSON_DEPTH = 64
        at_boundary = None
        for _ in range(63):
            at_boundary = [at_boundary]
        self.assertTrue(cp.compute_integrity_ref({"v": at_boundary}).startswith("sha256:"))

        over_boundary = [at_boundary]
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_DEPTH_LIMIT"):
            cp.compute_integrity_ref({"v": over_boundary})

    def test_node_limit_rejects_wide_nested_list(self):
        cp.MAX_CANONICAL_JSON_NODES = 4
        self.assertTrue(cp.compute_integrity_ref({"a": [1]}).startswith("sha256:"))
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NODE_LIMIT"):
            cp.compute_integrity_ref({"a": [1, 2]})

    def test_depth_and_node_budgets_interact_and_fail_closed(self):
        value = {"a": [[0]]}
        cp.MAX_CANONICAL_JSON_DEPTH = 1
        cp.MAX_CANONICAL_JSON_NODES = 100
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_DEPTH_LIMIT"):
            cp.compute_integrity_ref(value)

        cp.MAX_CANONICAL_JSON_DEPTH = 64
        cp.MAX_CANONICAL_JSON_NODES = 3
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NODE_LIMIT"):
            cp.compute_integrity_ref(value)

    def test_near_node_budget_resource_profile_and_prevalidation_copy(self):
        # The input itself is prepared before tracing. The function then makes
        # a complete top-level shallow copy before its node budget is enforced.
        descriptor = {f"k{i:05d}": "x" for i in range(50_000)}
        tracemalloc.start()
        started = time.perf_counter()
        try:
            with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NODE_LIMIT"):
                cp.compute_integrity_ref(descriptor)
            elapsed = time.perf_counter() - started
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        print(
            "RESOURCE_PROFILE entries=50000 "
            f"elapsed_s={elapsed:.6f} current_mib={current / 1048576:.3f} "
            f"peak_mib={peak / 1048576:.3f}"
        )
        # A measurable copy allocation occurs before the validator rejects.
        self.assertGreater(peak, 1 * 1024 * 1024)

    def test_string_limit_error_diagnostic_is_stable(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 2
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_STRING_LIMIT"):
            cp.compute_integrity_ref({"k": "xx"})

    def test_custom_python_container_and_string_subclasses_are_rejected(self):
        class EvilDict(dict):
            def items(self):
                raise AssertionError("overridden items must not execute")

        class EvilList(list):
            def __iter__(self):
                raise AssertionError("overridden iteration must not execute")

        class EvilString(str):
            pass

        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NON_JSON_VALUE"):
            cp.compute_integrity_ref({"x": EvilDict(a=1)})
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NON_JSON_VALUE"):
            cp.compute_integrity_ref({"x": EvilList([1])})
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NON_JSON_VALUE"):
            cp.compute_integrity_ref({"x": EvilString("value")})

        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NON_JSON_OBJECT_KEY"):
            cp.compute_integrity_ref({EvilString("key"): "value"})

    def test_lone_surrogate_fails_closed(self):
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"k": "\ud800"})

    def test_non_finite_float_fails_closed(self):
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"k": float("nan")})

    def test_nested_mutation_between_validation_and_serialization_bypasses_budget(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 32
        nested = {"payload": "ok"}
        descriptor = {"nested": nested}
        original_dumps = cp.json.dumps
        validation_finished = threading.Event()
        mutation_finished = threading.Event()

        def concurrent_writer():
            if not validation_finished.wait(timeout=5):
                return
            nested["payload"] = "X" * 10_000
            mutation_finished.set()

        writer = threading.Thread(target=concurrent_writer, daemon=True)
        writer.start()

        def pause_for_concurrent_mutation(obj, **kwargs):
            # json.dumps is called only after _validate_canonical_json_tree
            # returned. Release the other thread in this exact gap.
            validation_finished.set()
            if not mutation_finished.wait(timeout=5):
                raise AssertionError("concurrent mutation did not complete")
            return original_dumps(obj, **kwargs)

        try:
            with patch.object(cp.json, "dumps", side_effect=pause_for_concurrent_mutation):
                digest = cp.compute_integrity_ref(descriptor)
        finally:
            validation_finished.set()
            writer.join(timeout=5)

        self.assertFalse(writer.is_alive())
        self.assertTrue(digest.startswith("sha256:"))
        self.assertEqual(len(nested["payload"]), 10_000)
        expected = original_dumps(
            {"nested": {"payload": "X" * 10_000}},
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        self.assertEqual(digest, "sha256:" + hashlib.sha256(expected).hexdigest())

    def test_canonical_order_and_sha256_are_deterministic(self):
        left = {"z": [3, 2, 1], "a": {"b": "value"}, "integrity_ref": "excluded"}
        right = {"a": {"b": "value"}, "integrity_ref": "different", "z": [3, 2, 1]}
        canonical = {"a": {"b": "value"}, "z": [3, 2, 1]}
        payload = cp.json.dumps(
            canonical,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        expected = "sha256:" + hashlib.sha256(payload).hexdigest()
        self.assertEqual(cp.compute_integrity_ref(left), expected)
        self.assertEqual(cp.compute_integrity_ref(right), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
