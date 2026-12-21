"""EQP-COGNITION-1111-001 Increment 011: complete proposal-chain walkthrough.

Uses actual 001 modules for DAIL grounding, Attention selection, RANACE
execution gating and Runtime Bridge proposal construction. No WorldRuntime
commit is invoked. Two characterization tests intentionally expose current
prototype trust-boundary gaps; they do not endorse those behaviors.
"""
import unittest

from attention_runtime import (
    Constraint, ConstraintKind, PathCandidate, run_attention_pulse,
)
from dail_adapter import DAILFieldContext, GroundingStatus, review_path_grounding
from ranace_executor import (
    AuthorityGrant, ExecutionContract, GateStatus, evaluate_execution_contract,
)
from runtime_bridge import prepare_world_transaction
from world_runtime import WorldRuntime


class FullProposalChainWalkthroughTests(unittest.TestCase):
    def build_case(self, *, world_scope="Shanghai private banquet room"):
        path = PathCandidate(
            "host-wait-for-guest", "npc-host", "pause introductions and wait",
            relevance=3, actor_drive=2, relation_weight=3,
            world_pressure=2, explicit_priority=1,
        )
        context = DAILFieldContext(
            world_id="shanghai-banquet-001",
            world_scope=world_scope,
            relation_facts=("host-invited-player", "host-controls-introduction-order"),
            state_facts=("player-not-yet-seated", "first-introduction-pending"),
            unknowns=("guest-private-motive-unknown", "commercial-bottom-line-unknown"),
            owners={"world_state": "world-owner", "player_choice": "player"},
        )
        grounding = review_path_grounding(path, context)
        pulse = run_attention_pulse("pulse-shanghai-001", [path], context.constraints)
        contract = ExecutionContract(
            contract_id="contract-shanghai-001",
            path_id=path.path_id,
            actor_id=path.actor_id,
            action_type="wait-for-guest",
            owner_id="world-owner",
            executor_id="npc-host",
            capability="social-action",
            authority_grant_id="grant-shanghai-001",
            approver_id=None,
            required_approver=False,
            world_id="shanghai-banquet-001",
            preconditions=("host-present", "introduction-not-complete"),
            preconditions_met=True,
            idempotency_key="pulse-shanghai-001:host-wait-for-guest",
        )
        grant = AuthorityGrant(
            "grant-shanghai-001", "npc-host", "wait-for-guest",
            "shanghai-banquet-001", True, "fixture-world-policy",
        )
        return path, context, grounding, pulse, contract, grant

    def run_gate(self, pulse, grounding, contract, grants):
        return evaluate_execution_contract(
            pulse, grounding, contract, grants,
            available_capabilities={"npc-host": ("social-action",)},
        )

    def operations(self):
        return ({
            "entity_id": "npc-host",
            "attribute": "current_action",
            "event_type": "NPC_ACTION_SELECTED",
            "value": "WAIT_FOR_GUEST",
        },)

    def test_complete_grounded_path_to_bridge_proposal_without_commit(self):
        _, _, grounding, pulse, contract, grant = self.build_case()
        self.assertEqual(grounding.status, GroundingStatus.GROUNDED)
        self.assertEqual(pulse.selected_path_id, contract.path_id)

        gate = self.run_gate(pulse, grounding, contract, [grant])
        self.assertEqual(gate.status, GateStatus.READY)

        runtime = WorldRuntime(
            "shanghai-banquet-001",
            {"npc-host": {"current_action": "INTRODUCE_GUESTS"}},
        )
        before_state, before_hash = runtime.state, runtime.state_hash
        bridge = prepare_world_transaction(
            gate, contract, expected_world_version=runtime.version,
            operations=self.operations(),
        )
        self.assertTrue(bridge.accepted_for_runtime)
        self.assertIsNotNone(bridge.transaction)
        self.assertEqual(runtime.version, 0)
        self.assertEqual(runtime.events, ())
        self.assertEqual(runtime.state, before_state)
        self.assertEqual(runtime.state_hash, before_hash)

    def test_unknown_world_scope_stops_before_bridge(self):
        _, _, grounding, pulse, contract, grant = self.build_case(world_scope="")
        self.assertEqual(grounding.status, GroundingStatus.HOLD_UNKNOWN)
        gate = self.run_gate(pulse, grounding, contract, [grant])
        self.assertEqual(gate.status, GateStatus.HOLD)
        bridge = prepare_world_transaction(
            gate, contract, expected_world_version=0, operations=self.operations()
        )
        self.assertFalse(bridge.accepted_for_runtime)
        self.assertIsNone(bridge.transaction)

    def test_missing_grant_stops_before_bridge(self):
        _, _, grounding, pulse, contract, _ = self.build_case()
        gate = self.run_gate(pulse, grounding, contract, [])
        self.assertEqual(gate.status, GateStatus.HOLD)
        self.assertIn("AUTHORITY_GRANT_UNKNOWN", gate.reasons)
        bridge = prepare_world_transaction(
            gate, contract, expected_world_version=0, operations=self.operations()
        )
        self.assertFalse(bridge.accepted_for_runtime)

    def test_wrong_action_scope_stops_before_bridge(self):
        _, _, grounding, pulse, contract, grant = self.build_case()
        wrong = AuthorityGrant(
            grant.grant_id, grant.subject_id, "delete-world",
            grant.world_id, True, grant.source,
        )
        gate = self.run_gate(pulse, grounding, contract, [wrong])
        self.assertEqual(gate.status, GateStatus.HOLD)
        self.assertIn("AUTHORITY_SCOPE_MISMATCH", gate.reasons)
        bridge = prepare_world_transaction(
            gate, contract, expected_world_version=0, operations=self.operations()
        )
        self.assertFalse(bridge.accepted_for_runtime)

    def test_characterization_bridge_does_not_bind_operations_to_contract_action(self):
        _, _, grounding, pulse, contract, grant = self.build_case()
        gate = self.run_gate(pulse, grounding, contract, [grant])
        self.assertEqual(gate.status, GateStatus.READY)
        unrelated_operations = ({
            "entity_id": "npc-host",
            "attribute": "admin_status",
            "event_type": "UNRELATED_ADMIN_CHANGE",
            "value": "disabled",
        },)
        bridge = prepare_world_transaction(
            gate, contract, expected_world_version=0,
            operations=unrelated_operations,
        )
        # Characterizes a missing binding in the current prototype.
        self.assertTrue(bridge.accepted_for_runtime)
        self.assertEqual(
            bridge.transaction.operations[0]["event_type"], "UNRELATED_ADMIN_CHANGE"
        )

    def test_characterization_bridge_trusts_caller_constructed_ready_gate(self):
        _, _, grounding, pulse, contract, grant = self.build_case()
        valid_gate = self.run_gate(pulse, grounding, contract, [grant])
        self.assertEqual(valid_gate.status, GateStatus.READY)
        forged_gate = type(valid_gate)(
            contract.contract_id, GateStatus.READY, (), "caller-supplied-unverified-hash"
        )
        bridge = prepare_world_transaction(
            forged_gate, contract, expected_world_version=0,
            operations=self.operations(),
        )
        # Characterizes the in-process trust assumption; no signature is checked.
        self.assertTrue(bridge.accepted_for_runtime)


if __name__ == "__main__":
    unittest.main()
