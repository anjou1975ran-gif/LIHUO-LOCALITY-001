import dataclasses
import os
import tempfile
import unittest

from durable_replay_registry_prototype import DurableReplayRegistry, NonceScope
from proposal_runtime_handoff_prototype import (
    ProposalBinding, build_runtime_commit_receipt,
    reconcile_committed_proposal, verify_runtime_commit_receipt,
)
from sqlite_ledger_store import SQLiteLedgerStore
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class ProposalRuntimeHandoffPrototypeTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.registry = DurableReplayRegistry(
            os.path.join(self.tempdir.name, "bridge.sqlite")
        )
        self.scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-025",
        )
        self.assertEqual(
            self.registry.register_pending(self.scope, expires_at=5000).status,
            "REGISTERED",
        )
        self.receipt_id = "receipt-025"
        self.proposal_id = "proposal-025"

    def tearDown(self):
        self.tempdir.cleanup()

    def transaction(self, *, expected=0, value="WAIT_FOR_GUEST",
                    transaction_id="tx-025", idem="idem-025",
                    world_id="shanghai-banquet-001"):
        return WorldTransaction(
            transaction_id=transaction_id,
            idempotency_key=idem,
            world_id=world_id,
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

    def runtime(self, name="runtime", world_id="shanghai-banquet-001"):
        path = os.path.join(self.tempdir.name, name + ".sqlite")
        return WorldRuntime(
            world_id,
            {"npc-host": {"current_action": "INTRODUCE_GUESTS"}},
            ledger_store=SQLiteLedgerStore(path),
        ), path

    def binding(self, tx=None, *, proposal_id=None, receipt_id=None):
        tx = tx or self.transaction()
        binding = ProposalBinding.from_transaction(
            proposal_id=proposal_id or self.proposal_id,
            receipt_id=receipt_id or self.receipt_id,
            receipt_digest="receipt-digest-025",
            contract_digest="contract-digest-025",
            transaction=tx,
        )
        result = self.registry.consume(
            self.scope,
            receipt_id=binding.receipt_id,
            payload_digest=binding.payload_digest,
            proposal_id=binding.proposal_id,
            now=1000,
        )
        self.assertEqual(result.status, "CONSUMED", result.reasons)
        return binding

    def test_exact_commit_produces_verifiable_receipt_and_reconciles(self):
        tx = self.transaction()
        binding = self.binding(tx)
        runtime, _ = self.runtime()
        committed = runtime.commit(tx)
        self.assertEqual(committed.status, CommitStatus.COMMITTED)

        handoff = build_runtime_commit_receipt(
            binding, tx, runtime, committed.status
        )
        self.assertEqual(handoff.status, "RECEIPT_READY")
        verified = verify_runtime_commit_receipt(binding, handoff.receipt, runtime)
        self.assertEqual(verified.status, "VERIFIED")
        reconciled = reconcile_committed_proposal(
            self.registry, binding, handoff.receipt, runtime
        )
        self.assertEqual(reconciled.status, "RECONCILED")
        self.assertEqual(self.registry.proposal_state(binding.proposal_id), "COMMITTED")

    def test_lost_ack_restart_same_payload_rebuilds_receipt_from_durable_ledger(self):
        tx = self.transaction()
        binding = self.binding(tx)
        first_runtime, db_path = self.runtime("lost-ack")
        first = first_runtime.commit(tx)
        self.assertEqual(first.status, CommitStatus.COMMITTED)
        # Drop the first response. Reopen the actual durable Runtime and retry.
        reopened = WorldRuntime(
            "shanghai-banquet-001",
            {"npc-host": {"current_action": "INTRODUCE_GUESTS"}},
            ledger_store=SQLiteLedgerStore(db_path),
        )
        replay = reopened.commit(tx)
        self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
        handoff = build_runtime_commit_receipt(binding, tx, reopened, replay.status)
        self.assertEqual(handoff.status, "RECEIPT_READY")
        self.assertEqual(
            reconcile_committed_proposal(
                self.registry, binding, handoff.receipt, reopened
            ).status,
            "RECONCILED",
        )

    def test_changed_payload_same_runtime_identity_cannot_receive_commit_receipt(self):
        original = self.transaction(value="WAIT_FOR_GUEST")
        binding = self.binding(original)
        runtime, _ = self.runtime()
        first = runtime.commit(original)
        self.assertEqual(first.status, CommitStatus.COMMITTED)

        changed = self.transaction(value="START_BUSINESS_TALK")
        replay = runtime.commit(changed)
        self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
        handoff = build_runtime_commit_receipt(
            binding, changed, runtime, replay.status
        )
        self.assertEqual(handoff.status, "REJECTED")
        self.assertIn("BOUND_OPERATION_DIGEST_MISMATCH", handoff.reasons)

    def test_forged_receipt_without_runtime_event_evidence_is_held(self):
        tx = self.transaction()
        binding = self.binding(tx)
        runtime, _ = self.runtime()
        fabricated = build_runtime_commit_receipt(
            binding, tx, runtime, CommitStatus.COMMITTED
        )
        self.assertEqual(fabricated.status, "HOLD")
        self.assertIn("RUNTIME_COMMIT_EVIDENCE_MISSING", fabricated.reasons)

    def test_wrong_proposal_or_receipt_identity_is_rejected(self):
        tx = self.transaction()
        binding = self.binding(tx)
        runtime, _ = self.runtime()
        committed = runtime.commit(tx)
        receipt = build_runtime_commit_receipt(
            binding, tx, runtime, committed.status
        ).receipt
        changed = dataclasses.replace(receipt, proposal_id="proposal-other")
        result = verify_runtime_commit_receipt(binding, changed, runtime)
        self.assertEqual(result.status, "REJECTED")
        self.assertIn("RECEIPT_BINDING_MISMATCH:proposal_id", result.reasons)

    def test_runtime_hold_never_generates_commit_receipt(self):
        tx = self.transaction(expected=9)
        binding = self.binding(tx)
        runtime, _ = self.runtime()
        held = runtime.commit(tx)
        self.assertEqual(held.status, CommitStatus.HOLD)
        result = build_runtime_commit_receipt(binding, tx, runtime, held.status)
        self.assertEqual(result.status, "HOLD")
        self.assertIsNone(result.receipt)

    def test_missing_registry_proposal_cannot_be_reconciled(self):
        tx = self.transaction()
        binding = ProposalBinding.from_transaction(
            proposal_id="proposal-not-registered",
            receipt_id="receipt-not-registered",
            receipt_digest="receipt-digest-025",
            contract_digest="contract-digest-025",
            transaction=tx,
        )
        runtime, _ = self.runtime()
        committed = runtime.commit(tx)
        receipt = build_runtime_commit_receipt(
            binding, tx, runtime, committed.status
        ).receipt
        result = reconcile_committed_proposal(
            self.registry, binding, receipt, runtime
        )
        self.assertEqual(result.status, "HOLD")
        self.assertIn("BRIDGE_PROPOSAL_NOT_FOUND", result.reasons)

    def test_runtime_durable_ledger_unavailable_holds_receipt_verification(self):
        tx = self.transaction()
        binding = self.binding(tx)
        runtime, _ = self.runtime()
        committed = runtime.commit(tx)
        receipt = build_runtime_commit_receipt(
            binding, tx, runtime, committed.status
        ).receipt
        runtime._ledger_store.verify_and_replay = lambda world_id: (
            False, None, ("INJECTED_LEDGER_UNAVAILABLE",)
        )
        result = verify_runtime_commit_receipt(binding, receipt, runtime)
        self.assertEqual(result.status, "HOLD")
        self.assertIn("RUNTIME_DURABLE_LEDGER_INVALID", result.reasons)

    def test_registry_payload_digest_mismatch_rejects_reconciliation(self):
        tx = self.transaction()
        # Register a proposal with the wrong digest, then attempt to reconcile
        # using the actual transaction binding.
        binding = ProposalBinding.from_transaction(
            proposal_id=self.proposal_id,
            receipt_id=self.receipt_id,
            receipt_digest="receipt-digest-025",
            contract_digest="contract-digest-025",
            transaction=tx,
        )
        consumed = self.registry.consume(
            self.scope, receipt_id=binding.receipt_id,
            payload_digest="wrong-payload-digest",
            proposal_id=binding.proposal_id, now=1000,
        )
        self.assertEqual(consumed.status, "CONSUMED")
        runtime, _ = self.runtime()
        committed = runtime.commit(tx)
        receipt = build_runtime_commit_receipt(
            binding, tx, runtime, committed.status
        ).receipt
        result = reconcile_committed_proposal(
            self.registry, binding, receipt, runtime
        )
        self.assertEqual(result.status, "REJECTED")
        self.assertIn("BRIDGE_PAYLOAD_DIGEST_MISMATCH", result.reasons)


if __name__ == "__main__":
    unittest.main()
