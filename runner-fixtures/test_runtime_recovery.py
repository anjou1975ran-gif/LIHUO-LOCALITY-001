"""Tests for RuntimeRecovery. All fixtures are synthetic and TEST_FIXTURE_ONLY."""
from contextlib import closing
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


def make_bundle(root, *, stopped=False, incomplete=False, effect_applied=False):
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
    if stopped:
        ledger.stop_task(WORK_ID, ACTOR, "fault-matrix STOP")
    if incomplete:
        ledger.admit("ambiguous-external-op", digest({"request": "ambiguous"}),
                     digest({"contract": "ambiguous"}))
        if effect_applied:
            # Fault injection: the adapter-side effect happened after ADMITTED,
            # but the process died before appending FINISHED.
            (root / "effect-marker.txt").write_text("effect-applied-before-crash", encoding="utf-8")
    with closing(sqlite3.connect(root / "ledger.sqlite3")) as db:
        db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        rows = db.execute("SELECT event_hash FROM events ORDER BY seq").fetchall()
    tail, count = rows[-1][0], len(rows)
    captured = "2026-12-25T16:00:00+08:00"
    payload = {"tasks": [{
        "id": WORK_ID, "state": "STOPPED" if stopped else "ACTIVE", "effect": "NONE",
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

    def rewrite_manifest_after_fixture_mutation(self):
        manifest = json.loads((self.root / "manifest.json").read_text())
        manifest = {name: hashlib.sha256((self.root / name).read_bytes()).hexdigest()
                    for name in manifest}
        (self.root / "manifest.json").write_text(json.dumps(manifest, sort_keys=True))
        self.pins["expected_manifest_digest"] = digest(manifest)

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

    def test_interrupted_commit_missing_manifest_fails_closed(self):
        (self.root / "manifest.json").unlink()
        with self.assertRaisesRegex(RuntimeRecoveryError, "MANIFEST_UNREADABLE"):
            self.restore()

    def test_stale_work_index_checkpoint_reference_fails_closed(self):
        index = json.loads((self.root / "work_index.json").read_text())
        index["checkpoint_ref"]["checkpoint_id"] = "OLDER-CHECKPOINT-NOT-PRESENT"
        core = {k: v for k, v in index.items() if k != "entry_digest"}
        index["entry_digest"] = digest(core)
        (self.root / "work_index.json").write_text(json.dumps(index, sort_keys=True))
        self.rewrite_manifest_after_fixture_mutation()
        with self.assertRaisesRegex(RuntimeRecoveryError, "DANGLING_CHECKPOINT_REF"):
            self.restore()

    def test_receipt_ledger_tail_mismatch_fails_closed(self):
        old = json.loads((self.root / "receipt.json").read_text())
        checkpoint = json.loads((self.root / "checkpoint.json").read_text())
        with closing(sqlite3.connect(self.root / "ledger.sqlite3")) as db:
            count = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        receipt = create_receipt(
            receipt_id=old["receipt_id"],
            request_digest=self.pins["expected_request_digest"],
            contract_digest=self.pins["expected_contract_digest"],
            state="CONFIRMED",
            body={"checkpoint_id": checkpoint["checkpoint_id"],
                  "ledger_event_count": count, "ledger_tail_event_hash": "f" * 64},
            evidence_ref=old["evidence_ref"],
            confirmer_claim=old["confirmer_claim"],
        )
        (self.root / "receipt.json").write_text(json.dumps(receipt, sort_keys=True))
        self.pins["expected_receipt_digest"] = receipt["receipt_digest"]
        self.rewrite_manifest_after_fixture_mutation()
        with self.assertRaisesRegex(RuntimeRecoveryError, "RECEIPT_LEDGER_TAIL_MISMATCH"):
            self.restore()

    def test_stopped_task_is_recovered_as_stopped_not_resumable(self):
        self.temp.cleanup()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pins = make_bundle(self.root, stopped=True)
        result = self.restore()
        self.assertEqual(result["state"], "STOPPED")
        self.assertTrue(result["stopped"])
        self.assertFalse(result["dispatch"])
        self.assertFalse(result["auto_resume"])

    def test_admitted_without_finished_is_unknown_and_never_retried(self):
        self.temp.cleanup()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pins = make_bundle(self.root, incomplete=True)
        with self.assertRaisesRegex(RuntimeRecoveryError, "LEDGER_INCOMPLETE_OPERATION") as caught:
            self.restore()
        self.assertEqual(caught.exception.state, "UNKNOWN")
        self.assertFalse(caught.exception.dispatch)
        self.assertFalse(caught.exception.auto_resume)

    def test_effect_applied_before_crash_remains_unknown_and_not_redispatched(self):
        self.temp.cleanup()
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pins = make_bundle(self.root, incomplete=True, effect_applied=True)
        marker = self.root / "effect-marker.txt"
        self.assertTrue(marker.is_file())
        with self.assertRaisesRegex(RuntimeRecoveryError, "LEDGER_INCOMPLETE_OPERATION") as caught:
            self.restore()
        self.assertEqual(caught.exception.state, "UNKNOWN")
        self.assertFalse(caught.exception.dispatch)
        self.assertFalse(caught.exception.auto_resume)
        self.assertEqual(marker.read_text(encoding="utf-8"), "effect-applied-before-crash")

    def test_missing_trust_anchor_is_unknown_fail_closed(self):
        self.pins["expected_manifest_digest"] = ""
        with self.assertRaisesRegex(RuntimeRecoveryError, "TRUST_ANCHOR_REQUIRED"):
            self.restore()

    def test_ledger_tamper_fails_hash_chain(self):
        with closing(sqlite3.connect(self.root / "ledger.sqlite3")) as db:
            db.execute("UPDATE events SET payload='{}' WHERE request_id='seed-event'")
            db.commit()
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
