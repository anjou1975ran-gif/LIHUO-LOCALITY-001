import json
import os
import ast
import unittest
from pathlib import Path

SOURCE = Path(os.environ.get("SOURCE_DIR", "source_mirror/理火工程部/RANA/A-NH-CLEAN"))
SCHEMA_PATH = SOURCE / "cognitive_resource.schema.json"
MODULE_PATH = SOURCE / "cognitive_port.py"

with SCHEMA_PATH.open(encoding="utf-8") as f:
    SCHEMA = json.load(f)

DEFS = SCHEMA["$defs"]

class ZeroContractConformance(unittest.TestCase):
    """Independent structural audit of official V0.1 against DI022/028/029."""

    def test_v01_schema_is_single_root_oneof(self):
        self.assertEqual(set(SCHEMA.keys()), {"$schema", "$id", "title", "description", "oneOf", "$defs"})
        self.assertEqual(
            [x["$ref"] for x in SCHEMA["oneOf"]],
            ["#/$defs/MethodDescriptor", "#/$defs/EquipmentDescriptor", "#/$defs/GrantSnapshot"],
        )

    def test_grant_snapshot_is_still_a_resource_schema_variant(self):
        self.assertIn({"$ref": "#/$defs/GrantSnapshot"}, SCHEMA["oneOf"])
        self.assertIn("GrantSnapshot", DEFS)

    def test_method_descriptor_embeds_validation_and_access_authority_claim_fields(self):
        props = DEFS["MethodDescriptor"]["properties"]
        for name in ("validation_state", "validation_evidence", "access_policy_ref", "sharing_scope"):
            self.assertIn(name, props)
        self.assertIn("validation_state", DEFS["MethodDescriptor"]["required"])

    def test_equipment_descriptor_embeds_access_and_live_availability_fields(self):
        props = DEFS["EquipmentDescriptor"]["properties"]
        self.assertIn("access_policy_ref", props)
        self.assertIn("availability", props)
        self.assertIn("availability", DEFS["EquipmentDescriptor"]["required"])

    def test_equipment_availability_allows_arbitrary_nested_properties(self):
        availability = DEFS["EquipmentDescriptor"]["properties"]["availability"]
        self.assertTrue(availability.get("additionalProperties", True))

    def test_method_nested_contract_objects_are_open_by_default(self):
        props = DEFS["MethodDescriptor"]["properties"]
        for name in ("required_inputs", "procedure_contract", "output_contract", "preconditions", "applicability"):
            self.assertNotIn("additionalProperties", props[name])

    def test_provenance_is_embedded_and_not_an_unverified_claim_type(self):
        self.assertIn("Provenance", DEFS)
        self.assertIn("provenance", DEFS["MethodDescriptor"]["properties"])
        self.assertNotIn("claim_status", DEFS["Provenance"]["properties"])
        self.assertNotIn("claimant_ref", DEFS["Provenance"]["properties"])

    def test_no_local_validation_result_schema(self):
        self.assertNotIn("LocalValidationResult", DEFS)
        self.assertNotIn("ValidationSubmission", DEFS)

    def test_no_descriptor_version_envelope_schema(self):
        self.assertNotIn("DescriptorVersionEnvelope", DEFS)
        self.assertNotIn("VersionEnvelope", DEFS)

    def test_no_private_evidence_manifest_schema(self):
        self.assertNotIn("PrivateEvidenceManifest", DEFS)
        self.assertNotIn("EvidenceManifest", DEFS)

    def test_no_migration_archive_or_report_schema(self):
        names = " ".join(DEFS.keys()).lower()
        self.assertNotIn("migration", names)
        self.assertNotIn("archive", names)
        self.assertNotIn("report", names)

    def test_method_descriptor_does_not_have_v02_resource_kind_or_schema_version(self):
        props = DEFS["MethodDescriptor"]["properties"]
        self.assertNotIn("resource_kind", props)
        self.assertNotIn("schema_version", props)
        self.assertNotIn("version_id", props)

    def test_equipment_descriptor_does_not_have_v02_resource_kind_or_schema_version(self):
        props = DEFS["EquipmentDescriptor"]["properties"]
        self.assertNotIn("resource_kind", props)
        self.assertNotIn("schema_version", props)
        self.assertNotIn("version_id", props)

    def test_v02_forbidden_method_authority_fields_are_not_rejected_as_a_named_policy(self):
        # V0.1 explicitly requires several fields that DI022 proposes removing from V0.2.
        required = set(DEFS["MethodDescriptor"]["required"])
        self.assertTrue({"validation_state", "validation_evidence", "access_policy_ref", "sharing_scope"}.issubset(required))

    def test_module_has_no_source_resolver_or_external_source_reader_entrypoint(self):
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        names = {node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        forbidden_entrypoints = {"resolve_source_ref", "read_source", "fetch_source", "dereference_source", "load_external_source"}
        self.assertTrue(names.isdisjoint(forbidden_entrypoints), names & forbidden_entrypoints)

    def test_module_declares_local_fixture_grant_evaluator_not_grant_authority(self):
        source = MODULE_PATH.read_text(encoding="utf-8")
        self.assertIn("NOT a grant authority", source)
        self.assertIn("explicit exact-context grant snapshot", source)

if __name__ == "__main__":
    unittest.main()
