import pathlib
import shutil
import subprocess
import unittest

from contract_binding_prototype import canonical_digest


# The test invokes the independent Node.js vector runner from the Python suite; Unicode key markers use actual code points.
class JCSCandidateInteropVectorTests(unittest.TestCase):
    def test_node_reference_vectors_match_expected_jcs_candidate_outputs(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node.js unavailable; cross-runtime vector runner not installed")
        script = pathlib.Path(__file__).with_name("jcs_candidate_vectors.mjs")
        result = subprocess.run(
            [node, str(script)], capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("JCS_CANDIDATE_VECTORS_PASS=7", result.stdout)

    def test_existing_python_prototype_is_not_jcs_number_serialization(self):
        self.assertNotEqual(
            canonical_digest({"value": 1}),
            canonical_digest({"value": 1.0}),
        )

    def test_python_prototype_preserves_unicode_without_normalization(self):
        composed = {"guest": chr(0x00E9)}
        decomposed = {"guest": chr(0x0065) + chr(0x0301)}
        self.assertNotEqual(canonical_digest(composed), canonical_digest(decomposed))


if __name__ == "__main__":
    unittest.main()
