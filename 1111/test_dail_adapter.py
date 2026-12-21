import unittest

from attention_runtime import Constraint, ConstraintKind, PathCandidate
from dail_adapter import DAILFieldContext, GroundingStatus, review_path_grounding


class DAILAdapterTests(unittest.TestCase):
    def test_grounded_path_preserves_unknowns_without_erasing_them(self):
        ctx = DAILFieldContext(
            world_id="shanghai-01",
            world_scope="private banquet, evening",
            relation_facts=("host-invited-player",),
            state_facts=("player-not-yet-seated",),
            unknowns=("guest-private-motive-unknown",),
        )
        path = PathCandidate("p1", "npc1", "observe")
        result = review_path_grounding(path, ctx)
        self.assertEqual(result.status, GroundingStatus.GROUNDED)
        self.assertEqual(result.actor_id, path.actor_id)
        self.assertEqual(result.preserved_unknowns, ("guest-private-motive-unknown",))

    def test_unknown_constraint_reference_holds_path(self):
        ctx = DAILFieldContext("w", "scene")
        result = review_path_grounding(
            PathCandidate("p2", "npc1", "act", required_constraint_ids=("missing",)), ctx
        )
        self.assertEqual(result.status, GroundingStatus.HOLD_UNKNOWN)
        self.assertIn("UNKNOWN_CONSTRAINT_REFERENCE:missing", result.reasons)

    def test_authoritative_constraint_blocks_path(self):
        rule = Constraint("adult-boundary", ConstraintKind.AUTHORITATIVE,
                          "approved world rule", "specific action")
        ctx = DAILFieldContext("w", "scene", constraints=(rule,))
        result = review_path_grounding(
            PathCandidate("p3", "npc1", "act",
                          required_constraint_ids=("adult-boundary",)), ctx
        )
        self.assertEqual(result.status, GroundingStatus.BLOCKED)

    def test_undefined_world_scope_holds(self):
        ctx = DAILFieldContext("", "")
        result = review_path_grounding(PathCandidate("p4", "npc1", "act"), ctx)
        self.assertEqual(result.status, GroundingStatus.HOLD_UNKNOWN)
        self.assertIn("WORLD_SCOPE_UNDERDEFINED", result.reasons)

    def test_context_fingerprint_is_replay_stable(self):
        ctx = DAILFieldContext("w", "scene", relation_facts=("r1",))
        path = PathCandidate("p5", "npc1", "act")
        self.assertEqual(
            review_path_grounding(path, ctx).context_fingerprint,
            review_path_grounding(path, ctx).context_fingerprint,
        )


if __name__ == "__main__":
    unittest.main()
