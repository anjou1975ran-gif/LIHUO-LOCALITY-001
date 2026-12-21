import unittest

from ranace_executor import ExecutionContract, ExecutionGateResult, GateStatus
from runtime_bridge import prepare_world_transaction
from world_runtime import WorldRuntime, CommitStatus


class RuntimeBridgeTests(unittest.TestCase):
    def setUp(self):
        self.contract = ExecutionContract(
            contract_id="c1", path_id="p1", actor_id="npc1",
            action_type="set-mood", owner_id="world-owner",
            executor_id="npc1", capability="state-write",
            authority_grant_id="g1", approver_id=None,
            required_approver=False, world_id="w1",
            preconditions=("npc-present",), preconditions_met=True,
            idempotency_key="pulse1:p1",
        )
        self.gate = ExecutionGateResult("c1", GateStatus.READY, (), "gate-hash")
        self.ops = ({"entity_id": "npc1", "attribute": "mood",
                     "event_type": "MOOD_CHANGED", "value": "thoughtful"},)

    def test_ready_gate_prepares_transaction_then_runtime_commits(self):
        bridge = prepare_world_transaction(
            self.gate, self.contract, expected_world_version=0, operations=self.ops
        )
        self.assertTrue(bridge.accepted_for_runtime)
        runtime = WorldRuntime("w1")
        result = runtime.commit(bridge.transaction)
        self.assertEqual(result.status, CommitStatus.COMMITTED)

    def test_non_ready_gate_cannot_prepare(self):
        bad_gate = ExecutionGateResult("c1", GateStatus.HOLD, ("missing",), "hash")
        bridge = prepare_world_transaction(
            bad_gate, self.contract, expected_world_version=0, operations=self.ops
        )
        self.assertFalse(bridge.accepted_for_runtime)
        self.assertIsNone(bridge.transaction)

    def test_gate_contract_mismatch_rejected(self):
        bad_gate = ExecutionGateResult("other", GateStatus.READY, (), "hash")
        bridge = prepare_world_transaction(
            bad_gate, self.contract, expected_world_version=0, operations=self.ops
        )
        self.assertIn("GATE_CONTRACT_ID_MISMATCH", bridge.reasons)


if __name__ == "__main__":
    unittest.main()
