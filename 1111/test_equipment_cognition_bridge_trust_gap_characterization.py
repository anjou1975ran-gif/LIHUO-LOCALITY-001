"""Increment 014 characterization fixtures for Bridge trust-boundary findings.

These tests intentionally document current prototype acceptance gaps. They
must not be interpreted as desired policy or production security assurance.
No durable store or formal world is used.
"""
import unittest

from ranace_executor import ExecutionContract, ExecutionGateResult, GateStatus
from runtime_bridge import prepare_world_transaction
from world_runtime import CommitStatus, WorldRuntime


class BridgeTrustBoundaryCharacterizationTests(unittest.TestCase):
    def setUp(self):
        self.contract = ExecutionContract(
            contract_id="contract-boundary-1", path_id="path-wait",
            actor_id="npc-host", action_type="wait-for-guest",
            owner_id="world-owner", executor_id="npc-host",
            capability="social-action", authority_grant_id="grant-1",
            approver_id=None, required_approver=False,
            world_id="shanghai-banquet-001",
            preconditions=("host-present",), preconditions_met=True,
            idempotency_key="idem-boundary-1",
        )
        self.ready_gate = ExecutionGateResult(
            self.contract.contract_id, GateStatus.READY, (), "unverified-gate-hash"
        )
        self.valid_ops = ({
            "entity_id": "npc-host", "attribute": "current_action",
            "event_type": "NPC_ACTION_SELECTED", "value": "WAIT_FOR_GUEST",
        },)

    def test_characterize_unrelated_operations_are_currently_accepted(self):
        unrelated = ({
            "entity_id": "npc-host", "attribute": "admin_flag",
            "event_type": "UNRELATED_ADMIN_OPERATION", "value": True,
        },)
        result = prepare_world_transaction(
            self.ready_gate, self.contract, expected_world_version=0,
            operations=unrelated,
        )
        self.assertTrue(result.accepted_for_runtime)
        self.assertEqual(
            result.transaction.operations[0]["event_type"],
            "UNRELATED_ADMIN_OPERATION",
        )

    def test_characterize_unattested_caller_constructed_ready_gate_is_accepted(self):
        forged = ExecutionGateResult(
            self.contract.contract_id, GateStatus.READY, (),
            "caller-created-without-provenance",
        )
        result = prepare_world_transaction(
            forged, self.contract, expected_world_version=0,
            operations=self.valid_ops,
        )
        self.assertTrue(result.accepted_for_runtime)

    def test_world_runtime_final_version_check_holds_stale_proposal(self):
        runtime = WorldRuntime(
            "shanghai-banquet-001",
            {"npc-host": {"current_action": "INTRODUCE_GUESTS"}},
        )
        proposal = prepare_world_transaction(
            self.ready_gate, self.contract, expected_world_version=5,
            operations=self.valid_ops,
        )
        self.assertTrue(proposal.accepted_for_runtime)
        result = runtime.commit(proposal.transaction)
        self.assertEqual(result.status, CommitStatus.HOLD)
        self.assertIn("WORLD_VERSION_CONFLICT", result.reasons)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.events, ())

    def test_bridge_still_rejects_non_ready_gate(self):
        hold = ExecutionGateResult(
            self.contract.contract_id, GateStatus.HOLD, ("missing-authority",), "hold-hash"
        )
        result = prepare_world_transaction(
            hold, self.contract, expected_world_version=0,
            operations=self.valid_ops,
        )
        self.assertFalse(result.accepted_for_runtime)
        self.assertIsNone(result.transaction)
        self.assertIn("EXECUTION_GATE_NOT_READY", result.reasons)


if __name__ == "__main__":
    unittest.main()
