"""F13 adversarial boundary and resource-exhaustion tests for F08.

These tests exercise the reference implementation only. They do not mutate or
integrate the Frozen Source.
"""
import hashlib
import time
import tracemalloc
import unittest
from unittest.mock import patch

from e8_bounded_canonicalization import bounded_canonicalization as bc


class AdversarialResourceTests(unittest.TestCase):
    def test_node_budget_exact_boundary_and_first_rejected_value(self):
        accepted_children = bc.MAX_JSON_NODES - 1
        accepted = (
            b"[" + (b"null," * (accepted_children - 1)) + b"null]"
        )
        digest = bc.canonical_sha256(accepted, omit_integrity_ref=False)
        self.assertTrue(digest.startswith("sha256:"))

        rejected_children = bc.MAX_JSON_NODES
        rejected = (
            b"[" + (b"null," * (rejected_children - 1)) + b"null]"
        )
        with patch.object(
            bc.json, "loads", side_effect=AssertionError("parser must not run")
        ):
            with self.assertRaisesRegex(
                bc.CanonicalizationError, "NODE_BUDGET_EXCEEDED"
            ):
                bc.canonical_sha256(rejected, omit_integrity_ref=False)

    def test_depth_budget_exact_boundary_and_first_rejected_level(self):
        accepted = (b"[" * bc.MAX_JSON_DEPTH) + b"0" + (b"]" * bc.MAX_JSON_DEPTH)
        self.assertTrue(
            bc.canonical_sha256(accepted, omit_integrity_ref=False).startswith("sha256:")
        )
        rejected = (
            (b"[" * (bc.MAX_JSON_DEPTH + 1))
            + b"0"
            + (b"]" * (bc.MAX_JSON_DEPTH + 1))
        )
        with patch.object(
            bc.json, "loads", side_effect=AssertionError("parser must not run")
        ):
            with self.assertRaisesRegex(
                bc.CanonicalizationError, "DEPTH_BUDGET_EXCEEDED"
            ):
                bc.canonical_sha256(rejected, omit_integrity_ref=False)

    def test_aggregate_string_budget_exact_boundary_and_first_rejected_char(self):
        # The key "x" consumes one decoded string character.
        exact_value_chars = bc.MAX_STRING_CHARS - 1
        accepted = b'{"x":"' + (b"a" * exact_value_chars) + b'"}'
        self.assertTrue(
            bc.canonical_sha256(accepted, omit_integrity_ref=False).startswith("sha256:")
        )

        rejected = b'{"x":"' + (b"a" * (exact_value_chars + 1)) + b'"}'
        with patch.object(
            bc.json, "loads", side_effect=AssertionError("parser must not run")
        ):
            with self.assertRaisesRegex(
                bc.CanonicalizationError, "STRING_BUDGET_EXCEEDED"
            ):
                bc.canonical_sha256(rejected, omit_integrity_ref=False)

    def test_integer_digit_boundary_is_inclusive(self):
        accepted = b'{"n":' + (b"9" * bc.MAX_INTEGER_DIGITS) + b"}"
        self.assertTrue(
            bc.canonical_sha256(accepted, omit_integrity_ref=False).startswith("sha256:")
        )
        rejected = b'{"n":' + (b"9" * (bc.MAX_INTEGER_DIGITS + 1)) + b"}"
        with self.assertRaisesRegex(
            bc.CanonicalizationError, "INTEGER_DIGIT_LIMIT"
        ):
            bc.canonical_sha256(rejected, omit_integrity_ref=False)

    def test_float_token_boundary_is_inclusive(self):
        # 1 + dot + 126 fractional digits = 128 token characters.
        accepted_token = "1." + ("1" * (bc.MAX_FLOAT_TOKEN_CHARS - 2))
        accepted = ('{"n":' + accepted_token + "}").encode("ascii")
        self.assertTrue(
            bc.canonical_sha256(accepted, omit_integrity_ref=False).startswith("sha256:")
        )

        rejected_token = "1." + ("1" * (bc.MAX_FLOAT_TOKEN_CHARS - 1))
        rejected = ('{"n":' + rejected_token + "}").encode("ascii")
        with self.assertRaisesRegex(
            bc.CanonicalizationError, "FLOAT_TOKEN_LIMIT"
        ):
            bc.canonical_sha256(rejected, omit_integrity_ref=False)

    def test_canonical_output_byte_limit_exact_boundary(self):
        raw = b'{"a":1}'
        original = bc.MAX_CANONICAL_BYTES
        try:
            bc.MAX_CANONICAL_BYTES = len(raw)
            self.assertTrue(
                bc.canonical_sha256(raw, omit_integrity_ref=False).startswith("sha256:")
            )
            bc.MAX_CANONICAL_BYTES = len(raw) - 1
            with self.assertRaisesRegex(
                bc.CanonicalizationError, "CANONICAL_BYTE_BUDGET_EXCEEDED"
            ):
                bc.canonical_sha256(raw, omit_integrity_ref=False)
        finally:
            bc.MAX_CANONICAL_BYTES = original

    def test_duplicate_key_pair_amplification_is_rejected(self):
        pair_count = 40_000
        raw = (
            b"{"
            + (b'"same":0,' * (pair_count - 1))
            + b'"same":0}'
        )
        with self.assertRaisesRegex(
            bc.CanonicalizationError, "DUPLICATE_OBJECT_KEY"
        ):
            bc.canonical_sha256(raw, omit_integrity_ref=False)

    def test_escape_heavy_payload_within_input_budget_stays_bounded(self):
        # Every NUL is represented by six input bytes and six canonical bytes.
        count = min(
            333_000,
            (bc.MAX_INPUT_BYTES - 16) // 6,
            bc.MAX_STRING_CHARS - len("payload"),
        )
        raw = b'{"payload":"' + (b"\\u0000" * count) + b'"}'
        self.assertLessEqual(len(raw), bc.MAX_INPUT_BYTES)
        self.assertTrue(
            bc.canonical_sha256(raw, omit_integrity_ref=False).startswith("sha256:")
        )

    def test_adversarial_unique_key_sorting_is_deterministic_and_measured(self):
        count = 30_000
        forward = {f"k{i:05d}": i for i in range(count)}
        reverse = dict(reversed(list(forward.items())))
        raw_forward = __import__("json").dumps(
            forward, separators=(",", ":")
        ).encode("utf-8")
        raw_reverse = __import__("json").dumps(
            reverse, separators=(",", ":")
        ).encode("utf-8")

        tracemalloc.start()
        started = time.perf_counter()
        try:
            digest_forward = bc.canonical_sha256(
                raw_forward, omit_integrity_ref=False
            )
            digest_reverse = bc.canonical_sha256(
                raw_reverse, omit_integrity_ref=False
            )
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        elapsed = time.perf_counter() - started

        self.assertEqual(digest_forward, digest_reverse)
        self.assertLess(peak, 96 * 1024 * 1024)
        print("F13_SORT_RESOURCE", {
            "object_pairs": count,
            "input_bytes": len(raw_forward),
            "tracemalloc_current_bytes": current,
            "tracemalloc_peak_bytes": peak,
            "two_pass_elapsed_seconds": round(elapsed, 4),
            "digest": digest_forward,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
