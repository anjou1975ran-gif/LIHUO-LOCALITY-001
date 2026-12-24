import copy
import unittest
from beta1_contracts import ContractError, create_checkpoint, digest
from beta1_seat import create_seat_manifest, validate_seat_manifest, import_seat_manifest
from beta1_portable import export_portable_save, inspect_portable_save

class SeatAndPortableContracts(unittest.TestCase):
    def setUp(self):
        self.checkpoint = create_checkpoint(
            checkpoint_id="cp-512-001", owner_id="NODE-512",
            namespace="LH-N-140/BETA1", schema_version="1",
            captured_at="2026-12-24T00:00:00Z",
            payload={"schema":1,"owner":"NODE-512","host":"EPHEMERAL",
                     "constraints":["NO-WORK","TEST_FIXTURE_ONLY"],
                     "sources":["#189","#202"],
                     "tasks":[{"id":"T1","state":"ACTIVE","effect":"NONE","next":"resume"}]},
        )

    def test_seat_manifest_is_scoped_and_carries_no_authority(self):
        m = create_seat_manifest(
            seat_id="LH-N-140", owner_id="NODE-512", namespace="LH-N-140/BETA1",
            profile_version="0.1", runtime_version="0.1.2-alpha1-candidate",
            equipment_refs=["EQ25-R1:L9","EQ25-R1:O9"],
            source_refs=["#189","#202"], constraints=["NO-WORK","TEST_FIXTURE_ONLY"],
            created_at="2026-12-24T00:00:00Z", host_mode="EPHEMERAL",
        )
        loaded = import_seat_manifest(m, expected_seat="LH-N-140", expected_owner="NODE-512")
        self.assertEqual(loaded["standing"], "QUARANTINED_REFERENCE")
        self.assertFalse(loaded["identity_authenticated"])
        self.assertFalse(loaded["host_verified"])
        self.assertIsNone(loaded["grant"])
        self.assertFalse(loaded["dispatch"])
        self.assertTrue(loaded["authority_recheck_required"])

    def test_seat_manifest_rejects_tamper_and_wrong_seat(self):
        m = create_seat_manifest(
            seat_id="LH-N-140", owner_id="NODE-512", namespace="LH-N-140/BETA1",
            profile_version="0.1", runtime_version="0.1.2-alpha1-candidate",
            equipment_refs=[], source_refs=["#202"], constraints=["NO-WORK"],
            created_at="now",
        )
        with self.assertRaises(ContractError):
            validate_seat_manifest(m, expected_seat="LH-N-020")
        bad = copy.deepcopy(m); bad["grants_included"] = True
        with self.assertRaises(ContractError):
            validate_seat_manifest(bad)

    def test_portable_save_roundtrip_is_quarantined(self):
        bundle = export_portable_save(self.checkpoint, exported_at="2026-12-24T00:00:00Z")
        loaded = inspect_portable_save(bundle, expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1")
        self.assertEqual(loaded["standing"], "QUARANTINED_REFERENCE")
        self.assertEqual(loaded["checkpoint"], self.checkpoint)
        self.assertEqual(loaded["authority"], "NOT_CARRIED")
        self.assertIsNone(loaded["grant"])
        self.assertFalse(loaded["host_verified"])
        self.assertFalse(loaded["dispatch"])
        self.assertTrue(loaded["authority_recheck_required"])

    def test_portable_save_rejects_tamper_and_scope_mismatch(self):
        bundle = export_portable_save(self.checkpoint, exported_at="now")
        bad = copy.deepcopy(bundle); bad["checkpoint"]["payload"]["owner"] = "NODE-020"
        with self.assertRaises(ContractError):
            inspect_portable_save(bad)
        with self.assertRaises(ContractError):
            inspect_portable_save(bundle, expected_owner="NODE-020")

    def test_portable_copy_preserves_checkpoint_identity_without_lineage(self):
        bundle = export_portable_save(self.checkpoint, exported_at="now")
        loaded = inspect_portable_save(bundle, expected_owner="NODE-512", expected_namespace="LH-N-140/BETA1")
        self.assertEqual(loaded["checkpoint"]["record_digest"], self.checkpoint["record_digest"])
        self.assertFalse(loaded["dispatch"])
        self.assertIsNone(loaded["grant"])

    def test_seat_manifest_rejects_rehashed_invalid_collection(self):
        m = create_seat_manifest(
            seat_id="LH-N-140", owner_id="NODE-512", namespace="LH-N-140/BETA1",
            profile_version="0.1", runtime_version="0.1.2-alpha1-candidate",
            equipment_refs=["EQ25-R1:L9"], source_refs=["#202"], constraints=["NO-WORK"],
            created_at="now",
        )
        bad = copy.deepcopy(m)
        bad["equipment_refs"] = ["EQ25-R1:L9", "EQ25-R1:L9"]
        core = {k:v for k,v in bad.items() if k != "manifest_digest"}
        bad["manifest_digest"] = digest(core)
        with self.assertRaises(ContractError):
            validate_seat_manifest(bad)

    def test_portable_save_rejects_rehashed_invalid_metadata(self):
        bundle = export_portable_save(self.checkpoint, exported_at="now")
        bad = copy.deepcopy(bundle)
        bad["source_manifest_digest"] = {"not": "a digest"}
        core = {k:v for k,v in bad.items() if k != "bundle_digest"}
        bad["bundle_digest"] = digest(core)
        with self.assertRaises(ContractError):
            inspect_portable_save(bad)

if __name__ == "__main__":
    unittest.main()
