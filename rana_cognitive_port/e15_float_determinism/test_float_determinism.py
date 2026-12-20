"""F15 binary64 and numeric-token canonicalization differential tests."""
import hashlib
import json
import math
import random
import struct
import unittest

from e8_bounded_canonicalization import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


class FloatDeterminismTests(unittest.TestCase):
    def test_seeded_finite_binary64_corpus_matches_frozen_source(self):
        rng = random.Random(0xF15)
        aggregate = hashlib.sha256()
        accepted = 0
        while accepted < 2_000:
            bits = rng.getrandbits(64)
            value = struct.unpack(">d", struct.pack(">Q", bits))[0]
            if not math.isfinite(value):
                continue
            raw = json.dumps(
                {"number": value}, separators=(",", ":"), allow_nan=False
            ).encode("ascii")
            candidate = bc.canonical_sha256(raw, omit_integrity_ref=False)
            baseline = compute_integrity_ref({"number": value})
            with self.subTest(index=accepted, bits=f"{bits:016x}"):
                self.assertEqual(candidate, baseline)
            aggregate.update(candidate.encode("ascii"))
            accepted += 1

        print("F15_BINARY64_CORPUS", {
            "finite_values": accepted,
            "aggregate_digest": aggregate.hexdigest(),
            "seed": "0xF15",
        })

    def test_equivalent_decimal_tokens_canonicalize_to_same_binary64(self):
        groups = [
            ("1.0", "1.00", "10e-1", "1e0", "1.0E+00", "0.10e1"),
            ("-0.0", "-0.00", "-0e+1"),
            ("0.000001", "1e-6", "10e-7", "100e-8"),
            ("1000000000000000.0", "1e15", "10e14"),
            ("1e20", "10e19", "100e18", "1E+020"),
            ("5e-324", "50e-325", "500e-326"),
            ("2.2250738585072014e-308", "22250738585072014e-324"),
            ("1.7976931348623157e308", "17976931348623157e292"),
            ("1e-999", "0e-999"),
            ("-1e-999", "-0e-999"),
        ]
        for group_index, tokens in enumerate(groups):
            digests = []
            values = []
            for token in tokens:
                raw = ('{"number":' + token + "}").encode("ascii")
                parsed = json.loads(raw)
                value = parsed["number"]
                self.assertIs(type(value), float)
                self.assertTrue(math.isfinite(value))
                digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
                self.assertEqual(digest, compute_integrity_ref(parsed))
                digests.append(digest)
                values.append(value)
            with self.subTest(group=group_index):
                self.assertTrue(all(value == values[0] for value in values))
                self.assertTrue(all(digest == digests[0] for digest in digests))

    def test_signed_zero_is_preserved_not_normalized(self):
        positive = bc.canonical_sha256(b'{"number":0.0}', omit_integrity_ref=False)
        negative = bc.canonical_sha256(b'{"number":-0.0}', omit_integrity_ref=False)
        self.assertNotEqual(positive, negative)
        self.assertEqual(positive, compute_integrity_ref({"number": 0.0}))
        self.assertEqual(negative, compute_integrity_ref({"number": -0.0}))

    def test_overflow_and_nonstandard_nonfinite_values_are_rejected(self):
        for raw in (
            b'{"number":1e309}',
            b'{"number":-1e309}',
            b'{"number":NaN}',
            b'{"number":Infinity}',
            b'{"number":-Infinity}',
        ):
            with self.subTest(raw=raw):
                with self.assertRaises(bc.CanonicalizationError):
                    bc.canonical_sha256(raw, omit_integrity_ref=False)

    def test_float_token_length_boundary_and_underflow_semantics(self):
        accepted = b'{"number":1e-999}'
        self.assertEqual(
            bc.canonical_sha256(accepted, omit_integrity_ref=False),
            compute_integrity_ref({"number": 0.0}),
        )
        negative = b'{"number":-1e-999}'
        self.assertEqual(
            bc.canonical_sha256(negative, omit_integrity_ref=False),
            compute_integrity_ref({"number": -0.0}),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
