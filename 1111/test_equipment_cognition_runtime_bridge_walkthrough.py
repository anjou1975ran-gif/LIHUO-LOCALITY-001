"""EQP-COGNITION-1111-001 Increment 010: Runtime Bridge walkthrough.

Tests import the actual 001 main-branch runtime_bridge.py implementation.
They verify proposal construction and fail-closed handoff only. No transaction
is committed and no durable ledger or SAVE is changed.
Source baseline at authoring: runtime_bridge.py blob
c67614b3ec79df7fc8cd4f5a278c6d5129a39b8c.
"""
import unittest

from ranace_executor import ExecutionContract, ExecutionGateResult, GateStatus
from runtime_bridge import prepare_world_transaction
from world_runtime import WorldRuntime


class RuntimeBridgeWalkthroughTests(unittest.TestCase):
    def setUp(self):
        self.contract = ExecutionContract(
            contract_id="contract-bridge-1", path_id="path-1", actor_id="npc-host",
            action_type="wait-for-guest", owner_id="world-owner",
            executor_id="npc-host", capability="social-action",
            authority_grant_id="grant-1", approver_id=None,
            required_approver=False, world_id="shanghai-banquet-001",
            preconditions=("guest-arrived",), preconditions_met=True,
            idempotency_key="pulse-1:path-1",
        )
        self.gate = ExecutionGateResult(
            "contract-bridge-1", GateStatus.READY, (), "gate-audit-hash"
        )
        self.operations = (
            {
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "NPC_ACTION_SELECTED",
                "value": "wait-for-guest",
            },
        )

    def test_ready_matching_contract_builds_transaction_proposal(self):
        result = prepare_world_transaction(
            self.gate, self.contract, expected_world_version=4,
            operations=self.operations,
        )
        self.assertTrue(result.accepted_for_runtime)
        self.assertEqual(result.reasons, ())
        self.assertIsNotNone(result.transaction)
        tx = result.transaction
        self.assertEqual(tx.transaction_id, self.contract.contract_id)
        self.assertEqual(tx.idempotency_key, self.contract.idempotency_key)
        self.assertEqual(tx.world_id, self.contract.world_id)
        self.assertEqual(tx.actor_id, self.contract.actor_id)
        self.assertEqual(tx.expected_version, 4)
        self.assertEqual(tx.operations, self.operations)
        self.assertTrue(tx.authority_verified)
        self.assertTrue(tx.preconditions_met)

    def test_non_ready_gate_fails_closed(self):
        gate = ExecutionGateResult(
            self.contract.contract_id, GateStatus.HOLD, ("missing-grant",), "hold-hash"
        )
        result = prepare_world_transaction(
            gate, self.contract, expected_world_version=0,
            operations=self.operations,
        )
        self.assertFalse(result.accepted_for_runtime)
        self.assertIsNone(result.transaction)
        self.assertIn("EXECUTION_GATE_NOT_READY", result.reasons)

    def test_contract_id_mismatch_fails_closed(self):
        gate = ExecutionGateResult("other-contract", GateStatus.READY, (), "hash")
        result = prepare_world_transaction(
            gate, self.contract, expected_world_version=0,
            operations=self.operations,
        )
        self.assertFalse(result.accepted_for_runtime)
        self.assertIn("GATE_CONTRACT_ID_MISMATCH", result.reasons)

    def test_false_preconditions_fails_closed(self):
        bad = ExecutionContract(**{
            **self.contract.__dict__, "preconditions_met": False
        })
        result = prepare_world_transaction(
            self.gate, bad, expected_world_version=0,
            operations=self.operations,
        )
        self.assertFalse(result.accepted_for_runtime)
        self.assertIn("CONTRACT_PRECONDITIONS_NOT_MET", result.reasons)

    def test_empty_operations_fails_closed(self):
        result = prepare_world_transaction(
            self.gate, self.contract, expected_world_version=0, operations=()
        )
        self.assertFalse(result.accepted_for_runtime)
        self.assertIsNone(result.transaction)
        self.assertIn("NO_WORLD_OPERATIONS", result.reasons)

    def test_multiple_bridge_failures_are_all_reported(self):
        bad_gate = ExecutionGateResult("wrong", GateStatus.HOLD, (), "hash")
        bad_contract = ExecutionContract(**{
            **self.contract.__dict__, "preconditions_met": False
        })
        result = prepare_world_transaction(
            bad_gate, bad_contract, expected_world_version=0, operations=()
        )
        self.assertFalse(result.accepted_for_runtime)
        self.assertEqual(
            set(result.reasons),
            {
                "EXECUTION_GATE_NOT_READY",
                "GATE_CONTRACT_ID_MISMATCH",
                "CONTRACT_PRECONDITIONS_NOT_MET",
                "NO_WORLD_OPERATIONS",
            },
        )

    def test_expected_version_and_operation_payload_are_preserved(self):
        source_op = dict(self.operations[0])
        result = prepare_world_transaction(
            self.gate, self.contract, expected_world_version=27,
            operations=(source_op,),
        )
        source_op["value"] = "mutated-after-prepare"
        self.assertTrue(result.accepted_for_runtime)
        self.assertEqual(result.transaction.expected_version, 27)
        self.assertEqual(result.transaction.operations[0]["value"], "wait-for-guest")

    def test_bridge_prepares_but_does_not_commit_world_state(self):
        runtime = WorldRuntime(
            "shanghai-banquet-001",
            {"npc-host": {"current_action": "greet-arrivals"}},
        )
        before_state = runtime.state
        before_hash = runtime.state_hash
        result = prepare_world_transaction(
            self.gate, self.contract, expected_world_version=runtime.version,
            operations=self.operations,
        )
        self.assertTrue(result.accepted_for_runtime)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.events, ())
        self.assertEqual(runtime.state, before_state)
        self.assertEqual(runtime.state_hash, before_hash)


if __name__ == "__main__":
    unittest.main()
