"""Walkthrough 008 tests: perception modes and immutable belief history."""
import unittest

from character_knowledge import KnowledgeError
from perception_ledger import PerceptionError, PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC, PRIVATE


class PerceptionLedgerTests(unittest.TestCase):
    def test_direct_perception_requires_authorized_source(self):
        runtime, knowledge = relay_fixture()
        ledger = PerceptionLedger(knowledge)
        direct = ledger.record_perception(
            "player", "p-direct-001", PerceptionMode.DIRECT,
            "The host introduces the player to the room.",
            source_event_id=runtime.events[0].event_id,
            reliability_label="high", uncertainty_label="directly observed",
        )
        self.assertEqual(direct.source_actor_id, "npc-host")
        with self.assertRaisesRegex(PerceptionError, "DIRECT_SOURCE_ACCESS_DENIED"):
            ledger.record_perception(
                "player", "p-private-001", PerceptionMode.DIRECT,
                "The senior guest discloses a private dispute.",
                source_event_id=runtime.events[1].event_id,
            )

    def test_partial_perception_is_not_canonical_fact(self):
        runtime, knowledge = relay_fixture()
        ledger = PerceptionLedger(knowledge)
        partial = ledger.record_perception(
            "player", "p-partial-001", PerceptionMode.PARTIAL,
            "The host appears to pause before introducing the guest.",
            source_event_id=runtime.events[0].event_id,
            reliability_label="medium", uncertainty_label="limited viewpoint",
        )
        self.assertEqual(partial.mode, PerceptionMode.PARTIAL)
        self.assertEqual(knowledge.view_for("player")[0], ())

    def test_hearsay_requires_a_rumor_received_by_actor(self):
        runtime, knowledge = relay_fixture()
        knowledge.observe("npc-host", runtime.events[0].event_id,
                          "player-was-introduced", PUBLIC)
        rumor = knowledge.relay(
            "npc-host", "npc-companion", "player-was-introduced",
            "The host seems to know the new guest quite well.",
            transformation="paraphrase",
            uncertainty_label="second-hand interpretation",
        )
        ledger = PerceptionLedger(knowledge)
        hearsay = ledger.record_perception(
            "npc-companion", "p-hearsay-001", PerceptionMode.HEARSAY,
            rumor.transmitted_claim, source_rumor_id=rumor.rumor_id,
            reliability_label="low", uncertainty_label="second-hand",
        )
        self.assertEqual(hearsay.source_event_id, runtime.events[0].event_id)
        self.assertEqual(hearsay.source_actor_id, "npc-host")
        with self.assertRaisesRegex(PerceptionError, "RUMOR_NOT_RECEIVED_BY_ACTOR"):
            ledger.record_perception(
                "player", "p-fake-hearsay", PerceptionMode.HEARSAY,
                rumor.transmitted_claim, source_rumor_id=rumor.rumor_id,
            )

    def test_inference_requires_actor_owned_evidence(self):
        runtime, knowledge = relay_fixture()
        knowledge.observe("player", runtime.events[0].event_id,
                          "player-was-introduced", PUBLIC)
        ledger = PerceptionLedger(knowledge)
        inferred = ledger.record_perception(
            "player", "p-inference-001", PerceptionMode.INFERENCE,
            "The host may be gauging the guest's social awareness.",
            basis_fact_ids=("player-was-introduced",),
            reliability_label="unverified", uncertainty_label="interpretive",
        )
        self.assertEqual(inferred.mode, PerceptionMode.INFERENCE)
        with self.assertRaisesRegex(PerceptionError, "BASIS_FACT_NOT_KNOWN_BY_ACTOR"):
            ledger.record_perception(
                "player", "p-inference-002", PerceptionMode.INFERENCE,
                "The senior guest distrusts the partner.",
                basis_fact_ids=("senior-guest-private-dispute",),
            )

    def test_belief_revision_appends_without_erasing_prior_version(self):
        runtime, knowledge = relay_fixture()
        knowledge.observe("player", runtime.events[0].event_id,
                          "player-was-introduced", PUBLIC)
        ledger = PerceptionLedger(knowledge)
        p1 = ledger.record_perception(
            "player", "p1", PerceptionMode.PARTIAL,
            "The host pauses briefly before speaking.",
            source_event_id=runtime.events[0].event_id,
            reliability_label="medium", uncertainty_label="partial view",
        )
        first = ledger.create_belief(
            "player", "host-intent", "host-intent-v1",
            "The host may be testing the guest.",
            basis_perception_ids=(p1.perception_id,),
        )
        second = ledger.revise_belief(
            "player", "host-intent", "host-intent-v2",
            "The pause may simply reflect a conversation interruption.",
            supersedes_version_id=first.version_id,
            revision_reason="new direct context changes interpretation",
            basis_fact_ids=("player-was-introduced",),
            basis_perception_ids=(p1.perception_id,),
        )
        history = ledger.belief_history("player", "host-intent")
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0], first)
        self.assertEqual(history[1], second)
        self.assertEqual(second.supersedes_version_id, first.version_id)

    def test_stale_belief_revision_is_rejected(self):
        runtime, knowledge = relay_fixture()
        knowledge.observe("player", runtime.events[0].event_id,
                          "player-was-introduced", PUBLIC)
        ledger = PerceptionLedger(knowledge)
        first = ledger.create_belief(
            "player", "belief-a", "belief-a-v1", "The host is cautious.",
            basis_fact_ids=("player-was-introduced",),
        )
        ledger.revise_belief(
            "player", "belief-a", "belief-a-v2", "The host is merely busy.",
            supersedes_version_id=first.version_id,
            revision_reason="new context",
            basis_fact_ids=("player-was-introduced",),
        )
        with self.assertRaisesRegex(PerceptionError, "STALE_BELIEF_REVISION"):
            ledger.revise_belief(
                "player", "belief-a", "belief-a-v3", "Stale overwrite.",
                supersedes_version_id=first.version_id,
                revision_reason="stale attempt",
                basis_fact_ids=("player-was-introduced",),
            )

    def test_belief_cannot_use_another_characters_perception(self):
        runtime, knowledge = relay_fixture()
        ledger = PerceptionLedger(knowledge)
        ledger.record_perception(
            "npc-host", "host-view", PerceptionMode.DIRECT,
            "The host introduces the player.",
            source_event_id=runtime.events[0].event_id,
        )
        with self.assertRaisesRegex(PerceptionError, "BASIS_PERCEPTION_NOT_OWNED_BY_ACTOR"):
            ledger.create_belief(
                "player", "belief-cross-view", "belief-cross-view-v1",
                "The host has a reason to delay.",
                basis_perception_ids=("host-view",),
            )

    def test_perception_and_belief_layers_do_not_mutate_world_runtime(self):
        runtime, knowledge = relay_fixture()
        before = tuple(runtime.events)
        ledger = PerceptionLedger(knowledge)
        ledger.record_perception(
            "player", "p-direct", PerceptionMode.DIRECT,
            "The host introduces the player.",
            source_event_id=runtime.events[0].event_id,
        )
        ledger.create_belief(
            "player", "b", "b-v1", "The host is cautious.",
            basis_perception_ids=("p-direct",),
        )
        self.assertEqual(tuple(runtime.events), before)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
