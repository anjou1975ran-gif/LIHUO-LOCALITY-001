"""F17 checks whether RANA schema permits the audited float semantics."""
import json
import unittest
from pathlib import Path

import jsonschema

from e8_bounded_canonicalization import bounded_canonicalization as bc
from cognitive_port import compute_integrity_ref


def _valid_method_descriptor():
    return {
        "method_id": "f17.numeric-semantics",
        "version": "0.1.0",
        "title": "Numeric semantics fixture",
        "summary": "Schema impact audit fixture.",
        "method_kind": "RESEARCH_FIXTURE",
        "problem_classes": [],
        "intended_outcomes": [],
        "required_inputs": {},
        "procedure_contract": {},
        "output_contract": {},
        "preconditions": {},
        "applicability": {"threshold": 1.0},
        "known_limits": [],
        "failure_modes": [],
        "counterexamples": [],
        "equipment_dependencies": [],
        "model_compatibility": [],
        "provenance": {
            "source_actor_refs": ["fixture:source"],
            "contributor_refs": [],
            "source_experience_refs": [],
            "creation_method": "F17 test fixture",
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


class SchemaNumericSemanticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = Path(__file__).resolve().parents[1] / "cognitive_resource.schema.json"
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        cls.validator = jsonschema.Draft202012Validator(cls.schema)

    def test_schema_accepts_distinct_decimal_tokens_that_share_binary64(self):
        descriptor = _valid_method_descriptor()
        descriptor["integrity_ref"] = compute_integrity_ref(descriptor)
        encoded = json.dumps(
            descriptor, ensure_ascii=False, separators=(",", ":")
        )
        token_a = '"threshold":1.0'
        token_b = '"threshold":1.0000000000000001'
        self.assertIn(token_a, encoded)
        raw_a = encoded.encode("utf-8")
        raw_b = encoded.replace(token_a, token_b).encode("utf-8")
        parsed_a = json.loads(raw_a)
        parsed_b = json.loads(raw_b)

        self.assertNotEqual(raw_a, raw_b)
        self.assertEqual(parsed_a, parsed_b)
        self.validator.validate(parsed_a)
        self.validator.validate(parsed_b)

        digest_a = bc.canonical_sha256(raw_a)
        digest_b = bc.canonical_sha256(raw_b)
        self.assertEqual(digest_a, digest_b)
        self.assertEqual(digest_a, compute_integrity_ref(parsed_a))
        self.assertEqual(digest_b, compute_integrity_ref(parsed_b))

        print("F17_SCHEMA_FLOAT_COLLISION", {
            "schema_id": self.schema["$id"],
            "field": "MethodDescriptor.applicability.threshold",
            "raw_json_bytes_differ": raw_a != raw_b,
            "schema_accepts_both": True,
            "parsed_python_objects_equal": parsed_a == parsed_b,
            "integrity_digest_equal": digest_a == digest_b,
            "digest": digest_a,
        })

    def test_method_descriptor_nested_object_has_no_numeric_subschema(self):
        method_schema = self.schema["$defs"]["MethodDescriptor"]
        applicability = method_schema["properties"]["applicability"]
        self.assertEqual(applicability, {"type": "object"})
        self.assertNotIn("properties", applicability)
        self.assertNotIn("additionalProperties", applicability)

    def test_integer_only_grant_field_is_schema_constrained(self):
        grant_schema = self.schema["$defs"]["GrantSnapshot"]
        self.assertEqual(
            grant_schema["properties"]["expires_at_ms"]["type"], "integer"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
