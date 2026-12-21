import unittest
from attention_runtime import (
    Constraint, ConstraintKind, PathCandidate, PathStatus, run_attention_pulse
)


class AttentionRuntimeTests(unittest.TestCase):
    def test_unsupported_self_limit_does_not_close_path(self):
        result = run_attention_pulse(
            "p1",
            [PathCandidate("A", "npc1", "approach", relevance=2, actor_drive=3)],
            [Constraint("x", ConstraintKind.UNSUPPORTED_SELF_LIMIT, "model habit", "scene")],
        )
        self.assertEqual(result.selected_path_id, "A")
        self.assertIn("IGNORED_UNSUPPORTED_LIMIT:x", result.decisions[0].reasons)

    def test_authoritative_constraint_blocks_only_referenced_path(self):
        paths = [
            PathCandidate("A", "npc1", "blocked", required_constraint_ids=("law",)),
            PathCandidate("B", "npc1", "other", relevance=1),
        ]
        result = run_attention_pulse(
            "p2", paths,
            [Constraint("law", ConstraintKind.AUTHORITATIVE, "world rule", "scope")],
        )
        self.assertEqual(result.selected_path_id, "B")
        self.assertEqual(result.decisions[0].status, PathStatus.REJECTED)

    def test_old_narrative_attractor_does_not_block_other_path(self):
        result = run_attention_pulse(
            "p3", [PathCandidate("A", "npc1", "new move", relevance=2)],
            [Constraint("old", ConstraintKind.NARRATIVE_DEFAULT, "repeated beat", "scene")],
        )
        self.assertEqual(result.selected_path_id, "A")
        self.assertIn("RECORDED_NARRATIVE_ATTRACTOR:old", result.decisions[0].reasons)

    def test_unknown_constraint_reference_fails_closed(self):
        result = run_attention_pulse(
            "p_unknown",
            [PathCandidate("A", "npc1", "uncertain", required_constraint_ids=("missing",))],
            [],
        )
        self.assertIsNone(result.selected_path_id)
        self.assertEqual(result.decisions[0].status, PathStatus.DEFERRED)
        self.assertIn("UNKNOWN_CONSTRAINT_REFERENCE:missing", result.decisions[0].reasons)

    def test_legitimate_no_op(self):
        result = run_attention_pulse("p4", [], [])
        self.assertIsNone(result.selected_path_id)
        self.assertEqual(result.no_op_reason, "NO_ELIGIBLE_PATH")

    def test_deterministic_replay(self):
        args = ("p5", [PathCandidate("B", "n", "b", relevance=2),
                       PathCandidate("A", "n", "a", relevance=2)], [])
        first = run_attention_pulse(*args)
        second = run_attention_pulse(*args)
        self.assertEqual(first.selected_path_id, second.selected_path_id)
        self.assertEqual(first.audit_hash, second.audit_hash)


if __name__ == "__main__":
    unittest.main()
