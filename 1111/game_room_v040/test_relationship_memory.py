"""Walkthrough 016 tests: append-only relationship assessment revisions."""
import unittest

from perception_ledger import PerceptionLedger, PerceptionMode
from relationship_memory import (
    RelationshipAssessmentHistory, RelationshipEvidenceKind,
    RelationshipHistoryError,
)
from test_information_relay import relay_fixture, PUBLIC


def fixture():
    runtime, knowledge = relay_fixture()
    knowledge.observe("player", runtime.events[0].event_id,
                      "player-was-introduced", PUBLIC)
    perceptions = PerceptionLedger(knowledge)
    perceptions.record_perception(
        "player", "host-ignored-greeting", PerceptionMode.PARTIAL,
        "The host did not acknowledge the greeting.",
        source_event_id=runtime.events[0].event_id,
        reliability_label="medium", uncertainty_label="limited viewpoint",
    )
    history = RelationshipAssessmentHistory(runtime, knowledge, perceptions)
    return runtime, knowledge, perceptions, history


def create(history):
    return history.create(
        version_id="player-host-v1", actor_id="player", counterpart_id="npc-host",
        familiarity=0.3, trust=0.5, respect=0.6, relationship_stakes=0.7,
        confidence=0.5, evidence_kind=RelationshipEvidenceKind.FACT,
        evidence_ref="player-was-introduced", uncertainty_label="initial impression",
    )


class RelationshipMemoryTests(unittest.TestCase):
    def test_revision_appends_new_version_without_overwriting_old(self):
        runtime, knowledge, perceptions, history = fixture()
        first = create(history)
        second = history.revise(
            actor_id="player", counterpart_id="npc-host",
            version_id="player-host-v2", supersedes_version_id=first.version_id,
            revision_reason="The host did not acknowledge the greeting.",
            familiarity=0.3, trust=0.4, respect=0.6, relationship_stakes=0.7,
            confidence=0.4, evidence_kind=RelationshipEvidenceKind.PERCEPTION,
            evidence_ref="host-ignored-greeting",
            uncertainty_label="one ambiguous interaction",
        )
        self.assertEqual(first.version_number, 1)
        self.assertEqual(second.version_number, 2)
        self.assertEqual(history.history_for("player", "npc-host"), (first, second))

    def test_stale_revision_is_rejected(self):
        runtime, knowledge, perceptions, history = fixture()
        first = create(history)
        history.revise(
            actor_id="player", counterpart_id="npc-host",
            version_id="player-host-v2", supersedes_version_id=first.version_id,
            revision_reason="new observation", familiarity=0.3, trust=0.4,
            respect=0.6, relationship_stakes=0.7, confidence=0.4,
            evidence_kind=RelationshipEvidenceKind.PERCEPTION,
            evidence_ref="host-ignored-greeting", uncertainty_label="uncertain",
        )
        with self.assertRaisesRegex(RelationshipHistoryError, "STALE_RELATIONSHIP_REVISION"):
            history.revise(
                actor_id="player", counterpart_id="npc-host",
                version_id="player-host-v3", supersedes_version_id=first.version_id,
                revision_reason="stale write", familiarity=0.3, trust=0.2,
                respect=0.6, relationship_stakes=0.7, confidence=0.3,
                evidence_kind=RelationshipEvidenceKind.FACT,
                evidence_ref="player-was-introduced", uncertainty_label="uncertain",
            )

    def test_private_or_unknown_evidence_cannot_support_revision(self):
        runtime, knowledge, perceptions, history = fixture()
        first = create(history)
        with self.assertRaisesRegex(RelationshipHistoryError, "FACT_NOT_KNOWN_BY_ACTOR"):
            history.revise(
                actor_id="player", counterpart_id="npc-host",
                version_id="player-host-v2", supersedes_version_id=first.version_id,
                revision_reason="unsupported private fact", familiarity=0.3, trust=0.1,
                respect=0.6, relationship_stakes=0.7, confidence=0.2,
                evidence_kind=RelationshipEvidenceKind.FACT,
                evidence_ref="senior-guest-private-dispute", uncertainty_label="unknown",
            )

    def test_relationship_versions_are_not_shared_with_counterpart(self):
        runtime, knowledge, perceptions, history = fixture()
        create(history)
        self.assertIsNone(history.current_for("npc-host", "player"))
        self.assertEqual(history.history_for("npc-host", "player"), ())

    def test_uncertainty_and_revision_reason_are_preserved(self):
        runtime, knowledge, perceptions, history = fixture()
        first = create(history)
        second = history.revise(
            actor_id="player", counterpart_id="npc-host",
            version_id="player-host-v2", supersedes_version_id=first.version_id,
            revision_reason="A single ignored greeting may have several explanations.",
            familiarity=0.3, trust=0.45, respect=0.6, relationship_stakes=0.7,
            confidence=0.3, evidence_kind=RelationshipEvidenceKind.PERCEPTION,
            evidence_ref="host-ignored-greeting",
            uncertainty_label="ambiguous; do not infer hostility",
        )
        self.assertEqual(second.uncertainty_label, "ambiguous; do not infer hostility")
        self.assertIn("several explanations", second.revision_reason)

    def test_missing_revision_reason_is_rejected(self):
        runtime, knowledge, perceptions, history = fixture()
        first = create(history)
        with self.assertRaisesRegex(RelationshipHistoryError, "REVISION_REASON_REQUIRED"):
            history.revise(
                actor_id="player", counterpart_id="npc-host",
                version_id="player-host-v2", supersedes_version_id=first.version_id,
                revision_reason=" ", familiarity=0.3, trust=0.4, respect=0.6,
                relationship_stakes=0.7, confidence=0.4,
                evidence_kind=RelationshipEvidenceKind.FACT,
                evidence_ref="player-was-introduced", uncertainty_label="uncertain",
            )

    def test_score_ranges_are_enforced(self):
        runtime, knowledge, perceptions, history = fixture()
        with self.assertRaisesRegex(RelationshipHistoryError, "RELATIONSHIP_SCORE_OUT_OF_RANGE"):
            history.create(
                version_id="invalid", actor_id="player", counterpart_id="npc-host",
                familiarity=0.3, trust=1.5, respect=0.6, relationship_stakes=0.7,
                confidence=0.5, evidence_kind=RelationshipEvidenceKind.FACT,
                evidence_ref="player-was-introduced", uncertainty_label="invalid",
            )

    def test_history_is_read_only_and_does_not_mutate_runtime_or_evidence(self):
        runtime, knowledge, perceptions, history = fixture()
        first = create(history)
        events = tuple(runtime.events)
        known = knowledge.view_for("player")
        perception = perceptions.perceptions_for("player")
        history.current_for("player", "npc-host")
        history.history_for("player", "npc-host")
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(knowledge.view_for("player"), known)
        self.assertEqual(perceptions.perceptions_for("player"), perception)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
