"""F23 exact-source behavior audit for official Cognitive Port Increment 002."""
import json
import unittest
from pathlib import Path

import jsonschema
import cognitive_port as cp
from test_cognitive_port import equipment, method


class OfficialIntegrityReferenceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema_path = Path(__file__).with_name("cognitive_resource.schema.json")
        cls.schema = json.loads(schema_path.read_text(encoding="utf-8"))
        cls.validator = jsonschema.Draft202012Validator(cls.schema)

    def test_official_method_fixture_uses_non_sha256_nonempty_reference(self):
        descriptor = method()
        self.assertEqual(descriptor["integrity_ref"], "sha256:abc")
        validated = cp.validate_method_descriptor(descriptor)
        self.assertEqual(validated["integrity_ref"], "sha256:abc")
        self.validator.validate(descriptor)

    def test_official_schema_defines_integrity_ref_as_nonempty_string(self):
        method_schema = self.schema["$defs"]["MethodDescriptor"]
        self.assertEqual(
            method_schema["properties"]["integrity_ref"],
            {"$ref": "#/$defs/NonEmptyString"},
        )
        self.assertNotIn("IntegrityRef", self.schema["$defs"])

    def test_official_validator_does_not_compute_or_verify_content_digest(self):
        descriptor = method(integrity_ref="opaque-artifact-reference:fixture-001")
        validated = cp.validate_method_descriptor(descriptor)
        self.assertEqual(
            validated["integrity_ref"],
            "opaque-artifact-reference:fixture-001",
        )
        self.assertFalse(hasattr(cp, "compute_integrity_ref"))
        self.assertFalse(hasattr(cp, "canonical_sha256"))

    def test_equipment_descriptor_has_no_integrity_ref_field_in_current_contract(self):
        descriptor = equipment()
        self.assertNotIn("integrity_ref", descriptor)
        equipment_schema = self.schema["$defs"]["EquipmentDescriptor"]
        self.assertNotIn("integrity_ref", equipment_schema["properties"])
        self.assertEqual(cp.validate_equipment_descriptor(descriptor)["equipment_id"], "lean")


if __name__ == "__main__":
    unittest.main(verbosity=2)
