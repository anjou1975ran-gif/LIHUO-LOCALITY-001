import os
import sqlite3
import tempfile
import threading
import unittest

from durable_replay_registry_prototype import (
    DurableReplayRegistry, MonotonicEpochAnchor, NonceScope,
)


from sqlite_ledger_store import SQLiteLedgerStore
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class DurableReplayRegistryPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tempdir.name, "replay.sqlite")
        self.registry = DurableReplayRegistry(self.db_path)
        self.anchor = MonotonicEpochAnchor(1)
        self.scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-001",
        )
        self.assertEqual(
            self.registry.register_pending(self.scope, expires_at=2000).status,
            "REGISTERED",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def consume(self, registry=None, scope=None, **kwargs):
        return (registry or self.registry).consume(
            scope or self.scope,
            receipt_id=kwargs.get("receipt_id", "receipt-001"),
            payload_digest=kwargs.get("payload_digest", "payload-digest"),
            proposal_id=kwargs.get("proposal_id", "proposal-001"),
            now=kwargs.get("now", 1000),
        )

    def test_pending_nonce_consumes_once(self):
        self.assertEqual(self.consume().status, "CONSUMED")

    def test_same_receipt_retry_is_idempotent(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        replay = self.consume()
        self.assertEqual(replay.status, "IDEMPOTENT_REPLAY")

    def test_same_nonce_different_receipt_is_rejected(self):
        self.consume()
        result = self.consume(receipt_id="receipt-002")
        self.assertEqual(result.status, "REJECTED")
        self.assertIn("NONCE_REUSE_CONTENT_MISMATCH", result.reasons)

    def test_same_nonce_different_payload_digest_is_rejected(self):
        self.consume()
        result = self.consume(payload_digest="tampered-payload")
        self.assertEqual(result.status, "REJECTED")
        self.assertIn("NONCE_REUSE_CONTENT_MISMATCH", result.reasons)

    def test_same_nonce_different_proposal_id_is_rejected(self):
        self.consume()
        result = self.consume(proposal_id="proposal-002")
        self.assertEqual(result.status, "REJECTED")

    def test_concurrent_claim_has_exactly_one_winner(self):
        barrier = threading.Barrier(2)
        outcomes = []
        lock = threading.Lock()

        def worker(receipt_id):
            independent = DurableReplayRegistry(self.db_path)
            barrier.wait()
            result = self.consume(
                registry=independent, receipt_id=receipt_id
            )
            with lock:
                outcomes.append(result.status)

        threads = [
            threading.Thread(target=worker, args=("receipt-A",)),
            threading.Thread(target=worker, args=("receipt-B",)),
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=10)
        self.assertTrue(all(not thread.is_alive() for thread in threads))
        self.assertEqual(outcomes.count("CONSUMED"), 1)
        self.assertEqual(outcomes.count("REJECTED"), 1)

    def test_consumed_state_survives_registry_reopen(self):
        self.consume()
        reopened = DurableReplayRegistry(self.db_path)
        self.assertEqual(
            self.consume(registry=reopened).status, "IDEMPOTENT_REPLAY"
        )

    def test_expired_nonce_is_rejected_and_marked_expired(self):
        result = self.consume(now=2000)
        self.assertEqual(result.status, "REJECTED")
        self.assertIn("NONCE_EXPIRED", result.reasons)
        self.assertEqual(
            self.consume(now=1500).reasons, ("NONCE_NOT_PENDING",)
        )

    def test_unknown_nonce_is_rejected(self):
        unknown = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "unknown",
        )
        result = self.consume(scope=unknown)
        self.assertIn("UNKNOWN_NONCE", result.reasons)

    def test_scope_mismatch_cannot_consume_registered_nonce(self):
        wrong_audience = NonceScope(
            "ranace-issuer", "key-1", "other-bridge",
            "world-transaction-gate", 1, "nonce-001",
        )
        result = self.consume(scope=wrong_audience)
        self.assertIn("UNKNOWN_NONCE", result.reasons)

    def test_trust_epoch_must_match_registry_epoch(self):
        stale = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 0, "nonce-001",
        )
        result = self.consume(scope=stale)
        self.assertIn("TRUST_EPOCH_MISMATCH", result.reasons)

    def test_trust_epoch_advance_is_monotonic(self):
        self.assertEqual(
            self.registry.advance_epoch(2, self.anchor).status, "ADVANCED"
        )
        self.assertEqual(self.anchor.value, 2)
        self.assertEqual(
            self.registry.advance_epoch(1, self.anchor).status, "REJECTED"
        )
        self.assertEqual(
            self.registry.advance_epoch(2, self.anchor).status, "REJECTED"
        )

    def test_old_backup_cannot_restore_below_external_epoch_anchor(self):
        backup = os.path.join(self.tempdir.name, "old.sqlite")
        restored_path = os.path.join(self.tempdir.name, "restored.sqlite")
        DurableReplayRegistry.create_backup(self.db_path, backup)
        self.registry.advance_epoch(2, self.anchor)
        restored, result = DurableReplayRegistry.restore_backup(
            backup, restored_path, anchor=self.anchor
        )
        self.assertIsNone(restored)
        self.assertIn("TRUST_EPOCH_ROLLBACK", result.reasons)
        self.assertFalse(os.path.exists(restored_path))

    def test_current_epoch_backup_restores_and_keeps_consumed_nonce(self):
        self.registry.advance_epoch(2, self.anchor)
        current_scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 2, "nonce-epoch-2",
        )
        self.assertEqual(
            self.registry.register_pending(current_scope, expires_at=2000).status,
            "REGISTERED",
        )
        consumed = self.registry.consume(
            current_scope, receipt_id="receipt-epoch-2",
            payload_digest="digest-epoch-2", proposal_id="proposal-epoch-2",
            now=1000,
        )
        self.assertEqual(consumed.status, "CONSUMED")
        backup = os.path.join(self.tempdir.name, "current.sqlite")
        restored_path = os.path.join(self.tempdir.name, "restored.sqlite")
        DurableReplayRegistry.create_backup(self.db_path, backup)
        restored, result = DurableReplayRegistry.restore_backup(
            backup, restored_path, anchor=self.anchor
        )
        self.assertEqual(result.status, "RESTORED")
        self.assertIsNotNone(restored)
        replay = restored.consume(
            current_scope, receipt_id="receipt-epoch-2",
            payload_digest="digest-epoch-2", proposal_id="proposal-epoch-2",
            now=1001,
        )
        self.assertEqual(replay.status, "IDEMPOTENT_REPLAY")
    def test_nonce_and_proposal_acceptance_persist_atomically(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        self.assertEqual(self.registry.nonce_state(self.scope), "CONSUMED")
        self.assertEqual(self.registry.proposal_count(), 1)
        replay = self.consume()
        self.assertEqual(replay.status, "IDEMPOTENT_REPLAY")
        self.assertEqual(self.registry.proposal_count(), 1)

    def test_proposal_persistence_failure_rolls_back_nonce_consumption(self):
        with sqlite3.connect(self.db_path) as db:
            db.execute("""
                CREATE TRIGGER fail_proposal_insert
                BEFORE INSERT ON bridge_proposals
                BEGIN SELECT RAISE(ABORT, 'INJECTED_PROPOSAL_FAILURE'); END
            """)
        result = self.consume()
        self.assertEqual(result.status, "HOLD")
        self.assertIn(
            "DURABLE_CONSUME_OR_PROPOSAL_PERSISTENCE_FAILED", result.reasons
        )
        self.assertEqual(self.registry.nonce_state(self.scope), "PENDING")
        self.assertEqual(self.registry.proposal_count(), 0)
        with sqlite3.connect(self.db_path) as db:
            db.execute("DROP TRIGGER fail_proposal_insert")
        self.assertEqual(self.consume().status, "CONSUMED")
        self.assertEqual(self.registry.proposal_count(), 1)

    def test_lost_commit_acknowledgement_recovers_as_idempotent_replay(self):
        committed = self.consume()
        self.assertEqual(committed.status, "CONSUMED")
        reopened = DurableReplayRegistry(self.db_path)
        retry = self.consume(registry=reopened)
        self.assertEqual(retry.status, "IDEMPOTENT_REPLAY")
        self.assertEqual(reopened.proposal_count(), 1)

    def test_uncommitted_claim_rolls_back_when_connection_closes(self):
        db = sqlite3.connect(self.db_path, isolation_level=None)
        db.execute("BEGIN IMMEDIATE")
        db.execute("""
            UPDATE nonce_receipts SET state='CONSUMED',
                receipt_id='never-committed', payload_digest='never-committed',
                proposal_id='never-committed', consumed_at=1000
            WHERE nonce='nonce-001'
        """)
        db.close()  # Simulates process/connection termination before COMMIT.
        reopened = DurableReplayRegistry(self.db_path)
        self.assertEqual(reopened.nonce_state(self.scope), "PENDING")
        self.assertEqual(self.consume(registry=reopened).status, "CONSUMED")
        self.assertEqual(reopened.proposal_count(), 1)

    def test_corrupt_backup_restore_cleans_temporary_file(self):
        corrupt = os.path.join(self.tempdir.name, "corrupt.sqlite")
        destination = os.path.join(self.tempdir.name, "restored-corrupt.sqlite")
        with open(corrupt, "wb") as handle:
            handle.write(b"not-a-sqlite-database")
        with self.assertRaises(sqlite3.DatabaseError):
            DurableReplayRegistry.restore_backup(
                corrupt, destination, anchor=self.anchor
            )
        self.assertFalse(os.path.exists(destination))
        leftovers = [
            name for name in os.listdir(self.tempdir.name)
            if name.startswith("replay-restore-")
        ]
        self.assertEqual(leftovers, [])

    def make_world_runtime(self, path):
        initial = {"npc-host": {"current_action": "INTRODUCE_GUESTS"}}
        return WorldRuntime(
            "shanghai-banquet-001", initial,
            ledger_store=SQLiteLedgerStore(path),
        )

    def make_world_transaction(self, *, expected_version=0):
        return WorldTransaction(
            transaction_id="world-tx-001",
            idempotency_key="world-idem-001",
            world_id="shanghai-banquet-001",
            actor_id="npc-host",
            expected_version=expected_version,
            operations=({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": "WAIT_FOR_GUEST",
            },),
            authority_verified=True,
            preconditions_met=True,
        )

    def test_runtime_commit_success_records_separate_proposal_outcome(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        runtime_path = os.path.join(self.tempdir.name, "world-success.sqlite")
        runtime = self.make_world_runtime(runtime_path)
        committed = runtime.commit(self.make_world_transaction())
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        recorded = self.registry.record_runtime_outcome(
            "proposal-001", runtime_status="COMMITTED",
            world_version=committed.world_version,
        )
        self.assertEqual(recorded.status, "RECORDED")
        self.assertEqual(self.registry.proposal_state("proposal-001"), "COMMITTED")
        self.assertEqual(self.registry.nonce_state(self.scope), "CONSUMED")

    def test_runtime_hold_does_not_resurrect_nonce_and_new_receipt_is_required(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        runtime_path = os.path.join(self.tempdir.name, "world-hold.sqlite")
        runtime = self.make_world_runtime(runtime_path)
        held = runtime.commit(self.make_world_transaction(expected_version=9))
        self.assertEqual(held.status, CommitStatus.HOLD)
        self.registry.record_runtime_outcome(
            "proposal-001", runtime_status="HOLD",
            world_version=held.world_version, reasons=held.reasons,
        )
        self.assertEqual(self.registry.proposal_state("proposal-001"), "HELD")
        self.assertEqual(self.registry.nonce_state(self.scope), "CONSUMED")
        self.assertEqual(self.consume().status, "IDEMPOTENT_REPLAY")

        new_scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-new-decision",
        )
        self.assertEqual(
            self.registry.register_pending(new_scope, expires_at=2000).status,
            "REGISTERED",
        )
        new_proposal = self.registry.consume(
            new_scope, receipt_id="receipt-new", payload_digest="new-digest",
            proposal_id="proposal-new", now=1001,
        )
        self.assertEqual(new_proposal.status, "CONSUMED")

    def test_runtime_commit_ack_lost_then_restart_reconciles_by_idempotency(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        runtime_path = os.path.join(self.tempdir.name, "world-lost-ack.sqlite")
        first_runtime = self.make_world_runtime(runtime_path)
        first = first_runtime.commit(self.make_world_transaction())
        self.assertEqual(first.status, CommitStatus.COMMITTED)
        # Simulate lost response: Bridge proposal remains ACCEPTED.
        self.assertEqual(self.registry.proposal_state("proposal-001"), "ACCEPTED")

        reopened_runtime = self.make_world_runtime(runtime_path)
        replay = reopened_runtime.commit(self.make_world_transaction())
        self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
        self.registry.record_runtime_outcome(
            "proposal-001", runtime_status="IDEMPOTENT_REPLAY",
            world_version=replay.world_version, reasons=replay.reasons,
        )
        self.assertEqual(self.registry.proposal_state("proposal-001"), "COMMITTED")

    def test_runtime_outcome_update_failure_is_reconciled_after_restart(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        runtime_path = os.path.join(self.tempdir.name, "world-outcome-failure.sqlite")
        runtime = self.make_world_runtime(runtime_path)
        committed = runtime.commit(self.make_world_transaction())
        self.assertEqual(committed.status, CommitStatus.COMMITTED)

        with sqlite3.connect(self.db_path) as db:
            db.execute("""
                CREATE TRIGGER fail_runtime_outcome
                BEFORE UPDATE OF state ON bridge_proposals
                WHEN NEW.state='COMMITTED'
                BEGIN SELECT RAISE(ABORT, 'INJECTED_OUTCOME_FAILURE'); END
            """)
        with self.assertRaises(sqlite3.IntegrityError):
            self.registry.record_runtime_outcome(
                "proposal-001", runtime_status="COMMITTED",
                world_version=committed.world_version,
            )
        self.assertEqual(self.registry.proposal_state("proposal-001"), "ACCEPTED")

        with sqlite3.connect(self.db_path) as db:
            db.execute("DROP TRIGGER fail_runtime_outcome")
        reopened_runtime = self.make_world_runtime(runtime_path)
        replay = reopened_runtime.commit(self.make_world_transaction())
        self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
        result = self.registry.record_runtime_outcome(
            "proposal-001", runtime_status="IDEMPOTENT_REPLAY",
            world_version=replay.world_version, reasons=replay.reasons,
        )
        self.assertEqual(result.status, "RECORDED")
        self.assertEqual(self.registry.proposal_state("proposal-001"), "COMMITTED")

    def test_runtime_outcome_cannot_be_downgraded_or_rewritten(self):
        self.assertEqual(self.consume().status, "CONSUMED")
        first = self.registry.record_runtime_outcome(
            "proposal-001", runtime_status="HOLD", world_version=0,
            reasons=("WORLD_VERSION_CONFLICT",),
        )
        self.assertEqual(first.status, "RECORDED")
        conflict = self.registry.record_runtime_outcome(
            "proposal-001", runtime_status="COMMITTED", world_version=1,
        )
        self.assertEqual(conflict.status, "REJECTED")
        self.assertEqual(self.registry.proposal_state("proposal-001"), "HELD")

    def test_restore_does_not_overwrite_existing_destination(self):
        backup = os.path.join(self.tempdir.name, "backup.sqlite")
        destination = os.path.join(self.tempdir.name, "existing.sqlite")
        DurableReplayRegistry.create_backup(self.db_path, backup)
        with open(destination, "wb") as handle:
            handle.write(b"preserve-me")
        restored, result = DurableReplayRegistry.restore_backup(
            backup, destination, anchor=self.anchor
        )
        self.assertIsNone(restored)
        self.assertIn("RESTORE_DESTINATION_EXISTS", result.reasons)
        with open(destination, "rb") as handle:
            self.assertEqual(handle.read(), b"preserve-me")


if __name__ == "__main__":
    unittest.main()
