"""F14 Unicode and JSON string-representation equivalence tests."""
import hashlib
import json
import random
import unittest

from e8_bounded_canonicalization import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


def _raw_descriptor(value, *, ensure_ascii):
    return json.dumps(
        {"payload": value},
        ensure_ascii=ensure_ascii,
        separators=(",", ":"),
    ).encode("utf-8")


class UnicodeCanonicalizationTests(unittest.TestCase):
    def test_ascii_and_unicode_escape_encodings_have_identical_digest(self):
        rng = random.Random(0xF14)
        alphabet = [
            "A", "z", "0", "/", "\\", '"', "\x00", "\x01", "\x1f",
            "\n", "\r", "\t", "中", "理", "火", "é", "e\u0301",
            "\u2028", "\u2029", "😀", "🧪", "\U0001F9D1",
            "\U0001F4BB", "\U0001F9AF", "\U0001FAE0", "\U0001FFFF",
        ]
        digest_aggregate = hashlib.sha256()
        cases = 1_000
        for index in range(cases):
            value = "".join(
                rng.choice(alphabet) for _ in range(rng.randint(0, 120))
            )
            raw_literal = _raw_descriptor(value, ensure_ascii=False)
            raw_escaped = _raw_descriptor(value, ensure_ascii=True)
            digest_literal = bc.canonical_sha256(
                raw_literal, omit_integrity_ref=False
            )
            digest_escaped = bc.canonical_sha256(
                raw_escaped, omit_integrity_ref=False
            )
            baseline = compute_integrity_ref({"payload": value})
            with self.subTest(index=index):
                self.assertEqual(digest_literal, digest_escaped)
                self.assertEqual(digest_literal, baseline)
            digest_aggregate.update(digest_literal.encode("ascii"))

        print("F14_UNICODE_EQUIVALENCE", {
            "cases": cases,
            "aggregate_digest": digest_aggregate.hexdigest(),
            "seed": "0xF14",
        })

    def test_unicode_escape_chunk_boundaries_match_frozen_source(self):
        alphabet = ["a", "中", "😀", "e\u0301", "\u2028", "\x00", "\n"]
        for length in (2047, 2048, 2049, 4095, 4096, 4097):
            value = "".join(alphabet[index % len(alphabet)] for index in range(length))
            literal = _raw_descriptor(value, ensure_ascii=False)
            escaped = _raw_descriptor(value, ensure_ascii=True)
            expected = compute_integrity_ref({"payload": value})
            with self.subTest(length=length, encoding="literal"):
                self.assertEqual(
                    bc.canonical_sha256(literal, omit_integrity_ref=False),
                    expected,
                )
            with self.subTest(length=length, encoding="escaped"):
                self.assertEqual(
                    bc.canonical_sha256(escaped, omit_integrity_ref=False),
                    expected,
                )

    def test_escaped_and_literal_duplicate_keys_are_detected_after_decoding(self):
        raw = '{"é":1,"\\u00e9":2}'.encode("utf-8")
        with self.assertRaisesRegex(
            bc.CanonicalizationError, "DUPLICATE_OBJECT_KEY"
        ):
            bc.canonical_sha256(raw, omit_integrity_ref=False)

    def test_unicode_normalization_is_not_silently_applied(self):
        composed = "é"
        decomposed = "e\u0301"
        self.assertNotEqual(composed, decomposed)
        raw = _raw_descriptor([composed, decomposed], ensure_ascii=False)
        digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
        self.assertEqual(
            digest,
            compute_integrity_ref({"payload": [composed, decomposed]}),
        )
        self.assertNotEqual(
            bc.canonical_sha256(
                _raw_descriptor([composed], ensure_ascii=False),
                omit_integrity_ref=False,
            ),
            bc.canonical_sha256(
                _raw_descriptor([decomposed], ensure_ascii=False),
                omit_integrity_ref=False,
            ),
        )

    def test_unicode_object_key_sort_order_is_representation_independent(self):
        value = {
            "😀": 1,
            "中": 2,
            "e\u0301": 3,
            "é": 4,
            "\u2028": 5,
            "a": 6,
        }
        raw_literal = _raw_descriptor(value, ensure_ascii=False)
        raw_escaped = _raw_descriptor(value, ensure_ascii=True)
        expected = compute_integrity_ref({"payload": value})
        self.assertEqual(
            bc.canonical_sha256(raw_literal, omit_integrity_ref=False),
            expected,
        )
        self.assertEqual(
            bc.canonical_sha256(raw_escaped, omit_integrity_ref=False),
            expected,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
