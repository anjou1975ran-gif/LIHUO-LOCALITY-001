"""Walkthrough 025 tests: evidence lineage, repeated relays, and source independence."""
import unittest

from character_knowledge import CharacterKnowledgeLedger, FactSourcePolicy, Visibility
from evidence_lineage import (
    CorroborationError, EvidenceLineageLedger, IndependenceStatus,
)
from test_character_knowledge import make_world


CLAIM = "The host has a particular interest in the new guest."


def shared_origin_fixture():
    runtime, _ = make_world()
    source = runtime.events[0].event_id
    knowledge = CharacterKnowledgeLedger(runtime, (
        FactSourcePolicy(
            source, "player-was-introduced", "host-introduces-player-to-room",
            Visibility.PUBLIC,
            authorized_relays=(
                ("npc-host", "player"),
                ("npc-host", "npc-companion"),
                ("npc-host", "npc-senior-guest"),
                ("npc-companion", "player"),
                ("npc-senior-guest", "player"),
            ),
        ),
    ))
    root = knowledge.observe(
        "npc-host", source, "player-was-introduced",
        "host-introduces-player-to-room",
    )
    direct = knowledge.relay(
        "npc-host", "player", "player-was-introduced", CLAIM,
        transformation="paraphrase", uncertainty_label="host interpretation",
    )
    companion = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced", CLAIM,
        transformation="paraphrase", uncertainty_label="host interpretation",
    )
    senior = knowledge.relay(
        "npc-host", "npc-senior-guest", "player-was-introduced", CLAIM,
        transformation="paraphrase", uncertainty_label="host interpretation",
    )
    from_companion = knowledge.relay_rumor(
        "npc-companion", "player", companion.rumor_id,
        companion.transmitted_claim,
    )
    from_senior = knowledge.relay_rumor(
        "npc-senior-guest", "player", senior.rumor_id,
        senior.transmitted_claim,
    )
    return runtime, knowledge, root, (direct, from_companion, from_senior), EvidenceLineageLedger(runtime, knowledge)


def independent_origin_fixture():
    runtime, _ = make_world()
    source = runtime.events[0].event_id
    knowledge = CharacterKnowledgeLedger(runtime, (
        FactSourcePolicy(
            source, "player-was-introduced", "host-introduces-player-to-room",
            Visibility.PUBLIC,
            authorized_relays=(
                ("npc-companion", "player"),
                ("npc-senior-guest", "player"),
            ),
        ),
    ))
    companion_observation = knowledge.observe(
        "npc-companion", source, "player-was-introduced",
        "host-introduces-player-to-room",
    )
    senior_observation = knowledge.observe(
        "npc-senior-guest", source, "player-was-introduced",
        "host-introduces-player-to-room",
    )
    companion_rumor = knowledge.relay(
        "npc-companion", "player", "player-was-introduced", CLAIM,
        transformation="paraphrase", uncertainty_label="companion interpretation",
    )
    senior_rumor = knowledge.relay(
        "npc-senior-guest", "player", "player-was-introduced", CLAIM,
        transformation="paraphrase", uncertainty_label="senior guest interpretation",
    )
    return runtime, knowledge, (companion_observation, senior_observation), (
        companion_rumor, senior_rumor
    ), EvidenceLineageLedger(runtime, knowledge)


class EvidenceLineageTests(unittest.TestCase):
    def test_three_reports_from_one_original_message_count_as_one_origin(self):
        runtime, knowledge, root, rumors, ledger = shared_origin_fixture()
        items = tuple(
            ledger.add_rumor(
                holder_id="player", rumor_id=rumor.rumor_id, claim_id="claim-025",
                shared_interest_group_id="host-inner-circle",
            )
            for rumor in rumors
        )
        report = ledger.assess(
            actor_id="player", claim_id="claim-025",
            evidence_ids=tuple(item.evidence_id for item in items),
        )
        self.assertEqual(report.evidence_count, 3)
        self.assertEqual(report.unique_root_observation_count, 1)
        self.assertEqual(report.unique_origin_source_count, 1)
        self.assertEqual(report.independence_status, IndependenceStatus.DEPENDENT_ECHO)
        self.assertEqual(report.truth_status, "UNRESOLVED")

    def test_independent_observation_roots_are_distinguished(self):
        runtime, knowledge, observations, rumors, ledger = independent_origin_fixture()
        items = tuple(
            ledger.add_rumor(
                holder_id="player", rumor_id=rumor.rumor_id, claim_id="claim-025",
            )
            for rumor in rumors
        )
        report = ledger.assess(
            actor_id="player", claim_id="claim-025",
            evidence_ids=tuple(item.evidence_id for item in items),
        )
        self.assertEqual(report.unique_root_observation_count, 2)
        self.assertEqual(report.unique_origin_source_count, 2)
        self.assertEqual(
            report.independence_status,
            IndependenceStatus.MULTIPLE_ORIGINS_UNVERIFIED,
        )
        self.assertEqual(report.truth_status, "UNRESOLVED")

    def test_shared_interest_group_marks_correlation_risk_not_falsehood(self):
        runtime, knowledge, observations, rumors, ledger = independent_origin_fixture()
        items = tuple(
            ledger.add_rumor(
                holder_id="player", rumor_id=rumor.rumor_id, claim_id="claim-025",
                shared_interest_group_id="same-business-consortium",
            )
            for rumor in rumors
        )
        report = ledger.assess(
            actor_id="player", claim_id="claim-025",
            evidence_ids=tuple(item.evidence_id for item in items),
        )
        self.assertEqual(
            report.independence_status,
            IndependenceStatus.POTENTIALLY_CORRELATED,
        )
        self.assertEqual(report.shared_interest_groups, ("same-business-consortium",))
        self.assertEqual(report.truth_status, "UNRESOLVED")

    def test_relay_chain_and_root_observation_are_preserved(self):
        runtime, knowledge, root, rumors, ledger = shared_origin_fixture()
        item = ledger.add_rumor(
            holder_id="player", rumor_id=rumors[1].rumor_id, claim_id="claim-025",
        )
        self.assertEqual(item.root_observation_id, root.observation_id)
        self.assertEqual(item.root_source_actor_id, "npc-host")
        self.assertEqual(item.relay_chain, ("npc-host", "npc-companion", "player"))

    def test_evidence_must_be_owned_by_assessing_actor(self):
        runtime, knowledge, root, rumors, ledger = shared_origin_fixture()
        ledger.add_rumor(
            holder_id="player", rumor_id=rumors[0].rumor_id, claim_id="claim-025",
        )
        with self.assertRaisesRegex(CorroborationError, "EVIDENCE_NOT_REGISTERED_FOR_ACTOR"):
            ledger.assess(
                actor_id="npc-host", claim_id="claim-025",
                evidence_ids=(rumors[0].rumor_id,),
            )

    def test_duplicate_evidence_reference_is_rejected(self):
        runtime, knowledge, root, rumors, ledger = shared_origin_fixture()
        ledger.add_rumor(
            holder_id="player", rumor_id=rumors[0].rumor_id, claim_id="claim-025",
        )
        with self.assertRaisesRegex(CorroborationError, "DUPLICATE_EVIDENCE_REFERENCE"):
            ledger.assess(
                actor_id="player", claim_id="claim-025",
                evidence_ids=(rumors[0].rumor_id, rumors[0].rumor_id),
            )

    def test_evidence_claim_mismatch_is_rejected(self):
        runtime, knowledge, root, rumors, ledger = shared_origin_fixture()
        ledger.add_rumor(
            holder_id="player", rumor_id=rumors[0].rumor_id, claim_id="claim-A",
        )
        with self.assertRaisesRegex(CorroborationError, "EVIDENCE_CLAIM_MISMATCH"):
            ledger.assess(
                actor_id="player", claim_id="claim-B",
                evidence_ids=(rumors[0].rumor_id,),
            )

    def test_lineage_assessment_does_not_mutate_world_or_knowledge(self):
        runtime, knowledge, root, rumors, ledger = shared_origin_fixture()
        events_before = tuple(runtime.events)
        player_rumors_before = knowledge.rumors_for("player")
        ledger.add_rumor(
            holder_id="player", rumor_id=rumors[0].rumor_id, claim_id="claim-025",
        )
        report = ledger.assess(
            actor_id="player", claim_id="claim-025",
            evidence_ids=(rumors[0].rumor_id,),
        )
        self.assertEqual(report.truth_status, "UNRESOLVED")
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual(knowledge.rumors_for("player"), player_rumors_before)
        self.assertTrue(knowledge.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
