"""F16 audit of decimal-token identity versus Frozen Source binary64 semantics."""
import hashlib
import json
import unittest
from decimal import Decimal

from e8_bounded_canonicalization import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


class DecimalSemanticsAuditTests(unittest.TestCase):
    def test_exact_decimal_distinctions_can_collapse_to_one_binary64_digest(self):
        pairs = [
            ("1.0", "1.0000000000000001"),
            ("0.1", "0.10000000000000001"),
            ("9007199254740992.0", "9007199254740993.0"),
            ("1e-324", "0.0"),
            ("1e-999", "0.0"),
            ("-1e-999", "-0.0"),
        ]
        manifest = []
        aggregate = hashlib.sha256()

        for left, right in pairs:
            left_decimal = Decimal(left)
            right_decimal = Decimal(right)
            left_float = float(left)
            right_float = float(right)
            left_raw = ('{"number":' + left + "}").encode("ascii")
            right_raw = ('{"number":' + right + "}").encode("ascii")
            left_digest = bc.canonical_sha256(
                left_raw, omit_integrity_ref=False
            )
            right_digest = bc.canonical_sha256(
                right_raw, omit_integrity_ref=False
            )

            with self.subTest(left=left, right=right):
                self.assertNotEqual(left_decimal, right_decimal)
                self.assertEqual(left_float, right_float)
                self.assertEqual(left_digest, right_digest)
                self.assertEqual(
                    left_digest,
                    compute_integrity_ref({"number": left_float}),
                )

            manifest.append({
                "left_token": left,
                "right_token": right,
                "decimal_values_differ": left_decimal != right_decimal,
                "binary64_equal": left_float == right_float,
                "canonical_digest_equal": left_digest == right_digest,
                "binary64_value_repr": repr(left_float),
                "digest": left_digest,
            })
            aggregate.update(left_digest.encode("ascii"))

        print("F16_DECIMAL_COLLISION_MANIFEST", manifest)
        print("F16_COLLISION_AGGREGATE", aggregate.hexdigest())

    def test_integer_tokens_preserve_exact_integer_identity(self):
        left = b'{"number":9007199254740992}'
        right = b'{"number":9007199254740993}'
        left_value = json.loads(left)["number"]
        right_value = json.loads(right)["number"]
        self.assertIs(type(left_value), int)
        self.assertIs(type(right_value), int)
        self.assertNotEqual(left_value, right_value)
        self.assertNotEqual(
            bc.canonical_sha256(left, omit_integrity_ref=False),
            bc.canonical_sha256(right, omit_integrity_ref=False),
        )

    def test_integer_and_float_token_types_remain_distinct(self):
        integer_digest = bc.canonical_sha256(
            b'{"number":1}', omit_integrity_ref=False
        )
        float_digest = bc.canonical_sha256(
            b'{"number":1.0}', omit_integrity_ref=False
        )
        self.assertNotEqual(integer_digest, float_digest)
        self.assertEqual(integer_digest, compute_integrity_ref({"number": 1}))
        self.assertEqual(float_digest, compute_integrity_ref({"number": 1.0}))

    def test_adjacent_binary64_values_remain_distinct(self):
        left = b'{"number":1.0}'
        right = b'{"number":1.0000000000000002}'
        self.assertNotEqual(
            bc.canonical_sha256(left, omit_integrity_ref=False),
            bc.canonical_sha256(right, omit_integrity_ref=False),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
