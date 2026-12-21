"""Walkthrough 018 tests: controlled rumor forwarding and provenance preservation."""
import unittest

from character_knowledge import KnowledgeError
from test_information_relay import relay_fixture, PUBLIC


def rumor_fixture():
    runtime, knowledge = relay_fixture()
    source = runtime.events[0].event_id
    knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
    rumor = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced",
        "The host seems especially interested in the new guest.",
        transformation="paraphrase",
        uncertainty_label="first-hand interpretation; not verified",
    )
    return runtime, knowledge, source, rumor


class ControlledRumorForwardingTests(unittest.TestCase):
    def test_exact_forward_preserves_claim_uncertainty_and_original_source(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        forwarded = knowledge.relay_rumor(
            "npc-companion", "player", rumor.rumor_id, rumor.transmitted_claim,
            transformation="exact",
        )
        self.assertEqual(forwarded.transmitted_claim, rumor.transmitted_claim)
        self.assertEqual(forwarded.uncertainty_label, rumor.uncertainty_label)
        self.assertEqual(forwarded.original_source_event_id, source)
        self.assertEqual(forwarded.parent_observation_id, rumor.parent_observation_id)
        self.assertEqual(forwarded.parent_rumor_id, rumor.rumor_id)
        self.assertEqual(forwarded.relay_chain, ("npc-host", "npc-companion", "player"))
        self.assertEqual(forwarded.hop_count, 2)
        self.assertEqual(forwarded.transformation_chain, ("paraphrase", "exact-forward"))

    def test_forwarded_rumor_never_becomes_verified_fact(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        knowledge.relay_rumor(
            "npc-companion", "player", rumor.rumor_id, rumor.transmitted_claim,
        )
        self.assertEqual(knowledge.view_for("player")[0], ())
        self.assertEqual(len(knowledge.rumors_for("player")), 1)

    def test_second_hop_paraphrase_appends_transformation_and_uncertainty(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        forwarded = knowledge.relay_rumor(
            "npc-companion", "player", rumor.rumor_id,
            "The host may have a particular interest in the guest.",
            transformation="paraphrase",
            uncertainty_label="second-hand paraphrase; meaning may have shifted",
        )
        self.assertEqual(forwarded.transformation_chain,
                         ("paraphrase", "paraphrase"))
        self.assertEqual(forwarded.uncertainty_label,
                         "second-hand paraphrase; meaning may have shifted")
        self.assertEqual(forwarded.relay_chain, ("npc-host", "npc-companion", "player"))

    def test_each_forwarding_hop_requires_explicit_authorization(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_RELAY_NOT_AUTHORIZED"):
            knowledge.relay_rumor(
                "npc-companion", "npc-senior-guest", rumor.rumor_id,
                rumor.transmitted_claim,
            )
        self.assertEqual(knowledge.rumors_for("npc-senior-guest"), ())

    def test_relay_cycle_is_rejected(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        forwarded = knowledge.relay_rumor(
            "npc-companion", "player", rumor.rumor_id, rumor.transmitted_claim,
        )
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_RELAY_CYCLE_DETECTED"):
            knowledge.relay_rumor(
                "player", "npc-host", forwarded.rumor_id, forwarded.transmitted_claim,
            )

    def test_exact_forward_cannot_change_claim_or_uncertainty(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_FORWARD_CLAIM_MISMATCH"):
            knowledge.relay_rumor(
                "npc-companion", "player", rumor.rumor_id,
                "The host secretly promised the guest a contract.",
            )
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_FORWARD_UNCERTAINTY_MISMATCH"):
            knowledge.relay_rumor(
                "npc-companion", "player", rumor.rumor_id,
                rumor.transmitted_claim, uncertainty_label="verified",
            )

    def test_unknown_rumor_cannot_be_forwarded(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_NOT_RECEIVED_BY_RELAY_ACTOR"):
            knowledge.relay_rumor(
                "npc-senior-guest", "player", rumor.rumor_id,
                rumor.transmitted_claim,
            )

    def test_forwarding_is_append_only_and_does_not_mutate_runtime_or_source(self):
        runtime, knowledge, source, rumor = rumor_fixture()
        events = tuple(runtime.events)
        parent_before = knowledge.rumors_for("npc-companion")
        forwarded = knowledge.relay_rumor(
            "npc-companion", "player", rumor.rumor_id, rumor.transmitted_claim,
        )
        self.assertEqual(knowledge.rumors_for("npc-companion"), parent_before)
        self.assertEqual(knowledge.rumors_for("player"), (forwarded,))
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(runtime.version, 2)


if __name__ == "__main__":
    unittest.main()
