import os
import sqlite3
import tempfile
import unittest

from durable_replay_registry_prototype import (
    DurableReplayRegistry, MonotonicEpochAnchor, NonceScope,
)
from matched_snapshot_prototype import (
    create_matched_snapshot, restore_matched_snapshot,
)
from proposal_bound_sqlite_ledger_prototype import ProposalBoundSQLiteLedgerStore
from proposal_runtime_handoff_prototype import ProposalBinding
from cross_store_reconciliation_prototype import reconcile_registry_with_runtime
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class MatchedSnapshotPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.registry_path = os.path.join(self.tempdir.name, "registry.sqlite")
        self.runtime_path = os.path.join(self.tempdir.name, "runtime.sqlite")
        self.registry = DurableReplayRegistry(self.registry_path)
        self.runtime_store = ProposalBoundSQLiteLedgerStore(self.runtime_path)
        self.world_id = "shanghai-banquet-029"
        self.initial = {"npc-host": {"current_action": "INTRODUCE_GUESTS"}}
        self.runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=self.runtime_store
        )
        self.anchor = MonotonicEpochAnchor(1)
        self.scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-029",
        )
        self.assertEqual(
            self.registry.register_pending(self.scope, expires_at=9000).status,
            "REGISTERED",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def tx(self):
        return WorldTransaction(
            transaction_id="tx-029",
            idempotency_key="idem-029",
            world_id=self.world_id,
            actor_id="npc-host",
            expected_version=0,
            operations=({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": "WAIT_FOR_GUEST",
            },),
            authority_verified=True,
            preconditions_met=True,
        )

    def binding(self):
        tx = self.tx()
        binding = ProposalBinding.from_transaction(
            proposal_id="proposal-029",
            receipt_id="receipt-029",
            receipt_digest="receipt-digest-029",
            contract_digest="contract-digest-029",
            transaction=tx,
        )
        accepted = self.registry.consume(
            self.scope, receipt_id=binding.receipt_id,
            payload_digest=binding.payload_digest,
            proposal_id=binding.proposal_id, now=1000,
        )
        self.assertEqual(accepted.status, "CONSUMED")
        registered = self.runtime_store.register_proposal_binding(binding)
        self.assertEqual(registered.status.value, "APPENDED")
        return tx, binding

    def test_matched_snapshot_restore_of_accepted_pending_proposal(self):
        self.binding()
        snapshot_dir = os.path.join(self.tempdir.name, "matched-accepted")
        restore_dir = os.path.join(self.tempdir.name, "restored-accepted")
        status, snapshot_id, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            snapshot_dir, self.anchor,
        )
        self.assertEqual(status, "CREATED", reasons)
        self.assertTrue(snapshot_id)
        restored_status, registry, runtime_store, restore_reasons = restore_matched_snapshot(
            snapshot_dir, restore_dir, self.world_id, self.anchor
        )
        self.assertEqual(restored_status, "CONSISTENT", restore_reasons)
        self.assertEqual(registry.proposal_state("proposal-029"), "ACCEPTED")
        self.assertIsNone(runtime_store.proposal_link("proposal-029"))

    def test_matched_snapshot_with_runtime_commit_pending_registry_reconcile(self):
        tx, binding = self.binding()
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        snapshot_dir = os.path.join(self.tempdir.name, "matched-pending-reconcile")
        restore_dir = os.path.join(self.tempdir.name, "restored-pending-reconcile")
        status, _, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            snapshot_dir, self.anchor,
        )
        self.assertEqual(status, "CREATED", reasons)
        restored_status, registry, runtime_store, restore_reasons = restore_matched_snapshot(
            snapshot_dir, restore_dir, self.world_id, self.anchor
        )
        self.assertEqual(restored_status, "RECONCILIATION_PENDING", restore_reasons)
        reconciled = reconcile_registry_with_runtime(registry, runtime_store, binding)
        self.assertEqual(reconciled.status, "RECONCILED")
        self.assertEqual(registry.proposal_state(binding.proposal_id), "COMMITTED")

    def test_registry_committed_without_runtime_link_blocks_matched_snapshot(self):
        tx, binding = self.binding()
        forged = self.registry.record_runtime_outcome(
            binding.proposal_id, runtime_status="COMMITTED", world_version=1
        )
        self.assertEqual(forged.status, "RECORDED")
        snapshot_dir = os.path.join(self.tempdir.name, "inconsistent-source")
        status, _, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            snapshot_dir, self.anchor,
        )
        self.assertEqual(status, "HOLD")
        self.assertIn(
            "REGISTRY_COMMITTED_WITHOUT_RUNTIME_LINK:" + binding.proposal_id,
            reasons,
        )
        self.assertFalse(os.path.exists(snapshot_dir))

    def test_pair_metadata_mismatch_rejects_restore_without_publishing(self):
        self.binding()
        snapshot_dir = os.path.join(self.tempdir.name, "tampered-pair")
        restore_dir = os.path.join(self.tempdir.name, "tampered-pair-restore")
        status, _, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            snapshot_dir, self.anchor,
        )
        self.assertEqual(status, "CREATED", reasons)
        registry_backup = os.path.join(snapshot_dir, "registry.sqlite")
        connection = sqlite3.connect(registry_backup)
        try:
            connection.execute(
                "UPDATE matched_snapshot_meta SET snapshot_id='wrong-pair' WHERE singleton_id=1"
            )
            connection.commit()
        finally:
            connection.close()
        restored_status, registry, runtime_store, restore_reasons = restore_matched_snapshot(
            snapshot_dir, restore_dir, self.world_id, self.anchor
        )
        self.assertEqual(restored_status, "REJECTED")
        self.assertIn("MATCHED_SNAPSHOT_ID_MISMATCH", restore_reasons)
        self.assertFalse(os.path.exists(restore_dir))

    def test_old_matched_snapshot_is_rejected_after_registry_epoch_advances(self):
        self.binding()
        snapshot_dir = os.path.join(self.tempdir.name, "epoch-one-pair")
        restore_dir = os.path.join(self.tempdir.name, "epoch-one-rollback")
        status, _, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            snapshot_dir, self.anchor,
        )
        self.assertEqual(status, "CREATED", reasons)
        advanced = self.registry.advance_epoch(2, self.anchor)
        self.assertEqual(advanced.status, "ADVANCED")
        restored_status, registry, runtime_store, restore_reasons = restore_matched_snapshot(
            snapshot_dir, restore_dir, self.world_id, self.anchor
        )
        self.assertEqual(restored_status, "HOLD")
        self.assertTrue(any("REGISTRY_RESTORE_FAILED" in reason for reason in restore_reasons))
        self.assertFalse(os.path.exists(restore_dir))

    def test_registry_mutation_during_snapshot_capture_aborts_pair(self):
        tx, binding = self.binding()
        original_backup = self.runtime_store.create_backup

        def mutate_registry_after_runtime_snapshot(*args, **kwargs):
            result = original_backup(*args, **kwargs)
            changed = self.registry.record_runtime_outcome(
                binding.proposal_id, runtime_status="HOLD",
                world_version=0, reasons=("INJECTED_SOURCE_CHANGE",),
            )
            self.assertEqual(changed.status, "RECORDED")
            return result

        self.runtime_store.create_backup = mutate_registry_after_runtime_snapshot
        snapshot_dir = os.path.join(self.tempdir.name, "source-mutated")
        status, _, reasons = create_matched_snapshot(
            self.registry, self.runtime_store, self.world_id,
            snapshot_dir, self.anchor,
        )
        self.assertEqual(status, "HOLD")
        self.assertIn("REGISTRY_CHANGED_DURING_SNAPSHOT", reasons)
        self.assertFalse(os.path.exists(snapshot_dir))


if __name__ == "__main__":
    unittest.main()
