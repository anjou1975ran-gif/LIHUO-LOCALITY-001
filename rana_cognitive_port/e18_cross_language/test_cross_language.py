"""F18 probes cross-language canonicalization compatibility with ECMAScript/JCS rules.

The Node helper is a narrow comparison oracle for JSON primitives, arrays,
and UTF-16 property ordering. It is not claimed to be a complete JCS validator.
"""
import hashlib
import json
import shutil
import subprocess
import unittest

from e8_bounded_canonicalization import bounded_canonicalization as bc


_NODE_CANONICALIZER = r"""
const fs = require("fs");
const value = JSON.parse(fs.readFileSync(0, "utf8"));
function canonical(item) {
  if (item === null || typeof item !== "object") return JSON.stringify(item);
  if (Array.isArray(item)) return "[" + item.map(canonical).join(",") + "]";
  const keys = Object.keys(item).sort();
  return "{" + keys.map(key => JSON.stringify(key) + ":" + canonical(item[key])).join(",") + "}";
}
process.stdout.write(canonical(value));
"""


def _node_canonicalize(raw):
    if not shutil.which("node"):
        raise AssertionError("Node.js is required for the cross-language reference test")
    result = subprocess.run(
        ["node", "-e", _NODE_CANONICALIZER],
        input=raw,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return result.stdout.decode("utf-8")


def _sha256(payload):
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


class CrossLanguageCanonicalizationTests(unittest.TestCase):
    def test_ecmascript_numeric_serialization_differs_from_python_json(self):
        raw = (
            b'{"numbers":[1e-7,1e-6,1e-5,1e-4,1e20,1e21,1e22,1e30,'
            b'1e-27,333333333.33333329,4.50,2e-3,'
            b'0.000000000000000000000000001,-0.0,9007199254740993]}'
        )
        python_value = json.loads(raw)
        python_canonical = json.dumps(
            python_value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        node_canonical = _node_canonicalize(raw)
        python_digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
        node_digest = _sha256(node_canonical)

        self.assertNotEqual(python_canonical, node_canonical)
        self.assertNotEqual(python_digest, node_digest)
        self.assertIn("1e-07", python_canonical)
        self.assertIn("1e-7", node_canonical)
        self.assertIn("9007199254740993", python_canonical)
        self.assertIn("9007199254740992", node_canonical)

        print("F18_NUMERIC_INTEROP", {
            "python_canonical": python_canonical,
            "ecmascript_canonical": node_canonical,
            "python_digest": python_digest,
            "ecmascript_digest": node_digest,
            "node_version": subprocess.run(
                ["node", "--version"], capture_output=True, text=True, check=True
            ).stdout.strip(),
        })

    def test_python_codepoint_key_order_differs_from_ecmascript_utf16_order(self):
        raw = '{"\\uE000":1,"\\uD800\\uDC00":2}'.encode("ascii")
        python_value = json.loads(raw)
        python_canonical = json.dumps(
            python_value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        node_canonical = _node_canonicalize(raw)
        python_digest = bc.canonical_sha256(raw, omit_integrity_ref=False)
        node_digest = _sha256(node_canonical)

        self.assertNotEqual(python_canonical, node_canonical)
        self.assertNotEqual(python_digest, node_digest)
        self.assertLess("\uE000", "\U00010000")
        self.assertLess("\U00010000", "\uE000", "Python ordering assertion is code-point based")
        self.assertTrue(python_canonical.index("\uE000") < python_canonical.index("\U00010000"))
        self.assertTrue(node_canonical.index("\U00010000") < node_canonical.index("\uE000"))

        print("F18_KEY_ORDER_INTEROP", {
            "python_canonical": python_canonical,
            "ecmascript_canonical": node_canonical,
            "python_digest": python_digest,
            "ecmascript_digest": node_digest,
        })

    def test_rfc8785_sample_number_vector_has_expected_ecmascript_serialization(self):
        raw = (
            b'{"numbers":[333333333.33333329,1E30,4.50,2e-3,'
            b'0.000000000000000000000000001]}'
        )
        node_canonical = _node_canonicalize(raw)
        expected = (
            '{"numbers":[333333333.3333333,1e+30,4.5,0.002,1e-27]}'
        )
        self.assertEqual(node_canonical, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
