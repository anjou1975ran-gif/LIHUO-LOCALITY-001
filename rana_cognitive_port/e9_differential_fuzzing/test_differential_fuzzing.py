"""F09 deterministic differential fuzzing and bounded resource envelope tests."""
import hashlib
import json
import random
import time
import tracemalloc
import unittest

from e8_bounded_canonicalization import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


_RNG = random.Random(0xF09)
_STRING_ALPHABET = [
    "a", "Z", "0", " ", "\x00", "\x01", "\x1f", "\n", "\t",
    '"', "\\", "/", "中", "理火", "😀", "\u2028", "\u0301",
]


def _random_string():
    return "".join(_RNG.choice(_STRING_ALPHABET) for _ in range(_RNG.randint(0, 16)))


def _random_value(depth=0):
    if depth >= 5:
        kind = _RNG.choice(("null", "bool", "int", "float", "string"))
    else:
        kind = _RNG.choice(("null", "bool", "int", "float", "string", "list", "dict"))
    if kind == "null":
        return None
    if kind == "bool":
        return bool(_RNG.getrandbits(1))
    if kind == "int":
        return _RNG.randint(-(10 ** 40), 10 ** 40)
    if kind == "float":
        return _RNG.choice((0.0, -0.0, 1.25, -3.5, 1e-300, 1e300, _RNG.uniform(-1e200, 1e200)))
    if kind == "string":
        return _random_string()
    if kind == "list":
        return [_random_value(depth + 1) for _ in range(_RNG.randint(0, 4))]
    result = {}
    for index in range(_RNG.randint(0, 4)):
        result[f"k{index}-" + _random_string()] = _random_value(depth + 1)
    return result


class DifferentialFuzzTests(unittest.TestCase):
    def test_seeded_valid_json_matches_frozen_source(self):
        digests = []
        for _ in range(500):
            descriptor = {
                "fuzz_payload": _random_value(),
                "sequence": _RNG.randint(0, 1_000_000),
            }
            raw = json.dumps(descriptor, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            baseline = compute_integrity_ref(descriptor)
            candidate = bc.canonical_sha256(raw, omit_integrity_ref=False)
            self.assertEqual(candidate, baseline)
            digests.append(candidate.encode("ascii"))

        aggregate = hashlib.sha256(b"\n".join(digests)).hexdigest()
        print("F09_DIFFERENTIAL_DIGEST", aggregate, "cases=500")

    def test_malformed_json_mutation_corpus_is_rejected_by_both(self):
        mutants = [
            b'{"a":01}',
            b'{"a":1,}',
            b'["x",]',
            b'{"a":',
            b'{"a" 1}',
            b'{"a":"\\x"}',
            b'{"a":"\\u12xz"}',
            b'{"a":+1}',
            b'{"a":1.}',
            b'{"a":1e}',
            b'{"a":tru}',
            b'{"a":1} trailing',
            b'{"a":"line\nbreak"}',
        ]
        for raw in mutants:
            with self.subTest(raw=raw):
                with self.assertRaises((ValueError, json.JSONDecodeError)):
                    json.loads(raw)
                with self.assertRaises(bc.CanonicalizationError):
                    bc.canonical_sha256(raw, omit_integrity_ref=False)


    def test_rejects_python_nonstandard_constant_tokens(self):
        for raw in (b'{"a":NaN}', b'{"a":Infinity}', b'{"a":-Infinity}'):
            with self.subTest(raw=raw):
                json.loads(raw)  # CPython accepts these non-standard constants.
                with self.assertRaises(bc.CanonicalizationError):
                    bc.canonical_sha256(raw, omit_integrity_ref=False)

    def test_maximum_accepted_node_envelope_is_measured(self):
        count = bc.MAX_JSON_NODES - 1
        raw = b"[" + (b"{}, " * (count - 1)) + b"{}]"
        tracemalloc.start()
        started = time.perf_counter()
        try:
            digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
            current, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        elapsed = time.perf_counter() - started

        self.assertTrue(digest.startswith("sha256:"))
        self.assertLessEqual(len(raw), bc.MAX_INPUT_BYTES)
        self.assertLess(peak, 64 * 1024 * 1024)
        print("F09_RESOURCE_ENVELOPE", {
            "raw_input_bytes": len(raw),
            "value_nodes": count + 1,
            "tracemalloc_current_bytes": current,
            "tracemalloc_peak_bytes": peak,
            "elapsed_seconds": round(elapsed, 4),
            "canonical_digest": digest,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
