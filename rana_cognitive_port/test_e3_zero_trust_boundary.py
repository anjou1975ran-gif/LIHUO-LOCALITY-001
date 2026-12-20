"""ZERO E3 trust-boundary probes for Increment 018.

These tests are intentionally separated from the frozen production module and
existing regression suite. They use a deterministic interleaving hook at the
serializer boundary to model another thread mutating a shared nested object
after validation and before serialization.
"""
import hashlib
import json
import unittest
from unittest.mock import patch

import cognitive_port
from cognitive_port import PortError, compute_integrity_ref


class CanonicalJsonTimeOfCheckTimeOfUseTests(unittest.TestCase):
    def test_nested_mutation_after_validation_bypasses_string_budget(self):
        nested = {"value": "ok"}
        descriptor = {"nested": nested}
        original_dumps = json.dumps
        injected = "X" * (cognitive_port.MAX_CANONICAL_JSON_STRING_CHARS + 1)

        def mutate_between_check_and_encode(value, **kwargs):
            # Deterministic scheduling point: compute_integrity_ref has already
            # completed _validate_canonical_json_tree before calling json.dumps.
            value["nested"]["value"] = injected
            return original_dumps(value, **kwargs)

        with patch.object(cognitive_port.json, "dumps", side_effect=mutate_between_check_and_encode):
            digest = compute_integrity_ref(descriptor)

        # A digest was returned for a payload that is over the configured
        # aggregate string limit. A fresh call now rejects the same object.
        self.assertTrue(digest.startswith("sha256:"))
        with self.assertRaisesRegex(PortError, "INTEGRITY_STRING_LIMIT"):
            compute_integrity_ref(descriptor)

        canonical = {"nested": {"value": injected}}
        encoded = original_dumps(
            canonical, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
        self.assertEqual(digest, "sha256:" + hashlib.sha256(encoded).hexdigest())

    def test_nested_mutation_changes_hashed_view_without_revalidating(self):
        nested = {"value": "before"}
        descriptor = {"nested": nested}
        original_dumps = json.dumps

        def mutate_between_check_and_encode(value, **kwargs):
            value["nested"]["value"] = "after"
            return original_dumps(value, **kwargs)

        with patch.object(cognitive_port.json, "dumps", side_effect=mutate_between_check_and_encode):
            digest = compute_integrity_ref(descriptor)

        expected = original_dumps(
            {"nested": {"value": "after"}}, ensure_ascii=False,
            sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
        stale_view = original_dumps(
            {"nested": {"value": "before"}}, ensure_ascii=False,
            sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
        self.assertEqual(digest, "sha256:" + hashlib.sha256(expected).hexdigest())
        self.assertNotEqual(digest, "sha256:" + hashlib.sha256(stale_view).hexdigest())


if __name__ == "__main__":
    unittest.main(verbosity=2)
