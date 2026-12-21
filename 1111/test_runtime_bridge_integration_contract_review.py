"""Increment 024: Bridge/Runtime cross-store integration gap characterization.

Uses actual DurableReplayRegistry and WorldRuntime/SQLiteLedgerStore sources.
The tests deliberately assert currently accepted mismatches to preserve
reproducible evidence; they are NOT desired security behavior.
"""
import os
import tempfile
import unittest

from durable_replay_registry_prototype import (
    DurableReplayRegistry, NonceScope,
)
from sqlite_ledger_store import SQLiteLedgerStore
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class RuntimeBridgeIntegrationContractReviewTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.registry_path = os.path.join(self.tempdir.name, "bridge.sqlite")
        self.registry = DurableReplayRegistry(self.registry_path)
        self.scope = NonceScope(
            "ranace-issuer", "key-1", "bridge-1111",
            "world-transaction-gate", 1, "nonce-024",
        )
        self.assertEqual(
            self.registry.register_pending(self.scope, expires_at=5000).status,
            "REGISTERED",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def consume_proposal(self, *, proposal_id="proposal-024",
                         receipt_id="receipt-024", digest="payload-024"):
        return self.registry.consume(
            self.scope, receipt_id=receipt_id, payload_digest=digest,
            proposal_id=proposal_id, now=1000,
        )

    def make_runtime(self, name):
        path = os.path.join(self.tempdir.name, name + ".sqlite")
        runtime = WorldRuntime(
            "shanghai-banquet-001",
            {"npc-host": {"current_action": "INTRODUCE_GUESTS"}},
            ledger_store=SQLiteLedgerStore(path),
        )
        return runtime, path

    def make_tx(self, *, transaction_id="runtime-tx-024",
                idempotency_key="runtime-idem-024",
                expected_version=0, value="WAIT_FOR_GUEST"):
        return WorldTransaction(
            transaction_id=transaction_id,
            idempotency_key=idempotency_key,
            world_id="shanghai-banquet-001",
            actor_id="npc-host",
            expected_version=expected_version,
            operations=({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": value,
            },),
            authority_verified=True,
            preconditions_met=True,
        )

    def test_same_runtime_transaction_identity_with_changed_payload_is_called_replay(self):
        runtime, _ = self.make_runtime("same-identity")
        first = runtime.commit(self.make_tx(value="WAIT_FOR_GUEST"))
        self.assertEqual(first.status, CommitStatus.COMMITTED)

        changed = runtime.commit(self.make_tx(value="START_BUSINESS_TALK"))
        # Characterizes a content-binding gap: same tx/idempotency identity is
        # treated as replay even though the operation payload is different.
        self.assertEqual(changed.status, CommitStatus.IDEMPOTENT_REPLAY)
        self.assertEqual(runtime.state["npc-host"]["current_action"], "WAIT_FOR_GUEST")

    def test_proposal_can_be_marked_committed_without_any_runtime_transaction(self):
        self.assertEqual(self.consume_proposal().status, "CONSUMED")
        # No WorldRuntime or Runtime ledger is created in this test.
        result = self.registry.record_runtime_outcome(
            "proposal-024", runtime_status="COMMITTED",
            world_version=777, reasons=(),
        )
        self.assertEqual(result.status, "RECORDED")
        self.assertEqual(self.registry.proposal_state("proposal-024"), "COMMITTED")

    def test_unrelated_runtime_transaction_can_be_claimed_as_proposal_outcome(self):
        self.assertEqual(self.consume_proposal().status, "CONSUMED")
        runtime, _ = self.make_runtime("unrelated-transaction")
        unrelated = runtime.commit(self.make_tx(
            transaction_id="different-runtime-transaction",
            idempotency_key="different-runtime-idem",
            value="UNRELATED_ACTION",
        ))
        self.assertEqual(unrelated.status, CommitStatus.COMMITTED)

        # The registry API receives no runtime transaction ID or ledger proof.
        claimed = self.registry.record_runtime_outcome(
            "proposal-024", runtime_status="COMMITTED",
            world_version=unrelated.world_version,
        )
        self.assertEqual(claimed.status, "RECORDED")
        self.assertEqual(self.registry.proposal_state("proposal-024"), "COMMITTED")

    def test_runtime_commit_can_exist_without_any_bridge_proposal(self):
        runtime, _ = self.make_runtime("orphan-runtime")
        committed = runtime.commit(self.make_tx())
        self.assertEqual(committed.status, CommitStatus.COMMITTED)
        self.assertEqual(self.registry.proposal_count(), 0)
        # Runtime ledger has no proposal_id/receipt_digest cross-reference.
        self.assertEqual(runtime.version, 1)

    def test_runtime_hold_can_be_recorded_as_committed_by_unconstrained_caller(self):
        self.assertEqual(self.consume_proposal().status, "CONSUMED")
        runtime, _ = self.make_runtime("false-commit-outcome")
        held = runtime.commit(self.make_tx(expected_version=9))
        self.assertEqual(held.status, CommitStatus.HOLD)

        # The outcome recorder currently trusts caller-supplied status/version.
        forged = self.registry.record_runtime_outcome(
            "proposal-024", runtime_status="COMMITTED",
            world_version=held.world_version + 100,
        )
        self.assertEqual(forged.status, "RECORDED")
        self.assertEqual(self.registry.proposal_state("proposal-024"), "COMMITTED")


if __name__ == "__main__":
    unittest.main()
