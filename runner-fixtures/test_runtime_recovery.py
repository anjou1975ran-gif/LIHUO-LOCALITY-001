"""Tests for RuntimeRecovery. All fixtures are synthetic and TEST_FIXTURE_ONLY."""
import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from beta1_contracts import (
    create_checkpoint, create_receipt, create_work_index_entry, digest,
)
from beta1_portable import export_portable_save
from ranace_runtime import (
    ActorProfile, FixtureGrantProvider, TaskCoordinator, EvidenceLedger,
    FileWorkspaceAdapter, TaskEnvelope,
)
from runtime_recovery import RuntimeRecovery, RuntimeRecoveryError


OWNER = "NODE-512"
ACTOR = "LH-N-512"
NAMESPACE = "LH-N-140/BETA1/WIP-001"
WORK_ID = "RECOVERY-API-TASK-001"


def make_bundle(root):
    profile = ActorProfile("writer-profile", ACTOR, "0.1.0", "writer-host")
    grants = FixtureGrantProvider([])
    ledger = EvidenceLedger(root / "ledger.sqlite3")
    runtime = TaskCoordinator(profile, grants, ledger,
        {"file.workspace": FileWorkspaceAdapter(root / "workspace")})
    task = TaskEnvelope(
        task_id=WORK_ID, requester_actor=ACTOR, owner_actor=ACTOR,
        goal="Synthetic task for RuntimeRecovery API",
        allowed_capabilities=("file.workspace/1.0.0/create",),
        constraints=("TEST_FIXTURE_ONLY",), unknowns=("Fresh grant required",),
        proposed_steps=(), created_at=1760000000,
    )
    created = runtime.create_task(task)
    ledger.admit("seed-event", digest({"request": "seed"}), digest({"contract": "seed"}))
    ledger.finish("seed-event", {"state": "CONFIRMED", "effect": "NONE"})
    with sqlite3.connect(root / "ledger.sqlite3") as db:
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        rows = db.execute("SELECT event_hash FROM events ORDER BY seq").fetchall()
    tail, count = rows[-1][0], len(rows)
    captured = "2026-12-25T16:00:00+08:00"
    payload = {"tasks": [{
        "id": WORK_ID, "state": "ACTIVE", "effect": "NONE",
        "task_digest": created["task_digest"],
    }], "constraints": ["TEST_FIXTURE_ONLY", "NO_AUTHORITY_CARRIED"]}
    cp = create_checkpoint(checkpoint_id="RECOVERY-API-CP-001",
        owner_id=OWNER, namespace=NAMESPACE, schema_version="0.1",
        captured_at=captured, payload=payload)
    portable = export_portable_save(cp, exported_at=captured)
    index = create_work_index_entry(entry_id="RECOVERY-API-INDEX-001",
        work_id=WORK_ID, owner_id=OWNER, namespace=NAMESPACE,
        checkpoint=cp, updated_at=captured)
    request_pin = digest({"request": "recovery-api-test"})
    contract_pin = digest({"contract": "recovery-api-test"})
    receipt = create_receipt(receipt_id="RECOVERY-API-RECEIPT-001",
        request_digest=request_pin, contract_digest=contract_pin,
        state="CONFIRMED",
        body={"checkpoint_id": cp["checkpoint_id"],
              "ledger_event_count": count, "ledger_tail_event_hash": tail},
        evidence_ref="fixture:recovery-api", confirmer_claim="TEST_FIXTURE_ONLY")
    objects = {"checkpoint.json": cp, "portable_save.json": portable,
        "work_index.json": index, "receipt.json": receipt}
    for name, obj in objects.items():
        (root / name).write_text(json.dumps(obj, sort_keys=True, ensure_ascii=False), encoding="utf-8")
    names = list(objects) + ["ledger.sqlite3"]
    manifest = {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in names}
    (root / "manifest.json").write_text(json.dumps(manifest, sort_keys=True), encoding="utf-8")
    pins = {"expected_owner": OWNER, "expected_actor_id": ACTOR,
        "expected_namespace": NAMESPACE, "expected_manifest_digest": digest(manifest),
        "expected_receipt_digest": receipt["receipt_digest"],
        "expected_request_digest": request_pin, "expected_contract_digest": contract_pin}
    return pins


class RuntimeRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pins = make_bundle(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def restore(self):
        return RuntimeRecovery.restore(self.root, **self.pins)

    def test_valid_bundle_recovers_quarantined_descriptor_without_authority(self):
        result = self.restore()
        self.assertEqual(result["state"], "RECOVERED_QUARANTINED")
        self.assertTrue(result["ledger_chain_valid"])
        self.assertTrue(result["work_index_resolved"])
        self.assertTrue(result["receipt_consumed"])
        self.assertEqual(result["portable_save_standing"], "QUARANTINED_REFERENCE")
        self.assertEqual(result["authority_status"], "NOT_CARRIED_RECHECK_REQUIRED")
        self.assertIsNone(result["grant"])
        self.assertFalse(result["host_verified"])
        self.assertFalse(result["dispatch"])
        self.assertFalse(result["auto_resume"])

    def test_manifest_requires_external_trust_pin(self):
        self.pins["expected_manifest_digest"] = "0" * 64
        with self.assertRaisesRegex(RuntimeRecoveryError, "MANIFEST_TRUST_PIN_MISMATCH"):
            self.restore()

    def test_file_tamper_is_detected_before_restore(self):
        with (self.root / "checkpoint.json").open("a", encoding="utf-8") as f:
            f.write(" ")
        with self.assertRaisesRegex(RuntimeRecoveryError, "PERSISTED_FILE_DIGEST_MISMATCH"):
            self.restore()

    def test_receipt_request_pin_mismatch_fails_closed(self):
        self.pins["expected_request_digest"] = "f" * 64
        with self.assertRaisesRegex(RuntimeRecoveryError, "CONTINUITY_CONTRACT_INVALID"):
            self.restore()

    def test_wrong_owner_fails_closed(self):
        self.pins["expected_owner"] = "NODE-501"
        with self.assertRaisesRegex(RuntimeRecoveryError, "CONTINUITY_CONTRACT_INVALID"):
            self.restore()

    def test_actor_owner_mismatch_fails_closed(self):
        self.pins["expected_actor_id"] = "LH-N-501"
        with self.assertRaisesRegex(RuntimeRecoveryError, "TASK_ACTOR_OWNER_MISMATCH"):
            self.restore()

    def test_ledger_tamper_fails_hash_chain(self):
        with sqlite3.connect(self.root / "ledger.sqlite3") as db:
            db.execute("UPDATE events SET payload='{}' WHERE request_id='seed-event'")
        # Update file manifest and external manifest pin to model an attacker
        # who can rewrite the manifest too; hash-chain integrity must still fail.
        manifest = json.loads((self.root / "manifest.json").read_text())
        manifest["ledger.sqlite3"] = hashlib.sha256((self.root / "ledger.sqlite3").read_bytes()).hexdigest()
        (self.root / "manifest.json").write_text(json.dumps(manifest, sort_keys=True))
        self.pins["expected_manifest_digest"] = digest(manifest)
        with self.assertRaisesRegex(RuntimeRecoveryError, "LEDGER_HASH_CHAIN_INVALID"):
            self.restore()


if __name__ == "__main__":
    unittest.main(verbosity=2)
