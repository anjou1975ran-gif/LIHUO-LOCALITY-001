import json
import sys
import unittest
from unittest.mock import patch

from . import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


class BoundedCanonicalizationTests(unittest.TestCase):
    def test_known_canonical_vector_is_stable(self):
        self.assertEqual(
            bc.canonical_sha256('{"b":"中","a":1}'.encode("utf-8"), omit_integrity_ref=False),
            "sha256:2831299868169bc527f55f88ebbdcd8b785d78d9e7dc64e6887dfbd2825dd247",
        )

    def test_matches_frozen_source_for_ordinary_json_descriptor(self):
        descriptor = {
            "method_id": "math.formal",
            "version": "1.0.0",
            "title": "Formal reasoning",
            "nested": {"z": [1, True, None, -2.5], "a": "中文 / newline\n"},
            "integrity_ref": "excluded-from-digest",
        }
        raw = json.dumps(descriptor, ensure_ascii=False).encode("utf-8")
        self.assertEqual(
            bc.canonical_sha256(raw),
            compute_integrity_ref(descriptor),
        )

    def test_requires_exact_immutable_bytes(self):
        with self.assertRaisesRegex(bc.CanonicalizationError, "INPUT_MUST_BE_IMMUTABLE_BYTES"):
            bc.canonical_sha256(bytearray(b'{"a":1}'))
        with self.assertRaisesRegex(bc.CanonicalizationError, "INPUT_MUST_BE_IMMUTABLE_BYTES"):
            bc.canonical_sha256(memoryview(b'{"a":1}'))

    def test_preflight_rejects_f06_node_amplification_before_json_loads(self):
        count = 100_000
        raw = b"[" + (b"{}, " * (count - 1)) + b"{}]"
        with patch.object(bc.json, "loads", side_effect=AssertionError("parser must not run")):
            with self.assertRaisesRegex(bc.CanonicalizationError, "NODE_BUDGET_EXCEEDED"):
                bc.canonical_sha256(raw)

    def test_integer_digit_limit_is_product_owned_not_interpreter_owned(self):
        original = sys.get_int_max_str_digits()
        try:
            sys.set_int_max_str_digits(640)
            raw = b'{"n":' + (b"9" * 1_000) + b"}"
            digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
            self.assertTrue(digest.startswith("sha256:"))
            too_large = b'{"n":' + (b"9" * (bc.MAX_INTEGER_DIGITS + 1)) + b"}"
            with self.assertRaisesRegex(bc.CanonicalizationError, "INTEGER_DIGIT_LIMIT"):
                bc.canonical_sha256(too_large, omit_integrity_ref=False)
        finally:
            sys.set_int_max_str_digits(original)

    def test_control_character_escape_expansion_is_streamed_in_bounded_chunks(self):
        count = 200_000
        raw = b'{"payload":"' + (b"\\u0000" * count) + b'"}'
        expected = compute_integrity_ref({"payload": "\x00" * count})
        original_write = bc._HashWriter.write
        max_chunk = [0]

        def observe_write(writer, chunk):
            max_chunk[0] = max(max_chunk[0], len(chunk))
            return original_write(writer, chunk)

        with patch.object(bc._HashWriter, "write", observe_write):
            digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
        self.assertEqual(digest, expected)
        self.assertLessEqual(max_chunk[0], 12_288)

    def test_canonical_output_byte_budget_is_enforced_incrementally(self):
        original = bc.MAX_CANONICAL_BYTES
        try:
            bc.MAX_CANONICAL_BYTES = 16
            with self.assertRaisesRegex(
                bc.CanonicalizationError, "CANONICAL_BYTE_BUDGET_EXCEEDED"
            ):
                bc.canonical_sha256(b'{"a":"a moderately long value"}', omit_integrity_ref=False)
        finally:
            bc.MAX_CANONICAL_BYTES = original

    def test_rejects_duplicate_object_keys(self):
        with self.assertRaisesRegex(bc.CanonicalizationError, "DUPLICATE_OBJECT_KEY"):
            bc.canonical_sha256(b'{"a":1,"a":2}')

    def test_rejects_nonfinite_float(self):
        with self.assertRaisesRegex(bc.CanonicalizationError, "NONFINITE_FLOAT"):
            bc.canonical_sha256(b'{"n":1e999}')

    def test_rejects_unpaired_surrogate(self):
        with self.assertRaisesRegex(bc.CanonicalizationError, "JSON_UNPAIRED_SURROGATE"):
            bc.canonical_sha256(b'{"s":"\\ud800"}')

    def test_rejects_invalid_utf8(self):
        with self.assertRaisesRegex(bc.CanonicalizationError, "INPUT_NOT_UTF8"):
            bc.canonical_sha256(b'{"s":"\xff"}')

    def test_rejects_depth_budget_before_materialization(self):
        raw = (b"[" * (bc.MAX_JSON_DEPTH + 2)) + b"0" + (b"]" * (bc.MAX_JSON_DEPTH + 2))
        with patch.object(bc.json, "loads", side_effect=AssertionError("parser must not run")):
            with self.assertRaisesRegex(bc.CanonicalizationError, "DEPTH_BUDGET_EXCEEDED"):
                bc.canonical_sha256(raw)

    def test_rejects_input_byte_budget(self):
        raw = b" " * (bc.MAX_INPUT_BYTES + 1) + b"null"
        with self.assertRaisesRegex(bc.CanonicalizationError, "INPUT_BYTE_BUDGET_EXCEEDED"):
            bc.canonical_sha256(raw)

    def test_rejects_aggregate_string_budget(self):
        raw = b'{"x":"' + (b"a" * bc.MAX_STRING_CHARS) + b'"}'
        with self.assertRaisesRegex(bc.CanonicalizationError, "STRING_BUDGET_EXCEEDED"):
            bc.canonical_sha256(raw)


if __name__ == "__main__":
    unittest.main(verbosity=2)
