"""F19 audit of canonicalization algorithm identification and schema evolution."""
import json
import unittest
from pathlib import Path

import jsonschema

from cognitive_port import compute_integrity_ref


def _descriptor():
    return {
        "method_id": "f19.canonicalization-contract",
        "version": "0.1.0",
        "title": "Canonicalization contract fixture",
        "summary": "Schema versioning audit fixture.",
        "method_kind": "RESEARCH_FIXTURE",
        "problem_classes": [],
        "intended_outcomes": [],
        "required_inputs": {},
        "procedure_contract": {},
        "output_contract": {},
        "preconditions": {},
        "applicability": {},
        "known_limits": [],
        "failure_modes": [],
        "counterexamples": [],
        "equipment_dependencies": [],
        "model_compatibility": [],
        "provenance": {
            "source_actor_refs": ["fixture:source"],
            "contributor_refs": [],
            "source_experience_refs": [],
            "creation_method": "F19 test fixture",
        },
        "validation_state": "CANDIDATE_DRAFT",
        "validation_evidence": {
            "evidence_refs": [],
            "reviewer_ref": None,
            "scope_ref": None,
            "decision_ref": None,
        },
        "access_policy_ref": "policy:fixture",
        "sharing_scope": "PROJECT_SCOPED",
        "integrity_ref": "sha256:" + ("0" * 64),
        "supersedes": [],
        "derived_from": [],
    }


class CanonicalizationVersioningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = Path(__file__).resolve().parents[1] / "cognitive_resource.schema.json"
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        cls.validator = jsonschema.Draft202012Validator(cls.schema)

    def test_integrity_ref_contains_hash_format_but_no_canonicalization_algorithm_id(self):
        integrity_schema = self.schema["$defs"]["IntegrityRef"]
        self.assertEqual(set(integrity_schema), {"type", "pattern"})
        self.assertEqual(integrity_schema["type"], "string")
        self.assertEqual(integrity_schema["pattern"], "^sha256:[0-9a-f]{64}$")

    def test_method_descriptor_cannot_add_algorithm_metadata_in_schema_v01(self):
        method_schema = self.schema["$defs"]["MethodDescriptor"]
        self.assertIs(method_schema["additionalProperties"], False)
        self.assertNotIn("canonicalization", method_schema["properties"])
        descriptor = _descriptor()
        self.validator.validate(descriptor)

        descriptor["canonicalization"] = "RANA-PYTHON-JSONDUMPS-V1"
        with self.assertRaises(jsonschema.ValidationError):
            self.validator.validate(descriptor)

    def test_resource_version_is_not_a_canonicalization_version(self):
        method_schema = self.schema["$defs"]["MethodDescriptor"]
        self.assertIn("version", method_schema["properties"])
        self.assertEqual(
            method_schema["properties"]["version"],
            {"$ref": "#/$defs/NonEmptyString"},
        )
        self.assertNotIn("canonicalization_version", method_schema["properties"])

    def test_hash_value_itself_does_not_attest_algorithm_identity(self):
        descriptor = _descriptor()
        digest = compute_integrity_ref(descriptor)
        descriptor["integrity_ref"] = digest
        self.validator.validate(descriptor)
        self.assertTrue(digest.startswith("sha256:"))

        # Schema validation checks only the digest's textual shape. The algorithm
        # identity is supplied by the implementation, not represented in V0.1.
        descriptor["integrity_ref"] = "sha256:" + ("f" * 64)
        self.validator.validate(descriptor)


if __name__ == "__main__":
    unittest.main(verbosity=2)
