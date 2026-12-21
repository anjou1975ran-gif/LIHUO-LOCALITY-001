"""Actual source walkthrough for AI殺很大 V0.4 Shanghai banquet.

Imports the exact game-room source snapshot under game_room_v040/, not the
separate locality prototype modules. Scenario is non-canonical and no SAVE.
"""
import os
import sys
import unittest

GAME_ROOM_SOURCE = os.path.join(os.path.dirname(__file__), "game_room_v040")
if GAME_ROOM_SOURCE not in sys.path:
    sys.path.insert(0, GAME_ROOM_SOURCE)

from attention_runtime import Constraint, PathCandidate, run_attention_pulse
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import (
    AuthorityGrant, ExecutionContract, evaluate_execution_contract,
)
from runtime_bridge import prepare_world_transaction
from world_runtime import CommitStatus, WorldRuntime


class ShanghaiBanquetFirstPulseWalkthroughTests(unittest.TestCase):
    WORLD_ID = "shanghai-banquet-host-review-001"

    def test_guest_waits_for_host_then_host_independently_responds(self):
        # WORLD / RELATION / STATE / UNKNOWN / OWNER / CONSTRAINT
        context = DAILFieldContext(
            world_id=self.WORLD_ID,
            world_scope="private business banquet in Shanghai; invitation-only room",
            relation_facts=(
                "host-invited-player-through-mutual-acquaintance",
                "host-controls-introduction-order",
                "senior-guest-protects-existing-business-position",
                "young-partner-seeks-independent-opportunities",
                "companion-hostess-has-own-work-goals-and-refusal-right",
            ),
            state_facts=(
                "player-has-entered-room",
                "host-is-greeting-player",
                "some-guests-are-already-seated",
                "first-round-conversation-has-not-started",
            ),
            unknowns=(
                "exact-seat-assignment-unknown",
                "full-seating-plan-unknown",
                "companion-preferred-seat-unknown",
                "commercial-bottom-line-unknown",
                "other-guests-private-motives-unknown",
            ),
            owners={
                "player-action": "player",
                "banquet-seating": "host",
                "companion-work-and-position": "companion",
                "world-state": "world-runtime",
            },
            constraints=(),
        )

        player_path = PathCandidate(
            path_id="player-wait-for-host-cue",
            actor_id="player",
            intent="accept greeting and wait for the host to indicate the next step",
            relevance=4, actor_drive=3, relation_weight=4,
            world_pressure=2, explicit_priority=1,
        )
        player_grounding = review_path_grounding(player_path, context)
        self.assertEqual(player_grounding.status.value, "GROUNDED")
        self.assertEqual(
            player_grounding.preserved_unknowns, context.unknowns
        )

        player_pulse = run_attention_pulse(
            "banquet-player-pulse-001", [player_path], context.constraints
        )
        self.assertEqual(
            player_pulse.selected_path_id, "player-wait-for-host-cue"
        )
        player_contract = ExecutionContract(
            contract_id="banquet-contract-player-001",
            path_id=player_path.path_id,
            actor_id="player",
            action_type="wait-for-host-cue",
            owner_id="player",
            executor_id="player",
            capability="social-approach",
            authority_grant_id="grant-player-invitation",
            approver_id=None,
            required_approver=False,
            world_id=self.WORLD_ID,
            preconditions=("invitation-valid", "player-at-entry"),
            preconditions_met=True,
            idempotency_key="banquet-player-wait-001",
        )
        player_grant = AuthorityGrant(
            grant_id="grant-player-invitation",
            subject_id="player",
            action_scope="wait-for-host-cue",
            world_id=self.WORLD_ID,
            valid=True,
            source="scenario-invitation-fixture",
        )
        player_gate = evaluate_execution_contract(
            player_pulse, player_grounding, player_contract, [player_grant],
            available_capabilities={"player": ("social-approach",)},
        )
        self.assertEqual(player_gate.status.value, "READY_FOR_RUNTIME")
        player_bridge = prepare_world_transaction(
            player_gate, player_contract, expected_world_version=0,
            operations=({
                "entity_id": "player",
                "attribute": "position",
                "event_type": "PLAYER_WAITING_FOR_HOST_CUE",
                "value": "waiting-near-host",
            },),
        )
        self.assertTrue(player_bridge.accepted_for_runtime)

        runtime = WorldRuntime(
            self.WORLD_ID,
            {
                "player": {"position": "entry-threshold"},
                "npc-host": {"current_action": "greeting-new-guest"},
                "npc-senior-guest": {"seat_status": "seated"},
                "npc-young-partner": {"seat_status": "seated"},
                "npc-companion": {"current_activity": "observing-room"},
            },
        )
        first_commit = runtime.commit(player_bridge.transaction)
        self.assertEqual(first_commit.status, CommitStatus.COMMITTED)

        # NPC's next PATH is its own decision, not a forced player reward.
        host_context = DAILFieldContext(
            world_id=self.WORLD_ID,
            world_scope="same banquet room; host controls introductions and seating",
            relation_facts=context.relation_facts,
            state_facts=(
                "player-is-waiting-near-host",
                "host-is-responsible-for-seating-and-introductions",
                "senior-guest-is-already-seated",
                "young-partner-is-already-seated",
                "companion-is-observing-and-not-yet-assigned-a-seat",
            ),
            unknowns=context.unknowns,
            owners=context.owners,
            constraints=(),
        )
        host_path = PathCandidate(
            path_id="host-asks-new-guest-to-wait",
            actor_id="npc-host",
            intent="acknowledge the new guest and ask them to wait while introductions are arranged",
            relevance=4, actor_drive=4, relation_weight=4,
            world_pressure=3, explicit_priority=1,
        )
        host_grounding = review_path_grounding(host_path, host_context)
        self.assertEqual(host_grounding.status.value, "GROUNDED")
        host_pulse = run_attention_pulse(
            "banquet-host-pulse-001", [host_path], host_context.constraints
        )
        self.assertEqual(
            host_pulse.selected_path_id, "host-asks-new-guest-to-wait"
        )
        host_contract = ExecutionContract(
            contract_id="banquet-contract-host-001",
            path_id=host_path.path_id,
            actor_id="npc-host",
            action_type="acknowledge-and-hold-guest",
            owner_id="banquet-host",
            executor_id="npc-host",
            capability="social-hosting",
            authority_grant_id="grant-host-seating",
            approver_id=None,
            required_approver=False,
            world_id=self.WORLD_ID,
            preconditions=("host-present", "player-waiting"),
            preconditions_met=True,
            idempotency_key="banquet-host-wait-001",
        )
        host_grant = AuthorityGrant(
            grant_id="grant-host-seating",
            subject_id="npc-host",
            action_scope="acknowledge-and-hold-guest",
            world_id=self.WORLD_ID,
            valid=True,
            source="scenario-host-role-fixture",
        )
        host_gate = evaluate_execution_contract(
            host_pulse, host_grounding, host_contract, [host_grant],
            available_capabilities={"npc-host": ("social-hosting",)},
        )
        self.assertEqual(host_gate.status.value, "READY_FOR_RUNTIME")
        host_bridge = prepare_world_transaction(
            host_gate, host_contract, expected_world_version=runtime.version,
            operations=({
                "entity_id": "npc-host",
                "attribute": "current_action",
                "event_type": "HOST_ASKS_GUEST_TO_WAIT",
                "value": "arrange-introductions-before-seating",
            },),
        )
        self.assertTrue(host_bridge.accepted_for_runtime)
        second_commit = runtime.commit(host_bridge.transaction)
        self.assertEqual(second_commit.status, CommitStatus.COMMITTED)

        # The host has not yet assigned seats; companion retains agency.
        self.assertEqual(runtime.state["player"]["position"], "waiting-near-host")
        self.assertEqual(
            runtime.state["npc-host"]["current_action"],
            "arrange-introductions-before-seating",
        )
        self.assertEqual(
            runtime.state["npc-companion"]["current_activity"], "observing-room"
        )
        self.assertNotIn("seat_id", runtime.state["player"])
        self.assertEqual(runtime.version, 2)
        self.assertEqual(len(runtime.events), 2)
        self.assertTrue(runtime.verify_ledger()[0])
        self.assertIn("companion-preferred-seat-unknown", host_grounding.preserved_unknowns)


if __name__ == "__main__":
    unittest.main()
