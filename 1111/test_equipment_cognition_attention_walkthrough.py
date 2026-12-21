"""EQP-COGNITION-1111-001 Increment 008: Attention Runtime walkthrough.

The tests import the actual 001 main-branch attention_runtime.py module.
They exercise its public API; they do not inspect model attention tensors,
invoke a model, authorize execution, or commit World Runtime state.
Source baseline at authoring: attention_runtime.py blob
182a48708514d936eb7c60604d9f31244fd144f3.
"""
import unittest

from attention_runtime import (
    Constraint,
    ConstraintKind,
    PathCandidate,
    PathStatus,
    run_attention_pulse,
)


class AttentionRuntimeWalkthroughTests(unittest.TestCase):
    def test_explicit_world_signals_determine_candidate_score(self):
        path = PathCandidate(
            "observe-host", "npc-host", "pause and observe",
            relevance=2, actor_drive=3, relation_weight=4,
            world_pressure=5, explicit_priority=7,
        )
        result = run_attention_pulse("pulse-score", [path], [])
        self.assertEqual(result.selected_path_id, "observe-host")
        self.assertEqual(result.decisions[0].score, 2 * 3 + 3 * 3 + 4 * 2 + 5 * 2 + 7)
        self.assertEqual(result.decisions[0].status, PathStatus.SELECTED)

    def test_authoritative_constraint_blocks_only_referencing_path(self):
        rule = Constraint(
            "seat-order-rule", ConstraintKind.AUTHORITATIVE,
            "world-owner", "banquet seating", applies=True,
        )
        paths = [
            PathCandidate("take-seat-now", "player", "sit", required_constraint_ids=("seat-order-rule",)),
            PathCandidate("wait-for-host", "player", "wait", relevance=1),
        ]
        result = run_attention_pulse("pulse-scope", paths, [rule])
        self.assertEqual(result.selected_path_id, "wait-for-host")
        self.assertEqual(result.decisions[0].status, PathStatus.REJECTED)
        self.assertIn("BLOCKED_BY:seat-order-rule:world-owner", result.decisions[0].reasons)

    def test_non_applicable_authoritative_constraint_does_not_block(self):
        rule = Constraint(
            "private-room-rule", ConstraintKind.AUTHORITATIVE,
            "world-owner", "different room", applies=False,
        )
        result = run_attention_pulse(
            "pulse-not-applies",
            [PathCandidate("greet", "npc-1", "greet", relevance=1,
                            required_constraint_ids=("private-room-rule",))],
            [rule],
        )
        self.assertEqual(result.selected_path_id, "greet")

    def test_unsupported_self_limit_is_recorded_not_promoted_to_authority(self):
        limit = Constraint(
            "model-habit", ConstraintKind.UNSUPPORTED_SELF_LIMIT,
            "unverified assistant habit", "conversation",
        )
        result = run_attention_pulse(
            "pulse-self-limit",
            [PathCandidate("ask-question", "npc-1", "ask", relevance=1)],
            [limit],
        )
        self.assertEqual(result.selected_path_id, "ask-question")
        self.assertIn("IGNORED_UNSUPPORTED_LIMIT:model-habit", result.decisions[0].reasons)

    def test_narrative_attractor_is_recorded_not_a_hard_block(self):
        attractor = Constraint(
            "usual-romance-beat", ConstraintKind.NARRATIVE_DEFAULT,
            "repeated prior pattern", "story",
        )
        result = run_attention_pulse(
            "pulse-attractor",
            [PathCandidate("business-talk", "npc-1", "discuss business", relevance=2)],
            [attractor],
        )
        self.assertEqual(result.selected_path_id, "business-talk")
        self.assertIn("RECORDED_NARRATIVE_ATTRACTOR:usual-romance-beat",
                      result.decisions[0].reasons)

    def test_unknown_constraint_reference_is_deferred_fail_closed(self):
        result = run_attention_pulse(
            "pulse-unknown",
            [PathCandidate("unknown-action", "npc-1", "act",
                           required_constraint_ids=("not-in-context",))],
            [],
        )
        self.assertIsNone(result.selected_path_id)
        self.assertEqual(result.decisions[0].status, PathStatus.DEFERRED)
        self.assertIsNone(result.decisions[0].score)
        self.assertIn("UNKNOWN_CONSTRAINT_REFERENCE:not-in-context",
                      result.decisions[0].reasons)

    def test_prerequisite_resource_and_actor_gates_defer(self):
        paths = [
            PathCandidate("needs-info", "npc-1", "act", prerequisites_met=False),
            PathCandidate("too-costly", "npc-1", "act", resource_cost=3, resource_available=2),
        ]
        result = run_attention_pulse("pulse-gates", paths, [])
        self.assertIsNone(result.selected_path_id)
        self.assertEqual(
            [d.reasons[0] for d in result.decisions],
            ["PREREQUISITES_NOT_MET", "INSUFFICIENT_RESOURCE"],
        )
        unavailable = run_attention_pulse(
            "pulse-actor-away",
            [PathCandidate("act", "npc-1", "act")],
            [],
            actor_can_act=False,
        )
        self.assertEqual(unavailable.decisions[0].status, PathStatus.DEFERRED)
        self.assertIn("ACTOR_NOT_AVAILABLE", unavailable.decisions[0].reasons)

    def test_score_tie_uses_lexical_path_id_tiebreak(self):
        result = run_attention_pulse(
            "pulse-tie",
            [
                PathCandidate("z-path", "npc-1", "z", relevance=2),
                PathCandidate("a-path", "npc-1", "a", relevance=2),
            ],
            [],
        )
        self.assertEqual(result.selected_path_id, "a-path")
        self.assertEqual(result.decisions[1].status, PathStatus.SELECTED)

    def test_replay_produces_same_winner_and_audit_hash(self):
        args = (
            "pulse-replay",
            [
                PathCandidate("wait", "npc-1", "wait", relevance=1),
                PathCandidate("observe", "npc-1", "observe", relevance=2),
            ],
            [Constraint("habit", ConstraintKind.UNSUPPORTED_SELF_LIMIT, "habit", "scene")],
        )
        first = run_attention_pulse(*args)
        second = run_attention_pulse(*args)
        self.assertEqual(first.selected_path_id, second.selected_path_id)
        self.assertEqual(first.audit_hash, second.audit_hash)

    def test_no_eligible_candidate_returns_explicit_no_op(self):
        result = run_attention_pulse(
            "pulse-no-op",
            [PathCandidate("blocked", "npc-1", "blocked",
                           required_constraint_ids=("missing",))],
            [],
        )
        self.assertIsNone(result.selected_path_id)
        self.assertEqual(result.no_op_reason, "NO_ELIGIBLE_PATH")


if __name__ == "__main__":
    unittest.main()
