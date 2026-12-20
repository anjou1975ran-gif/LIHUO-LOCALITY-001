"""Independent E3 probe: cross-thread mutation after validation, before JSON encoding.

The source is frozen and unmodified. A barrier at the json.dumps boundary
makes the TOCTOU window deterministic: one thread validates; another changes
a nested built-in dict before serialization.
"""
import hashlib
import json
import threading
import unittest
from unittest.mock import patch

import cognitive_port as cp


class ConcurrentMutationIntegrityProbe(unittest.TestCase):
    def test_cross_thread_mutation_bypasses_validated_string_budget(self):
        descriptor = {"nested": {"payload": "safe"}}
        mutated_payload = "x" * (cp.MAX_CANONICAL_JSON_STRING_CHARS + 1)
        serializer_entered = threading.Event()
        mutation_complete = threading.Event()
        result = {}
        errors = []
        original_dumps = cp.json.dumps

        def gated_dumps(obj, **kwargs):
            serializer_entered.set()
            if not mutation_complete.wait(timeout=5):
                raise AssertionError("mutation barrier timed out")
            return original_dumps(obj, **kwargs)

        def calculate():
            try:
                result["digest"] = cp.compute_integrity_ref(descriptor)
            except BaseException as exc:
                errors.append(exc)

        worker = threading.Thread(target=calculate, name="canonical-hash-worker")
        with patch.object(cp.json, "dumps", side_effect=gated_dumps):
            worker.start()
            self.assertTrue(serializer_entered.wait(timeout=5),
                            "canonicalizer never reached serialization boundary")
            # This mutation occurs after _validate_canonical_json_tree returned
            # and before json.dumps observes the nested object.
            descriptor["nested"]["payload"] = mutated_payload
            mutation_complete.set()
            worker.join(timeout=10)

        self.assertFalse(worker.is_alive(), "canonicalization worker did not terminate")
        self.assertEqual(errors, [])
        self.assertIn("digest", result)

        # Verify that the returned digest describes the over-budget post-check
        # state, not the bounded state that validation actually inspected.
        canonical_post_mutation = {
            "nested": {"payload": mutated_payload}
        }
        expected_bytes = original_dumps(
            canonical_post_mutation,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
        expected_digest = "sha256:" + hashlib.sha256(expected_bytes).hexdigest()

        self.assertEqual(result["digest"], expected_digest)
        self.assertGreater(len(mutated_payload), cp.MAX_CANONICAL_JSON_STRING_CHARS)
        self.assertGreater(len(expected_bytes), cp.MAX_CANONICAL_JSON_STRING_CHARS)
        print("F04_CONCURRENT_MUTATION_METRICS", {
            "validated_payload_chars": len("safe"),
            "post_validation_payload_chars": len(mutated_payload),
            "configured_string_budget": cp.MAX_CANONICAL_JSON_STRING_CHARS,
            "serialized_bytes": len(expected_bytes),
            "returned_digest_matches_post_mutation_state": True,
            "threaded_reproduction": True,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
