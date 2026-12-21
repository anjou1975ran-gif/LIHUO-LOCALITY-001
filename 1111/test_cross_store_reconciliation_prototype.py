import os
import sqlite3
import tempfile
import unittest

from cross_store_reconciliation_prototype import reconcile_registry_with_runtime
from durable_replay_registry_prototype import (
    DurableReplayRegistry, MonotonicEpochAnchor, NonceScope,
)
from proposal_bound_sqlite_ledger_prototype import ProposalBoundSQLiteLedgerStore
from proposal_runtime_handoff_prototype import ProposalBinding
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class CrossStoreReconciliationPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.registry_path = os.path.join(self.tempdir.name, "bridge-registry.sqlite")
        self.runtime_path = os.path.join(self.tempdir.name, "world-runtime.sqlite")
        self.registry = DurableReplayRegistry(self.registry_path)
        self.runtime_store = ProposalBoundSQLiteLedgerStore(self.runtime_path)
        self.world_id = "shanghai-banquet-027"
        self.initial = {"npc-host": {"current_action": "INTRODUCE_GUESTS"}}
        self.runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=self.runtime_store
        )
        self.scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-027",
        )
        self.assertEqual(
            self.registry.register_pending(self.scope, expires_at=9000).status,
            "REGISTERED",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def tx(self, *, expected=0, value="WAIT_FOR_GUEST",
           transaction_id="tx-027", idem="idem-027"):
        return WorldTransaction(
            transaction_id=transaction_id,
            idempotency_key=idem,
            world_id=self.world_id,
            actor_id="npc-host",
            expected_version=expected,
            operations=({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": value,
            },),
            authority_verified=True,
            preconditions_met=True,
        )

    def binding(self, tx=None, *, proposal_id="proposal-027",
                receipt_id="receipt-027", receipt_digest="receipt-digest-027"):
        tx = tx or self.tx()
        return ProposalBinding.from_transaction(
            proposal_id=proposal_id,
            receipt_id=receipt_id,
            receipt_digest=receipt_digest,
            contract_digest="contract-digest-027",
            transaction=tx,
        )

    def accept(self, binding):
        result = self.registry.consume(
            self.scope,
            receipt_id=binding.receipt_id,
            payload_digest=binding.payload_digest,
            proposal_id=binding.proposal_id,
            now=1000,
        )
        self.assertEqual(result.status, "CONSUMED", result.reasons)

    def register_runtime_intent(self, binding):
        result = self.runtime_store.register_proposal_binding(binding)
        self.assertEqual(result.status.value, "APPENDED", result.reasons)

    def test_normal_two_store_commit_and_reconciliation(self):
        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        result = reconcile_registry_with_runtime(
            self.registry, self.runtime_store, binding
        )
        self.assertEqual(result.status, "RECONCILED")
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "COMMITTED")
        self.assertEqual(self.registry.nonce_state(self.scope), "CONSUMED")

    def test_registry_acceptance_survives_runtime_intent_registration_failure(self):
        tx = self.tx()
        competing = self.binding(
            tx, proposal_id="proposal-competing", receipt_id="receipt-competing"
        )
        self.register_runtime_intent(competing)
        binding = self.binding(tx)
        self.accept(binding)
        collision = self.runtime_store.register_proposal_binding(binding)
        self.assertEqual(collision.status.value, "REJECTED")
        result = reconcile_registry_with_runtime(
            self.registry, self.runtime_store, binding
        )
        self.assertEqual(result.status, "HOLD")
        self.assertIn("RUNTIME_PROPOSAL_LINK_MISSING", result.reasons)
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "ACCEPTED")
        self.assertEqual(self.registry.nonce_state(self.scope), "CONSUMED")

    def test_registry_accepted_runtime_stale_holds_without_link(self):
        tx = self.tx(expected=9)
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        held = self.runtime.commit(tx)
        self.assertEqual(held.status, CommitStatus.HOLD)
        result = reconcile_registry_with_runtime(
            self.registry, self.runtime_store, binding
        )
        self.assertEqual(result.status, "HOLD")
        self.assertIn("RUNTIME_PROPOSAL_LINK_MISSING", result.reasons)
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "ACCEPTED")
        self.assertEqual(self.runtime.version, 0)

    def test_runtime_link_trigger_failure_then_retry_and_reconcile(self):
        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        with self.runtime_store._connection_scope() as db:
            db.execute("""
                CREATE TRIGGER inject_cross_store_link_failure
                BEFORE INSERT ON proposal_links
                BEGIN SELECT RAISE(ABORT, 'INJECTED_LINK_FAILURE'); END
            """)
        first = self.runtime.commit(tx)
        self.assertEqual(first.status, CommitStatus.HOLD)
        self.assertEqual(self.runtime.version, 0)
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "ACCEPTED")
        self.assertIsNone(self.runtime_store.proposal_link(binding.proposal_id))

        with self.runtime_store._connection_scope() as db:
            db.execute("DROP TRIGGER inject_cross_store_link_failure")
        retry = self.runtime.commit(tx)
        self.assertEqual(retry.status, CommitStatus.COMMITTED)
        reconciled = reconcile_registry_with_runtime(
            self.registry, self.runtime_store, binding
        )
        self.assertEqual(reconciled.status, "RECONCILED")

    def test_runtime_commit_and_link_survive_registry_outcome_update_failure(self):
        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        with self.registry._connect() as db:
            db.execute("""
                CREATE TRIGGER inject_registry_outcome_failure
                BEFORE UPDATE OF state ON bridge_proposals
                WHEN NEW.state='COMMITTED'
                BEGIN SELECT RAISE(ABORT, 'INJECTED_REGISTRY_OUTCOME_FAILURE'); END
            """)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        first = reconcile_registry_with_runtime(
            self.registry, self.runtime_store, binding
        )
        self.assertEqual(first.status, "HOLD")
        self.assertTrue(any(reason.startswith("REGISTRY_OUTCOME_UPDATE_FAILED") for reason in first.reasons))
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "ACCEPTED")
        self.assertIsNotNone(self.runtime_store.proposal_link(binding.proposal_id))

        with self.registry._connect() as db:
            db.execute("DROP TRIGGER inject_registry_outcome_failure")
        reopened_registry = DurableReplayRegistry(self.registry_path)
        reopened_store = ProposalBoundSQLiteLedgerStore(self.runtime_path)
        reopened_runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=reopened_store
        )
        self.assertEqual(reopened_runtime.version, 1)
        recovered = reconcile_registry_with_runtime(
            reopened_registry, reopened_store, binding
        )
        self.assertEqual(recovered.status, "RECONCILED")
        self.assertEqual(reopened_registry.proposal_state(binding.proposal_id), "COMMITTED")

    def test_runtime_commit_ack_loss_recovers_using_durable_link_without_recommit(self):
        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        self.runtime_store._clear_binding_intent = (
            lambda *args: (_ for _ in ()).throw(RuntimeError("INJECTED_ACK_LOSS"))
        )
        first = self.runtime.commit(tx)
        self.assertEqual(first.status, CommitStatus.HOLD)
        self.assertEqual(self.runtime.version, 0)
        self.assertIsNotNone(self.runtime_store.proposal_link(binding.proposal_id))
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "ACCEPTED")

        reopened_registry = DurableReplayRegistry(self.registry_path)
        reopened_store = ProposalBoundSQLiteLedgerStore(self.runtime_path)
        reopened_runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=reopened_store
        )
        self.assertEqual(reopened_runtime.version, 1)
        result = reconcile_registry_with_runtime(
            reopened_registry, reopened_store, binding
        )
        self.assertEqual(result.status, "RECONCILED")
        self.assertEqual(reopened_registry.proposal_state(binding.proposal_id), "COMMITTED")

    def test_registry_backup_rollback_cannot_claim_runtime_link_as_missing_proposal(self):
        backup = os.path.join(self.tempdir.name, "registry-before-proposal.sqlite")
        restored_path = os.path.join(self.tempdir.name, "registry-restored.sqlite")
        DurableReplayRegistry.create_backup(self.registry_path, backup)

        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)

        restored_registry, restore_result = DurableReplayRegistry.restore_backup(
            backup, restored_path, anchor=MonotonicEpochAnchor(1)
        )
        self.assertIsNotNone(restored_registry, restore_result.reasons)
        result = reconcile_registry_with_runtime(
            restored_registry, self.runtime_store, binding
        )
        self.assertEqual(result.status, "HOLD")
        self.assertIn("REGISTRY_PROPOSAL_MISSING", result.reasons)
        self.assertIsNotNone(self.runtime_store.proposal_link(binding.proposal_id))

    def test_runtime_backup_restore_preserves_proposal_link_for_registry_reconcile(self):
        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)

        backup = os.path.join(self.tempdir.name, "runtime-with-proposal-link.backup.sqlite")
        restored_path = os.path.join(self.tempdir.name, "runtime-restored.sqlite")
        ok, manifest, reasons = self.runtime_store.create_backup(backup, self.world_id)
        self.assertTrue(ok, reasons)
        self.assertEqual(manifest["proposal_extension"]["proposal_link_count"], 1)
        self.assertEqual(manifest["proposal_extension"]["pending_intent_count"], 0)
        restored_store, errors = ProposalBoundSQLiteLedgerStore.restore_backup(
            backup, restored_path, self.world_id,
            require_authenticated=False,
        )
        self.assertIsNotNone(restored_store, errors)
        restored_runtime = WorldRuntime(
            self.world_id, self.initial, ledger_store=restored_store
        )
        self.assertEqual(restored_runtime.version, 1)
        result = reconcile_registry_with_runtime(
            self.registry, restored_store, binding
        )
        self.assertEqual(result.status, "RECONCILED")

    def test_runtime_link_payload_mismatch_holds_or_rejects_reconciliation(self):
        tx = self.tx()
        binding = self.binding(tx)
        self.accept(binding)
        self.register_runtime_intent(binding)
        committed = self.runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        with self.runtime_store._connection_scope() as db:
            db.execute(
                "UPDATE proposal_links SET receipt_digest='wrong-receipt' WHERE proposal_id=?",
                (binding.proposal_id,),
            )
        result = reconcile_registry_with_runtime(
            self.registry, self.runtime_store, binding
        )
        self.assertEqual(result.status, "HOLD")
        self.assertIn("RUNTIME_LEDGER_UNVERIFIED", result.reasons)
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "ACCEPTED")


if __name__ == "__main__":
    unittest.main()
