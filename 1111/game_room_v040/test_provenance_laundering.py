"""Walkthrough 026 tests: prevent rumor-to-direct-perception laundering."""
import unittest

from perception_ledger import PerceptionError, PerceptionLedger, PerceptionMode
from test_information_relay import relay_fixture, PUBLIC


def laundering_fixture():
    runtime, knowledge = relay_fixture()
    root = knowledge.observe(
        "npc-host", runtime.events[0].event_id, "player-was-introduced", PUBLIC
    )
    first = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced",
        "The host seems especially interested in the new guest.",
        transformation="paraphrase",
        uncertainty_label="host interpretation; unverified",
    )
    second = knowledge.relay_rumor(
        "npc-companion", "player", first.rumor_id, first.transmitted_claim,
    )
    return runtime, knowledge, root, first, second, PerceptionLedger(knowledge)


class ProvenanceLaunderingTests(unittest.TestCase):
    def test_rumor_cannot_be_relabelled_as_direct_observation(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        with self.assertRaisesRegex(
            PerceptionError, "DIRECT_CONTENT_NOT_CANONICAL_SOURCE_CLAIM"
        ):
            ledger.record_perception(
                "player", "laundered-rumor-as-direct", PerceptionMode.DIRECT,
                second.transmitted_claim,
                source_event_id=runtime.events[0].event_id,
                reliability_label="high", uncertainty_label="directly observed",
            )

    def test_direct_perception_must_match_the_canonical_source_claim(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        direct = ledger.record_perception(
            "player", "valid-direct-claim", PerceptionMode.DIRECT, PUBLIC,
            source_event_id=runtime.events[0].event_id,
            reliability_label="high", uncertainty_label="source-bound canonical claim",
        )
        self.assertEqual(direct.content, PUBLIC)
        self.assertIsNone(direct.root_observation_id)

    def test_partial_perception_remains_uncertain_and_is_not_a_direct_fact(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        partial = ledger.record_perception(
            "player", "partial-impression", PerceptionMode.PARTIAL,
            "The host may have shown unusual interest in the guest.",
            source_event_id=runtime.events[0].event_id,
            reliability_label="low", uncertainty_label="subjective partial impression",
        )
        self.assertEqual(partial.mode, PerceptionMode.PARTIAL)
        self.assertNotEqual(partial.content, PUBLIC)
        self.assertEqual(knowledge.view_for("player")[0], ())

    def test_hearsay_preserves_root_observation_and_full_relay_chain(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        hearsay = ledger.record_perception(
            "player", "proper-hearsay-chain", PerceptionMode.HEARSAY,
            second.transmitted_claim, source_rumor_id=second.rumor_id,
            reliability_label="low", uncertainty_label="two-hop rumor",
        )
        self.assertEqual(hearsay.root_observation_id, root.observation_id)
        self.assertEqual(hearsay.relay_chain, ("npc-host", "npc-companion", "player"))
        self.assertEqual(hearsay.source_actor_id, "npc-host")

    def test_hearsay_cannot_drop_rumor_reference_and_claim_event_as_origin(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        with self.assertRaisesRegex(
            PerceptionError, "HEARSAY_REQUIRES_RECEIVED_RUMOR"
        ):
            ledger.record_perception(
                "player", "fake-hearsay-without-rumor-ref", PerceptionMode.HEARSAY,
                second.transmitted_claim,
                source_event_id=runtime.events[0].event_id,
            )

    def test_partial_and_inference_modes_cannot_claim_a_rumor_as_direct_source(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        for mode in (PerceptionMode.PARTIAL, PerceptionMode.INFERENCE):
            with self.assertRaises(PerceptionError):
                ledger.record_perception(
                    "player", f"invalid-{mode.value}", mode,
                    second.transmitted_claim,
                    source_event_id=runtime.events[0].event_id,
                    source_rumor_id=second.rumor_id,
                )

    def test_unauthorized_actor_cannot_create_direct_perception_from_private_event(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        with self.assertRaisesRegex(PerceptionError, "DIRECT_SOURCE_ACCESS_DENIED"):
            ledger.record_perception(
                "player", "private-event-fabrication", PerceptionMode.DIRECT,
                "senior-guest-discloses-business-dispute-to-host",
                source_event_id=runtime.events[1].event_id,
            )

    def test_rejected_laundering_does_not_mutate_world_or_knowledge(self):
        runtime, knowledge, root, first, second, ledger = laundering_fixture()
        events = tuple(runtime.events)
        rumors = knowledge.rumors_for("player")
        with self.assertRaises(PerceptionError):
            ledger.record_perception(
                "player", "failed-laundering", PerceptionMode.DIRECT,
                second.transmitted_claim,
                source_event_id=runtime.events[0].event_id,
            )
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(knowledge.rumors_for("player"), rumors)
        self.assertTrue(knowledge.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
