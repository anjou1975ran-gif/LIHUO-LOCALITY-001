"""EQP-COGNITION-1111-001 Increment 012: World Runtime durable boundary.

Exercises the actual 001 WorldRuntime, SQLiteLedgerStore and SAVE Compiler
with temporary, isolated SQLite files. Backup signatures are test-only HMAC.
No MAIN database, live 1111 SAVE, external KMS or production service is used.
"""
import hashlib
import hmac
import os
import tempfile
import unittest

from backup_auth import backup_scope
from save_compiler import CompileStatus, SaveRequest, SaveType, SourceEvidence, compile_save
from sqlite_ledger_store import SQLiteLedgerStore, StoreResult, StoreStatus
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class FixtureSigner:
    signer_id = "eqp-test-signer"
    key_id = "eqp-test-key"
    secret = b"isolated-test-only-secret"
    scopes = (backup_scope("shanghai"),)

    def sign(self, payload):
        return hmac.new(self.secret, payload, hashlib.sha256).digest()


class FixtureTrustStore:
    def verify(self, signer_id, key_id, scope, payload, signature):
        if signer_id != FixtureSigner.signer_id or key_id != FixtureSigner.key_id:
            return False, "UNKNOWN_KEY"
        if scope != backup_scope("shanghai"):
            return False, "SCOPE_MISMATCH"
        expected = hmac.new(FixtureSigner.secret, payload, hashlib.sha256).digest()
        if not hmac.compare_digest(expected, signature):
            return False, "INVALID_SIGNATURE"
        return True, "OK"


class WorldRuntimeBoundaryWalkthroughTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.tempdir.name, "shanghai.sqlite")
        self.world_id = "shanghai"
        self.initial = {"npc-host": {"current_action": "INTRODUCE_GUESTS"}}
        self.store = SQLiteLedgerStore(self.database_path)
        self.runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=self.store
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def transaction(self, *, tx_id="tx-wait", idem="idem-wait", expected=0, ops=None):
        return WorldTransaction(
            transaction_id=tx_id,
            idempotency_key=idem,
            world_id=self.world_id,
            actor_id="npc-host",
            expected_version=expected,
            operations=ops or ({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": "WAIT_FOR_GUEST",
            },),
            authority_verified=True,
            preconditions_met=True,
        )

    def test_durable_commit_persists_before_restart_recovery(self):
        result = self.runtime.commit(self.transaction())
        self.assertEqual(result.status, CommitStatus.COMMITTED)
        self.assertEqual(self.runtime.version, 1)
        self.assertEqual(self.runtime.state["npc-host"]["current_action"], "WAIT_FOR_GUEST")

        reopened = WorldRuntime(
            self.world_id, self.initial,
            ledger_store=SQLiteLedgerStore(self.database_path),
        )
        self.assertEqual(reopened.version, 1)
        self.assertEqual(reopened.state, self.runtime.state)
        self.assertEqual(len(reopened.events), 1)
        self.assertTrue(reopened.verify_ledger()[0])

    def test_idempotent_retry_after_restart_does_not_duplicate_events(self):
        first = self.runtime.commit(self.transaction())
        self.assertEqual(first.status, CommitStatus.COMMITTED)
        reopened = WorldRuntime(
            self.world_id, self.initial,
            ledger_store=SQLiteLedgerStore(self.database_path),
        )
        retry = reopened.commit(self.transaction())
        self.assertEqual(retry.status, CommitStatus.IDEMPOTENT_REPLAY)
        self.assertEqual(reopened.version, 1)
        self.assertEqual(len(reopened.events), 1)

    def test_stale_world_version_holds_without_memory_or_ledger_append(self):
        before_state = self.runtime.state
        result = self.runtime.commit(self.transaction(expected=9))
        self.assertEqual(result.status, CommitStatus.HOLD)
        self.assertEqual(self.runtime.version, 0)
        self.assertEqual(self.runtime.state, before_state)
        ok, projection, errors = self.store.verify_and_replay(self.world_id)
        self.assertTrue(ok)
        self.assertEqual(projection, self.initial)
        self.assertEqual(errors, ())

    def test_durable_append_rejection_never_publishes_memory_state(self):
        before_state, before_hash = self.runtime.state, self.runtime.state_hash
        self.store.append_batch = lambda *args, **kwargs: StoreResult(
            StoreStatus.REJECTED, 0, (), ("INJECTED_APPEND_REJECTION",)
        )
        result = self.runtime.commit(self.transaction())
        self.assertEqual(result.status, CommitStatus.REJECTED)
        self.assertEqual(self.runtime.version, 0)
        self.assertEqual(self.runtime.events, ())
        self.assertEqual(self.runtime.state, before_state)
        self.assertEqual(self.runtime.state_hash, before_hash)

    def test_invalid_batch_is_rejected_before_durable_append(self):
        operations = (
            {"entity_id": "npc-host", "attribute": "mood", "value": "curious"},
            {"entity_id": "npc-host", "attribute": "mood", "value": "calm"},
        )
        result = self.runtime.commit(self.transaction(ops=operations))
        self.assertEqual(result.status, CommitStatus.REJECTED)
        self.assertIn("DUPLICATE_ATTRIBUTE_IN_TRANSACTION", result.reasons)
        self.assertEqual(self.runtime.version, 0)
        ok, projection, errors = self.store.verify_and_replay(self.world_id)
        self.assertTrue(ok)
        self.assertEqual(projection, self.initial)
        self.assertEqual(errors, ())

    def test_signed_backup_restore_restarts_and_preserves_idempotency(self):
        committed = self.runtime.commit(self.transaction())
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        backup_path = os.path.join(self.tempdir.name, "shanghai.backup.sqlite")
        restore_path = os.path.join(self.tempdir.name, "shanghai.restored.sqlite")
        ok, manifest, reasons = self.store.create_backup(
            backup_path, self.world_id, signer=FixtureSigner()
        )
        self.assertTrue(ok)
        self.assertEqual(reasons, ())
        self.assertEqual(manifest["event_count"], 1)

        restored_store, errors = SQLiteLedgerStore.restore_backup(
            backup_path, restore_path, self.world_id,
            trust_store=FixtureTrustStore(), require_authenticated=True,
        )
        self.assertEqual(errors, ())
        self.assertIsNotNone(restored_store)
        recovered = WorldRuntime(
            self.world_id, self.initial, ledger_store=restored_store
        )
        self.assertEqual(recovered.version, 1)
        self.assertEqual(recovered.state["npc-host"]["current_action"], "WAIT_FOR_GUEST")
        replay = recovered.commit(self.transaction())
        self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
        self.assertEqual(recovered.version, 1)

    def test_signed_backup_cannot_restore_into_another_world(self):
        backup_path = os.path.join(self.tempdir.name, "shanghai.backup.sqlite")
        wrong_path = os.path.join(self.tempdir.name, "taipei.sqlite")
        ok, _, backup_reasons = self.store.create_backup(
            backup_path, self.world_id, signer=FixtureSigner()
        )
        self.assertTrue(ok, backup_reasons)
        restored, errors = SQLiteLedgerStore.restore_backup(
            backup_path, wrong_path, "taipei",
            trust_store=FixtureTrustStore(), require_authenticated=True,
        )
        self.assertIsNone(restored)
        self.assertIn("BACKUP_WORLD_MISMATCH", errors)
        self.assertFalse(os.path.exists(wrong_path))

    def test_backup_restore_refuses_existing_destination(self):
        backup_path = os.path.join(self.tempdir.name, "source.backup.sqlite")
        destination = os.path.join(self.tempdir.name, "already-exists.sqlite")
        ok, _, backup_reasons = self.store.create_backup(
            backup_path, self.world_id, signer=FixtureSigner()
        )
        self.assertTrue(ok, backup_reasons)
        with open(destination, "wb") as handle:
            handle.write(b"do-not-overwrite")
        restored, errors = SQLiteLedgerStore.restore_backup(
            backup_path, destination, self.world_id,
            trust_store=FixtureTrustStore(), require_authenticated=True,
        )
        self.assertIsNone(restored)
        self.assertIn("RESTORE_DESTINATION_ALREADY_EXISTS", errors)
        with open(destination, "rb") as handle:
            self.assertEqual(handle.read(), b"do-not-overwrite")

    def test_save_compiler_builds_candidate_without_committing_world(self):
        before_state, before_hash = self.runtime.state, self.runtime.state_hash
        evidence = SourceEvidence(
            ref="event://npc-host/wait",
            owner="world-runtime",
            route_id="shanghai-route",
            event_id="event-wait-001",
            occurred=True,
            valid=True,
            world_time="2026-12-21T05:00:00Z",
            facts=({"entity_id": "npc-host", "attribute": "current_action",
                    "value": "WAIT_FOR_GUEST"},),
            knowledge_edges=({"known_by": "npc-host",
                              "knowledge_source": "event-wait-001"},),
        )
        request = SaveRequest(
            save_id="candidate-001",
            route_id="shanghai-route",
            save_type=SaveType.HOT,
            source_owner="world-runtime",
            source_refs=("event://npc-host/wait",),
            cutoff_world_time="2026-12-21T06:00:00Z",
            unresolved={"unknown": ("guest-private-motive",)},
        )
        compiled = compile_save(request, [evidence])
        self.assertEqual(compiled.status, CompileStatus.VALID_WITH_UNKNOWN)
        self.assertEqual(
            compiled.artifact["unresolved"]["unknown"],
            ["guest-private-motive"],
        )
        self.assertEqual(self.runtime.version, 0)
        self.assertEqual(self.runtime.events, ())
        self.assertEqual(self.runtime.state, before_state)
        self.assertEqual(self.runtime.state_hash, before_hash)
        ok, projection, errors = self.store.verify_and_replay(self.world_id)
        self.assertTrue(ok)
        self.assertEqual(projection, self.initial)
        self.assertEqual(errors, ())


if __name__ == "__main__":
    unittest.main()
