"""F10 mutation-based differential check of F08 preflight vs strict JSON oracle."""
import hashlib
import json
import math
import random
import unittest

from e8_bounded_canonicalization import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


class _DuplicateKey(ValueError):
    pass


def _strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateKey(key)
        result[key] = value
    return result


def _strict_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite")
    return value


def _strict_constant(token):
    raise ValueError("non-standard constant")


def _contains_surrogate(value):
    if type(value) is str:
        return any(0xD800 <= ord(ch) <= 0xDFFF for ch in value)
    if type(value) is list:
        return any(_contains_surrogate(item) for item in value)
    if type(value) is dict:
        return any(
            _contains_surrogate(key) or _contains_surrogate(item)
            for key, item in value.items()
        )
    return False


def _oracle(raw):
    try:
        value = json.loads(
            raw,
            object_pairs_hook=_strict_pairs,
            parse_float=_strict_float,
            parse_constant=_strict_constant,
        )
        if _contains_surrogate(value):
            return False, None
        return True, value
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError, OverflowError):
        return False, None


class JsonGrammarDifferentialTests(unittest.TestCase):
    def test_two_thousand_single_byte_mutations_match_strict_oracle(self):
        rng = random.Random(0xF10)
        seeds = [
            b'{"alpha":"text","list":[0,1,-2,3.14,true,false,null],"obj":{"k":"v"}}',
            b'["a",{"b":"\\u0000","c":"\\ud83d\\ude00"},-0,1e-9]',
            b'{"":"empty-key","quote":"\\\"","slash":"\\\\/","space":"a b"}',
            b'{"unicode":"\\u4e2d\\u6587","raw":"emoji \\xf0\\x9f\\x98\\x80"}',
        ]
        alphabet = b'{}[],:"\\/0123456789.eE+-truefalsnul abc\n\r\t'
        accepted = 0
        rejected = 0
        aggregate = hashlib.sha256()

        for index in range(2_000):
            base = bytearray(rng.choice(seeds))
            for _ in range(1 + rng.randrange(2)):
                operation = rng.choice(("insert", "delete", "replace"))
                position = rng.randrange(len(base) + 1)
                if operation == "insert":
                    base[position:position] = bytes((rng.choice(alphabet),))
                elif operation == "delete" and base:
                    if position == len(base):
                        position -= 1
                    del base[position:position + 1]
                elif base:
                    if position == len(base):
                        position -= 1
                    base[position] = rng.choice(alphabet)
            raw = bytes(base)
            oracle_ok, oracle_value = _oracle(raw)

            try:
                candidate_digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
                candidate_ok = True
            except bc.CanonicalizationError:
                candidate_ok = False
                candidate_digest = None

            with self.subTest(index=index, raw=raw):
                self.assertEqual(
                    candidate_ok,
                    oracle_ok,
                    msg=f"preflight/parser acceptance mismatch for {raw!r}",
                )
                if oracle_ok:
                    oracle_payload = json.dumps(
                        oracle_value, ensure_ascii=False, sort_keys=True,
                        separators=(",", ":"), allow_nan=False,
                    ).encode("utf-8")
                    oracle_digest = "sha256:" + hashlib.sha256(oracle_payload).hexdigest()
                    self.assertEqual(
                        candidate_digest,
                        oracle_digest,
                        msg=f"digest mismatch for {raw!r}",
                    )
                    accepted += 1
                    aggregate.update(candidate_digest.encode("ascii"))
                else:
                    rejected += 1

        print("F10_GRAMMAR_MUTATION_METRICS", {
            "mutations": 2_000,
            "strict_oracle_accepted": accepted,
            "strict_oracle_rejected": rejected,
            "aggregate_accepted_digest": aggregate.hexdigest(),
            "seed": "0xF10",
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
