"""End-to-end equipment cognition walkthrough for the 1111 reference stack.

Synthetic NPC-only scenario. The test validates the handoff contract through
DAIL -> Attention -> RANACE -> Runtime Bridge. It deliberately does NOT call
WorldRuntime.commit(), create a SAVE, or mutate any canonical game state.
"""
import unittest

from attention_runtime import (
    Constraint,
    ConstraintKind,
    PathCandidate,
    run_attention_pulse,
)
from dail_adapter import (
    DAILFieldContext,
    GroundingStatus,
    review_path_grounding,
)
from ranace_executor import (
    AuthorityGrant,
    ExecutionContract,
    GateStatus,
    evaluate_execution_contract,
)
from runtime_bridge import prepare_world_transaction


WORLD_ID = "1111-shanghai-banquet-synthetic"
PATH_ID = "HOST_WAIT_FOR_GUEST_RESPONSE"
GRANT_ID = "GRANT-SCENE-001"
CONTRACT_ID = "CONTRACT-HOST-WAIT-001"
IDEMPOTENCY_KEY = "IDEMPOTENCY-HOST-WAIT-001"


def fixture_path():
    return PathCandidate(
        path_id=PATH_ID,
        actor_id="NPC_HOST",
        intent="Pause the introduction and allow the guest to respond.",
        relevance=5,
        actor_drive=4,
        relation_weight=4,
        world_pressure=2,
        explicit_priority=1,
    )


def fixture_context(*, world_scope="Synthetic Shanghai banquet; NPC host only."):
    return DAILFieldContext(
        world_id=WORLD_ID,
        world_scope=world_scope,
        relation_facts=(
            "HOST invited PLAYER",
            "HOST controls the introduction order",
        ),
        state_facts=(
            "PLAYER has not chosen an action",
            "seating arrangement is observed",
        ),
        unknowns=(
            "reason_for_seating",
            "actual_trust_level",
            "commercial_bottom_line",
        ),
        owners={
            "seating_decision": "NPC_HOST",
            "player_action": "PLAYER",
        },
        constraints=(),
    )


def fixture_grant():
    return AuthorityGrant(
        grant_id=GRANT_ID,
        subject_id="NPC_RUNTIME",
        action_scope="NPC_SOCIAL_ACTION",
        world_id=WORLD_ID,
        valid=True,
        source="Synthetic scenario fixture only; not production authority.",
    )


def fixture_contract():
    return ExecutionContract(
        contract_id=CONTRACT_ID,
        path_id=PATH_ID,
        actor_id="NPC_HOST",
        action_type="NPC_SOCIAL_ACTION",
        owner_id="NPC_HOST",
        executor_id="NPC_RUNTIME",
        capability="npc_dialogue",
        authority_grant_id=GRANT_ID,
        approver_id=None,
        required_approver=False,
        world_id=WORLD_ID,
        preconditions=("host_has_invitation_role", "guest_response_window_open"),
        preconditions_met=True,
        idempotency_key=IDEMPOTENCY_KEY,
    )


def fixture_operations():
    return (
        {
            "entity_id": "NPC_HOST",
            "attribute": "interaction_phase",
            "value": "awaiting_guest_response",
        },
        {
            "entity_id": "SCENE",
            "attribute": "seating_interpretation",
            "value": "UNRESOLVED",
        },
    )


class EquipmentCognitionWalkthroughTests(unittest.TestCase):
    def test_grounded_npc_path_reaches_bridge_without_committing(self):
        path = fixture_path()
        context = fixture_context()
        grounding = review_path_grounding(path, context)

        self.assertEqual(grounding.status, GroundingStatus.GROUNDED)
        self.assertEqual(
            set(grounding.preserved_unknowns),
            {"reason_for_seating", "actual_trust_level", "commercial_bottom_line"},
        )

        # A narrative default is recorded as a prior, not promoted to authority.
        narrative_prior = Constraint(
            constraint_id="SEATING_RANK_ASSUMPTION",
            kind=ConstraintKind.NARRATIVE_DEFAULT,
            source="scene prior",
            scope="A seat does not prove rank or trust.",
        )
        pulse = run_attention_pulse(
            "PULSE-TRAINING-001",
            [path],
            [narrative_prior],
        )
        self.assertEqual(pulse.selected_path_id, PATH_ID)
        self.assertTrue(
            any("RECORDED_NARRATIVE_ATTRACTOR:SEATING_RANK_ASSUMPTION" in reason
                for decision in pulse.decisions for reason in decision.reasons)
        )

        contract = fixture_contract()
        gate = evaluate_execution_contract(
            pulse,
            grounding,
            contract,
            [fixture_grant()],
            available_capabilities={"NPC_RUNTIME": ["npc_dialogue"]},
        )
        self.assertEqual(gate.status, GateStatus.READY)

        bridge = prepare_world_transaction(
            gate,
            contract,
            expected_world_version=0,
            operations=fixture_operations(),
        )
        self.assertTrue(bridge.accepted_for_runtime)
        self.assertIsNotNone(bridge.transaction)
        self.assertEqual(bridge.transaction.expected_version, 0)
        self.assertEqual(bridge.transaction.world_id, WORLD_ID)
        self.assertEqual(len(bridge.transaction.operations), 2)

        # Critical boundary: the test stops at a proposal. No commit, SAVE,
        # player action, or canonical state mutation is performed.
        self.assertTrue(bridge.transaction.authority_verified)
        self.assertTrue(bridge.transaction.preconditions_met)

    def test_undefined_world_scope_holds_and_bridge_rejects(self):
        path = fixture_path()
        grounding = review_path_grounding(path, fixture_context(world_scope=""))
        self.assertEqual(grounding.status, GroundingStatus.HOLD_UNKNOWN)

        pulse = run_attention_pulse("PULSE-UNKNOWN-SCOPE", [path], [])
        gate = evaluate_execution_contract(
            pulse,
            grounding,
            fixture_contract(),
            [fixture_grant()],
            available_capabilities={"NPC_RUNTIME": ["npc_dialogue"]},
        )
        self.assertEqual(gate.status, GateStatus.HOLD)

        bridge = prepare_world_transaction(
            gate,
            fixture_contract(),
            expected_world_version=0,
            operations=fixture_operations(),
        )
        self.assertFalse(bridge.accepted_for_runtime)
        self.assertIsNone(bridge.transaction)
        self.assertIn("EXECUTION_GATE_NOT_READY", bridge.reasons)

    def test_missing_authority_grant_holds_before_bridge(self):
        path = fixture_path()
        grounding = review_path_grounding(path, fixture_context())
        pulse = run_attention_pulse("PULSE-MISSING-GRANT", [path], [])
        contract = fixture_contract()

        gate = evaluate_execution_contract(
            pulse,
            grounding,
            contract,
            [],  # No grant: no implicit authority.
            available_capabilities={"NPC_RUNTIME": ["npc_dialogue"]},
        )
        self.assertEqual(gate.status, GateStatus.HOLD)
        self.assertIn("AUTHORITY_GRANT_UNKNOWN", gate.reasons)

        bridge = prepare_world_transaction(
            gate,
            contract,
            expected_world_version=0,
            operations=fixture_operations(),
        )
        self.assertFalse(bridge.accepted_for_runtime)
        self.assertIsNone(bridge.transaction)



    def test_durable_commit_restart_backup_restore_and_idempotent_retry(self):
        import os
        import tempfile

        from sqlite_ledger_store import SQLiteLedgerStore
        from world_runtime import CommitStatus, WorldRuntime, WorldTransaction

        initial_state = {
            "NPC_HOST": {"interaction_phase": "introducing"},
            "SCENE": {"seating_interpretation": "UNRESOLVED"},
        }
        tx = WorldTransaction(
            transaction_id="DURABLE-HOST-WAIT-001",
            idempotency_key="DURABLE-IDEMPOTENCY-HOST-WAIT-001",
            world_id=WORLD_ID,
            actor_id="NPC_HOST",
            expected_version=0,
            operations=fixture_operations(),
            authority_verified=True,
            preconditions_met=True,
        )

        with tempfile.TemporaryDirectory() as directory:
            database_path = os.path.join(directory, "world.sqlite")
            backup_path = os.path.join(directory, "world-backup.sqlite")
            restored_path = os.path.join(directory, "world-restored.sqlite")

            store = SQLiteLedgerStore(database_path)
            runtime = WorldRuntime(WORLD_ID, initial_state, ledger_store=store)
            committed = runtime.commit(tx)
            self.assertEqual(committed.status, CommitStatus.COMMITTED)
            self.assertEqual(committed.world_version, 2)

            verified, projection, errors = store.verify_and_replay(WORLD_ID)
            self.assertTrue(verified, errors)
            self.assertEqual(
                projection["NPC_HOST"]["interaction_phase"],
                "awaiting_guest_response",
            )

            backup_ok, manifest, backup_errors = store.create_backup(
                backup_path, WORLD_ID
            )
            self.assertTrue(backup_ok, backup_errors)
            self.assertIsNotNone(manifest)

            restored_store, restore_errors = SQLiteLedgerStore.restore_backup(
                backup_path, restored_path, WORLD_ID
            )
            self.assertIsNotNone(restored_store, restore_errors)

            recovered = WorldRuntime(
                WORLD_ID, initial_state, ledger_store=restored_store
            )
            self.assertEqual(recovered.version, 2)
            self.assertEqual(
                recovered.state["SCENE"]["seating_interpretation"],
                "UNRESOLVED",
            )

            replay = recovered.commit(tx)
            self.assertEqual(replay.status, CommitStatus.IDEMPOTENT_REPLAY)
            self.assertEqual(recovered.version, 2)
            self.assertEqual(len(recovered.events), 2)

    def test_save_compiler_emits_source_bound_candidate_and_preserves_unknown(self):
        from save_compiler import (
            CompileStatus,
            SaveRequest,
            SaveType,
            SourceEvidence,
            compile_save,
        )

        source = SourceEvidence(
            ref="SRC-SHANGHAI-001",
            owner="NODE-505",
            route_id="ROUTE-SHANGHAI-TRAINING",
            event_id="EV-HOST-WAIT-001",
            occurred=True,
            valid=True,
            world_time="2026-12-21T09:00:00Z",
            facts=(
                {
                    "entity_id": "NPC_HOST",
                    "attribute": "interaction_phase",
                    "value": "awaiting_guest_response",
                },
            ),
            knowledge_edges=(),
            relation_evidence=(),
        )
        request = SaveRequest(
            save_id="HOT-SHANGHAI-001",
            route_id="ROUTE-SHANGHAI-TRAINING",
            save_type=SaveType.HOT,
            source_owner="NODE-505",
            source_refs=("SRC-SHANGHAI-001",),
            cutoff_world_time="2026-12-21T10:00:00Z",
            unresolved={"unknown": ("reason_for_seating",)},
        )
        result = compile_save(request, (source,))

        self.assertEqual(result.status, CompileStatus.VALID_WITH_UNKNOWN)
        self.assertIsNotNone(result.artifact)
        self.assertEqual(result.artifact["compiler_created_facts"], False)
        self.assertEqual(
            result.artifact["facts"][0]["source_ref"],
            "SRC-SHANGHAI-001",
        )
        self.assertEqual(
            result.artifact["unresolved"]["unknown"],
            ["reason_for_seating"],
        )
        self.assertNotIn("storage_path", result.artifact)

    def test_no_eligible_path_remains_no_op(self):
        pulse = run_attention_pulse("PULSE-NO-OP", [], [])
        self.assertIsNone(pulse.selected_path_id)
        self.assertEqual(pulse.no_op_reason, "NO_ELIGIBLE_PATH")

        path = fixture_path()
        grounding = review_path_grounding(path, fixture_context())
        gate = evaluate_execution_contract(
            pulse,
            grounding,
            fixture_contract(),
            [fixture_grant()],
            available_capabilities={"NPC_RUNTIME": ["npc_dialogue"]},
        )
        self.assertEqual(gate.status, GateStatus.NO_OP)

        bridge = prepare_world_transaction(
            gate,
            fixture_contract(),
            expected_world_version=0,
            operations=fixture_operations(),
        )
        self.assertFalse(bridge.accepted_for_runtime)
        self.assertIsNone(bridge.transaction)


if __name__ == "__main__":
    unittest.main()
