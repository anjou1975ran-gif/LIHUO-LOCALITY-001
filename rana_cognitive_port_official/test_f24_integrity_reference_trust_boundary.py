"""F24 audit of the official prototype's integrity and trust-reference boundaries."""
import json
import unittest
from pathlib import Path

import jsonschema
import cognitive_port as cp
from test_cognitive_port import method


class IntegrityReferenceTrustBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = Path(__file__).with_name("cognitive_resource.schema.json")
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        cls.validator = jsonschema.Draft202012Validator(cls.schema)

    def test_opaque_nonempty_reference_is_accepted_without_type_discrimination(self):
        descriptor = method(integrity_ref="opaque-artifact-reference:unresolved-001")
        validated = cp.validate_method_descriptor(descriptor)
        self.assertEqual(validated["integrity_ref"], "opaque-artifact-reference:unresolved-001")
        self.validator.validate(descriptor)

    def test_digest_looking_string_is_not_checked_against_resource_content(self):
        descriptor = method(integrity_ref="sha256:" + ("0" * 64))
        validated = cp.validate_method_descriptor(descriptor)
        self.assertEqual(validated["integrity_ref"], descriptor["integrity_ref"])
        # No content digest function exists in this official source module.
        self.assertFalse(hasattr(cp, "compute_integrity_ref"))
        self.assertFalse(hasattr(cp, "verify_integrity_ref"))

    def test_arbitrary_unresolvable_artifact_reference_is_accepted(self):
        descriptor = method(integrity_ref="artifact://unknown-registry/not-found")
        validated = cp.validate_method_descriptor(descriptor)
        self.assertEqual(validated["integrity_ref"], "artifact://unknown-registry/not-found")
        # Validation is syntax/presence checking; no registry resolver is exposed.
        self.assertFalse(hasattr(cp, "resolve_artifact_ref"))
        self.assertFalse(hasattr(cp, "verify_artifact_trust"))

    def test_reviewer_and_evidence_refs_are_presence_checks_not_resolution(self):
        result = cp.transition_cultivation(
            "VALIDATION_PENDING",
            "VALIDATED_WITHIN_SCOPE",
            evidence_refs=["evidence://not-resolved"],
            reviewer_ref="actor://unknown-reviewer",
        )
        self.assertEqual(result, "VALIDATED_WITHIN_SCOPE")

    def test_prototype_sharing_flag_is_not_a_trusted_grant_boundary(self):
        result = cp.transition_cultivation(
            "VALIDATED_WITHIN_SCOPE",
            "SHAREABLE_WITH_AUTHORIZATION",
            evidence_refs=["evidence://not-resolved"],
            reviewer_ref="actor://unknown-reviewer",
            sharing_authorized=True,
        )
        self.assertEqual(result, "SHAREABLE_WITH_AUTHORIZATION")

    def test_empty_integrity_reference_is_rejected(self):
        descriptor = method(integrity_ref="")
        with self.assertRaises(cp.PortError):
            cp.validate_method_descriptor(descriptor)


if __name__ == "__main__":
    unittest.main(verbosity=2)
