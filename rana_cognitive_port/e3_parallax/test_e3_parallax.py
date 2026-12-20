"""PARALLAX independent E3 tests for RANA Increment 018.

These tests import the frozen mirror module unchanged. The interleaving test
uses a deterministic serializer hook to model a concurrent mutation between
validation and serialization; it does not modify the production source.
"""
import hashlib
import unittest
from unittest.mock import patch

import cognitive_port as cp


class ParallaxIncrement018E3(unittest.TestCase):
    def setUp(self):
        self.original_limit = cp.MAX_CANONICAL_JSON_STRING_CHARS

    def tearDown(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = self.original_limit

    def test_unicode_codepoint_boundary_is_inclusive(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 3
        self.assertTrue(cp.compute_integrity_ref({"k": "💩💩"}).startswith("sha256:"))

    def test_control_character_json_escaping_expands_beyond_four_bytes_per_codepoint(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 100
        value = {"k": "\x00" * 99}
        original_sha256 = cp.hashlib.sha256
        captured = {}

        def capture(payload):
            captured["payload"] = payload
            return original_sha256(payload)

        with patch.object(cp.hashlib, "sha256", side_effect=capture):
            digest = cp.compute_integrity_ref(value)

        self.assertTrue(digest.startswith("sha256:"))
        self.assertGreater(len(captured["payload"]), 4 * 100)
        self.assertEqual(captured["payload"].count(b"\\\\u0000"), 99)

    def test_nested_mutation_between_validation_and_serialization_bypasses_budget(self):
        cp.MAX_CANONICAL_JSON_STRING_CHARS = 32
        nested = {"payload": "ok"}
        descriptor = {"nested": nested}
        original_dumps = cp.json.dumps

        def mutate_after_validation(obj, **kwargs):
            nested["payload"] = "X" * 10_000
            return original_dumps(obj, **kwargs)

        with patch.object(cp.json, "dumps", side_effect=mutate_after_validation):
            digest = cp.compute_integrity_ref(descriptor)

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

    def test_lone_surrogate_is_rejected_as_serialization_failure(self):
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"k": "\ud800"})

    def test_non_finite_float_is_rejected_by_json_encoder(self):
        with self.assertRaisesRegex(cp.PortError, "INTEGRITY_SERIALIZATION_FAILED"):
            cp.compute_integrity_ref({"k": float("nan")})


if __name__ == "__main__":
    unittest.main(verbosity=2)
