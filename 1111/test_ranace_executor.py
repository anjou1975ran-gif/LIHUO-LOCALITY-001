import unittest

from attention_runtime import PathCandidate, PathDecision, PathStatus, PulseResult
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import (
    AuthorityGrant, ExecutionContract, GateStatus, evaluate_execution_contract
)


class RANACEExecutorTests(unittest.TestCase):
    def setup_case(self):
        path = PathCandidate("path-1", "npc-1", "greet guest", relevance=1)
        pulse = PulseResult(
            "pulse-1", "path-1",
            [PathDecision("path-1", PathStatus.SELECTED, 3, [])],
            None, "pulse-hash",
        )
        grounding = review_path_grounding(
            path, DAILFieldContext("world-1", "banquet room")
        )
        contract = ExecutionContract(
            contract_id="contract-1", path_id="path-1", actor_id="npc-1",
            action_type="greet", owner_id="world-sim",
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

    def test_valid_contract_is_ready_but_not_executed(self):
        pulse, grounding, contract, grant = self.setup_case()
        result = evaluate_execution_contract(
            pulse, grounding, contract, [grant],
            available_capabilities={"npc-1": ("social-action",)},
        )
        self.assertEqual(result.status, GateStatus.READY)

    def test_missing_authority_holds(self):
        pulse, grounding, contract, _ = self.setup_case()
        result = evaluate_execution_contract(
            pulse, grounding, contract, [],
            available_capabilities={"npc-1": ("social-action",)},
        )
        self.assertEqual(result.status, GateStatus.HOLD)
        self.assertIn("AUTHORITY_GRANT_UNKNOWN", result.reasons)

    def test_wrong_executor_authority_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        wrong = AuthorityGrant("grant-1", "other", "greet", "world-1", True, "policy")
        result = evaluate_execution_contract(
            pulse, grounding, contract, [wrong],
            available_capabilities={"npc-1": ("social-action",)},
        )
        self.assertIn("AUTHORITY_SUBJECT_MISMATCH", result.reasons)

    def test_actor_mismatch_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        bad = ExecutionContract(**{**contract.__dict__, "actor_id": "npc-2"})
        result = evaluate_execution_contract(
            pulse, grounding, bad, [grant],
            available_capabilities={"npc-1": ("social-action",)},
        )
        self.assertIn("CONTRACT_ACTOR_MISMATCH", result.reasons)

    def test_missing_capability_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        result = evaluate_execution_contract(
            pulse, grounding, contract, [grant], available_capabilities={},
        )
        self.assertIn("EXECUTOR_CAPABILITY_NOT_AVAILABLE", result.reasons)

    def test_no_selected_path_is_no_op(self):
        pulse = PulseResult("p", None, [], "NO_ELIGIBLE_PATH", "hash")
        grounding = review_path_grounding(
            PathCandidate("unused", "npc", "idle"),
            DAILFieldContext("w", "scene"),
        )
        result = evaluate_execution_contract(
            pulse, grounding, None, [], available_capabilities={},
        )
        self.assertEqual(result.status, GateStatus.NO_OP)

    def test_duplicate_idempotency_key_holds(self):
        pulse, grounding, contract, grant = self.setup_case()
        result = evaluate_execution_contract(
            pulse, grounding, contract, [grant],
            available_capabilities={"npc-1": ("social-action",)},
            completed_idempotency_keys=("pulse-1:path-1",),
        )
        self.assertIn("DUPLICATE_IDEMPOTENCY_KEY", result.reasons)


if __name__ == "__main__":
    unittest.main()
