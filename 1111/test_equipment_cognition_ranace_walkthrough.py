"""EQP-COGNITION-1111-001 Increment 009: RANACE Executor walkthrough.

Tests import the actual 001 main-branch ranace_executor.py implementation.
The gate is tested as a contract validator only: no world transaction is
committed and no external authority is created by these fixtures.
Source baseline at authoring: ranace_executor.py blob
4022cba67d992c81dbcb8e726baee8ecd7363cae.
"""
import unittest

from attention_runtime import PathCandidate, PathDecision, PathStatus, PulseResult
from dail_adapter import DAILFieldContext, GroundingStatus, review_path_grounding
from ranace_executor import (
    AuthorityGrant,
    ExecutionContract,
    GateStatus,
    evaluate_execution_contract,
)


class RANACEExecutorWalkthroughTests(unittest.TestCase):
    def setup_case(self):
        path = PathCandidate("path-1", "npc-1", "greet guest", relevance=1)
        pulse = PulseResult(
            "pulse-1", "path-1",
            [PathDecision("path-1", PathStatus.SELECTED, 3, [])],
            None, "pulse-hash",
        )
        grounding = review_path_grounding(
            path, DAILFieldContext("world-1", "Shanghai banquet room")
        )
        contract = ExecutionContract(
            contract_id="contract-1", path_id="path-1", actor_id="npc-1",
            action_type="greet", owner_id="world-owner",
            executor_id="npc-1", capability="social-action",
            authority_grant_id="grant-1", approver_id=None,
            required_approver=False, world_id="world-1",
            preconditions=("actor-present",), preconditions_met=True,
            idempotency_key="pulse-1:path-1",
        )
        grant = AuthorityGrant(
            "grant-1", "npc-1", "greet", "world-1", True, "world-policy"
        )
        return pulse, grounding, contract, grant

    def evaluate(self, pulse, grounding, contract, grants, capabilities=None, **kwargs):
        return evaluate_execution_contract(
            pulse, grounding, contract, grants,
            available_capabilities=(
                {"npc-1": ("social-action",)} if capabilities is None else capabilities
            ),
            **kwargs,
        )

    def test_matching_grant_and_capability_returns_ready_only(self):
        pulse, grounding, contract, grant = self.setup_case()
        result = self.evaluate(pulse, grounding, contract, [grant])
        self.assertEqual(result.status, GateStatus.READY)
        self.assertEqual(result.contract_id, "contract-1")

    def test_unknown_grant_holds(self):
        pulse, grounding, contract, _ = self.setup_case()
        result = self.evaluate(pulse, grounding, contract, [])
        self.assertEqual(result.status, GateStatus.HOLD)
        self.assertIn("AUTHORITY_GRANT_UNKNOWN", result.reasons)

    def test_invalid_grant_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        invalid = AuthorityGrant(
            grant.grant_id, grant.subject_id, grant.action_scope,
            grant.world_id, False, grant.source,
        )
        result = self.evaluate(pulse, grounding, contract, [invalid])
        self.assertIn("AUTHORITY_GRANT_NOT_VALID", result.reasons)

    def test_wrong_executor_world_and_action_scope_hold(self):
        pulse, grounding, contract, _ = self.setup_case()
        wrong = AuthorityGrant("grant-1", "someone-else", "write", "world-2", True, "policy")
        result = self.evaluate(pulse, grounding, contract, [wrong])
        self.assertIn("AUTHORITY_SUBJECT_MISMATCH", result.reasons)
        self.assertIn("AUTHORITY_WORLD_MISMATCH", result.reasons)
        self.assertIn("AUTHORITY_SCOPE_MISMATCH", result.reasons)

    def test_wildcard_action_scope_is_accepted_when_other_fields_match(self):
        pulse, grounding, contract, grant = self.setup_case()
        wildcard = AuthorityGrant(
            grant.grant_id, grant.subject_id, "*", grant.world_id, True, grant.source
        )
        result = self.evaluate(pulse, grounding, contract, [wildcard])
        self.assertEqual(result.status, GateStatus.READY)

    def test_missing_capability_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        result = self.evaluate(pulse, grounding, contract, [grant], capabilities={})
        self.assertIn("EXECUTOR_CAPABILITY_NOT_AVAILABLE", result.reasons)

    def test_required_approver_must_be_present(self):
        pulse, grounding, contract, grant = self.setup_case()
        required = ExecutionContract(**{
            **contract.__dict__, "required_approver": True, "approver_id": None
        })
        result = self.evaluate(pulse, grounding, required, [grant])
        self.assertIn("APPROVER_REQUIRED", result.reasons)

    def test_owner_executor_capability_and_idempotency_fields_are_required(self):
        pulse, grounding, contract, grant = self.setup_case()
        bad = ExecutionContract(**{
            **contract.__dict__,
            "owner_id": "",
            "executor_id": "",
            "capability": "",
            "idempotency_key": "",
        })
        result = self.evaluate(pulse, grounding, bad, [grant], capabilities={})
        for reason in (
            "OWNER_MISSING", "EXECUTOR_MISSING", "CAPABILITY_MISSING",
            "IDEMPOTENCY_KEY_MISSING",
        ):
            self.assertIn(reason, result.reasons)

    def test_false_precondition_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        bad = ExecutionContract(**{**contract.__dict__, "preconditions_met": False})
        result = self.evaluate(pulse, grounding, bad, [grant])
        self.assertIn("PRECONDITIONS_NOT_MET", result.reasons)

    def test_completed_idempotency_key_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        result = self.evaluate(
            pulse, grounding, contract, [grant],
            completed_idempotency_keys=(contract.idempotency_key,),
        )
        self.assertIn("DUPLICATE_IDEMPOTENCY_KEY", result.reasons)

    def test_pulse_grounding_path_mismatch_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        wrong_grounding = review_path_grounding(
            PathCandidate("different-path", "npc-1", "greet"),
            DAILFieldContext("world-1", "banquet room"),
        )
        result = self.evaluate(pulse, wrong_grounding, contract, [grant])
        self.assertEqual(result.status, GateStatus.HOLD)
        self.assertIn("PULSE_GROUNDING_PATH_MISMATCH", result.reasons)

    def test_unknown_grounding_holds_and_blocked_grounding_rejects(self):
        pulse, grounding, contract, grant = self.setup_case()
        unknown = review_path_grounding(
            PathCandidate("path-1", "npc-1", "greet"),
            DAILFieldContext("", ""),
        )
        held = self.evaluate(pulse, unknown, contract, [grant])
        self.assertEqual(held.status, GateStatus.HOLD)

        from attention_runtime import Constraint, ConstraintKind
        blocked = review_path_grounding(
            PathCandidate("path-1", "npc-1", "greet",
                          required_constraint_ids=("rule",)),
            DAILFieldContext(
                "world-1", "banquet room",
                constraints=(Constraint(
                    "rule", ConstraintKind.AUTHORITATIVE,
                    "world-owner", "greeting", applies=True,
                ),),
            ),
        )
        rejected = self.evaluate(pulse, blocked, contract, [grant])
        self.assertEqual(rejected.status, GateStatus.REJECTED)

    def test_no_selected_path_is_no_op(self):
        pulse, grounding, contract, grant = self.setup_case()
        no_op = PulseResult("pulse-empty", None, [], "NO_ELIGIBLE_PATH", "no-op-hash")
        result = self.evaluate(no_op, grounding, None, [])
        self.assertEqual(result.status, GateStatus.NO_OP)
        self.assertIsNone(result.contract_id)

    def test_gate_audit_hash_is_replay_stable(self):
        pulse, grounding, contract, grant = self.setup_case()
        first = self.evaluate(pulse, grounding, contract, [grant])
        second = self.evaluate(pulse, grounding, contract, [grant])
        self.assertEqual(first.status, second.status)
        self.assertEqual(first.audit_hash, second.audit_hash)


if __name__ == "__main__":
    unittest.main()
