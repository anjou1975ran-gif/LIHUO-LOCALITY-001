"""PARALLAX independent E3 characterization tests for official PR #186 snapshot."""
import tracemalloc
import unittest
from unittest.mock import patch
import cognitive_port as cp

class ParallaxE3Tests(unittest.TestCase):
    def test_f01_controlled_interleaving_mutates_nested_tree_after_validation(self):
        original_dumps = cp.json.dumps
        nested = {"payload": "ok"}
        old_limit = cp.MAX_CANONICAL_JSON_STRING_CHARS
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 16
        def mutate_then_serialize(value, *args, **kwargs):
            nested["payload"] = "X" * 256
            return original_dumps(value, *args, **kwargs)
        try:
            with patch.object(cp.json, "dumps", side_effect=mutate_then_serialize):
                digest = cp.compute_integrity_ref({"nested": nested})
        finally:
            cp.MAX_CANONICAL_JSON_STRING_CHARS = old_limit
        print("F01 reproduced: nested payload mutated after validation and included in serialized digest")
        self.assertTrue(digest.startswith("sha256:"))
        self.assertEqual(len(nested["payload"]), 256)

    def test_f02_top_level_shallow_copy_precedes_node_budget(self):
        value = {f"key-{i}": i for i in range(30000)}
        old_limit = cp.MAX_CANONICAL_JSON_NODES
        try:
            cp.MAX_CANONICAL_JSON_NODES = 8
            tracemalloc.start()
            with self.assertRaisesRegex(cp.PortError, "INTEGRITY_NODE_LIMIT"):
                cp.compute_integrity_ref(value)
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
        finally:
            cp.MAX_CANONICAL_JSON_NODES = old_limit
            if tracemalloc.is_tracing():
                tracemalloc.stop()
        print(f"F02 measured traced peak allocation before budget rejection: {peak} bytes")
        self.assertGreater(peak, 500_000, f"unexpectedly low peak allocation: {peak}")

    def test_increment_019_exact_list_rejects_hostile_bool_without_calling_it(self):
        class HostileList(list):
            def __bool__(self):
                raise AssertionError("hostile __bool__ executed")
        with self.assertRaisesRegex(cp.PortError, "INVALID_EVIDENCE_REFS"):
            cp.transition_cultivation("VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                evidence_refs=HostileList(["evidence"]), reviewer_ref="reviewer")

    def test_increment_019_reviewer_object_rejected_without_truthiness(self):
        class HostileReviewer:
            def __bool__(self):
                raise AssertionError("hostile reviewer __bool__ executed")
        with self.assertRaisesRegex(cp.PortError, "INVALID_REVIEWER_REF"):
            cp.transition_cultivation("VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                evidence_refs=["evidence"], reviewer_ref=HostileReviewer())

    def test_adjacent_input_types_fail_closed(self):
        for bad in ((), "evidence", {"evidence"}, 0, False):
            with self.subTest(value_type=type(bad).__name__):
                with self.assertRaisesRegex(cp.PortError, "INVALID_EVIDENCE_REFS"):
                    cp.transition_cultivation("VALIDATION_PENDING", "VALIDATED_WITHIN_SCOPE",
                        evidence_refs=bad, reviewer_ref="reviewer")

if __name__ == "__main__":
    unittest.main(verbosity=2)
