"""Equipment cognition walkthrough for the DAIL adapter.

These tests exercise the real DAIL adapter and its exact imported
Attention Runtime types in the isolated 001 repository. They do not
simulate a Host deployment or grant action authority.
"""
import unittest

from attention_runtime import Constraint, ConstraintKind, PathCandidate
from dail_adapter import DAILFieldContext, GroundingStatus, review_path_grounding


class DAILEquipmentWalkthroughTests(unittest.TestCase):
    def test_shanghai_scene_is_grounded_and_unknowns_are_preserved(self):
        context = DAILFieldContext(
            world_id="shanghai-banquet-fixture-001",
            world_scope="private banquet room; player has just arrived; no seat chosen",
            relation_facts=(
                "host-invited-player",
                "host-controls-introductions",
                "guests-have-distinct-interests",
            ),
            state_facts=(
                "player-not-yet-seated",
                "first-introduction-not-completed",
            ),
            unknowns=(
                "reason_for_seating",
                "actual_trust_level",
                "commercial_bottom_line",
                "guest_private_motive",
            ),
            owners={"world_state": "1111-runtime", "player_choice": "player"},
        )
        path = PathCandidate(
            "HOST-WAIT-FOR-GUEST-RESPONSE",
            "npc-host-zhou",
            "pause_before_continuing_introduction",
        )
        result = review_path_grounding(path, context)
        self.assertEqual(result.status, GroundingStatus.GROUNDED)
        self.assertEqual(result.actor_id, "npc-host-zhou")
        self.assertEqual(result.preserved_unknowns, context.unknowns)
        self.assertEqual(result.reasons, ())

    def test_missing_world_scope_fails_closed(self):
        context = DAILFieldContext(
            world_id="shanghai-banquet-fixture-001",
            world_scope="   ",
        )
        result = review_path_grounding(
            PathCandidate("P-WAIT", "npc-host-zhou", "wait"), context
        )
        self.assertEqual(result.status, GroundingStatus.HOLD_UNKNOWN)
        self.assertIn("WORLD_SCOPE_UNDERDEFINED", result.reasons)

    def test_unknown_constraint_reference_fails_closed(self):
        context = DAILFieldContext(
            world_id="shanghai-banquet-fixture-001",
            world_scope="private banquet",
        )
        result = review_path_grounding(
            PathCandidate(
                "P-INTRODUCE",
                "npc-host-zhou",
                "introduce_player",
                required_constraint_ids=("unresolved-introduction-rule",),
            ),
            context,
        )
        self.assertEqual(result.status, GroundingStatus.HOLD_UNKNOWN)
        self.assertIn(
            "UNKNOWN_CONSTRAINT_REFERENCE:unresolved-introduction-rule",
            result.reasons,
        )

    def test_applicable_authoritative_constraint_blocks_referenced_path(self):
        rule = Constraint(
            "player-choice-required",
            ConstraintKind.AUTHORITATIVE,
            "synthetic fixture governance rule",
            "player-controlled seating decision",
            applies=True,
        )
        context = DAILFieldContext(
            "shanghai-banquet-fixture-001",
            "private banquet",
            constraints=(rule,),
        )
        result = review_path_grounding(
            PathCandidate(
                "P-CHOOSE-SEAT-FOR-PLAYER",
                "npc-host-zhou",
                "choose_player_seat",
                required_constraint_ids=("player-choice-required",),
            ),
            context,
        )
        self.assertEqual(result.status, GroundingStatus.BLOCKED)
        self.assertIn("AUTHORITATIVE_CONSTRAINT:player-choice-required", result.reasons)

    def test_unreferenced_authoritative_constraint_does_not_block_other_path(self):
        rule = Constraint(
            "player-choice-required",
            ConstraintKind.AUTHORITATIVE,
            "synthetic fixture governance rule",
            "player-controlled seating decision",
            applies=True,
        )
        context = DAILFieldContext(
            "shanghai-banquet-fixture-001",
            "private banquet",
            constraints=(rule,),
        )
        result = review_path_grounding(
            PathCandidate("P-OBSERVE", "npc-host-zhou", "wait_and_observe"),
            context,
        )
        self.assertEqual(result.status, GroundingStatus.GROUNDED)

    def test_owner_mapping_is_fingerprinted_but_not_authorized_by_dail(self):
        path = PathCandidate("P-WAIT", "npc-host-zhou", "wait")
        without_owner = DAILFieldContext(
            "shanghai-banquet-fixture-001",
            "private banquet",
            unknowns=("actual_owner_unknown",),
        )
        with_owner = DAILFieldContext(
            "shanghai-banquet-fixture-001",
            "private banquet",
            unknowns=("actual_owner_unknown",),
            owners={"world_state": "1111-runtime"},
        )
        a = review_path_grounding(path, without_owner)
        b = review_path_grounding(path, with_owner)
        self.assertEqual(a.status, GroundingStatus.GROUNDED)
        self.assertEqual(b.status, GroundingStatus.GROUNDED)
        self.assertNotEqual(a.context_fingerprint, b.context_fingerprint)
        # DAIL records owner context; RANACE remains responsible for the
        # execution contract, grants, capabilities and approver checks.

    def test_fingerprint_is_replay_stable(self):
        context = DAILFieldContext(
            "shanghai-banquet-fixture-001",
            "private banquet",
            relation_facts=("host-invited-player",),
            state_facts=("player-not-yet-seated",),
            unknowns=("actual_trust_level",),
        )
        path = PathCandidate("P-WAIT", "npc-host-zhou", "wait")
        first = review_path_grounding(path, context)
        second = review_path_grounding(path, context)
        self.assertEqual(first.context_fingerprint, second.context_fingerprint)


if __name__ == "__main__":
    unittest.main()
