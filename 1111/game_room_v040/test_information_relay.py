"""Walkthrough 007 tests: controlled information forwarding and rumor provenance."""
import unittest

from character_knowledge import (
    CharacterKnowledgeLedger,
    FactSourcePolicy,
    KnowledgeError,
    Visibility,
)
from test_character_knowledge import make_world


PUBLIC = "host-introduces-player-to-room"
PRIVATE = "senior-guest-discloses-business-dispute-to-host"


def relay_fixture():
    runtime, _ = make_world()
    ledger = CharacterKnowledgeLedger(runtime, (
        FactSourcePolicy(
            runtime.events[0].event_id,
            "player-was-introduced",
            PUBLIC,
            Visibility.PUBLIC,
            authorized_relays=(
                ("npc-host", "npc-companion"),
                ("npc-companion", "player"),
            ),
        ),
        FactSourcePolicy(
            runtime.events[1].event_id,
            "senior-guest-private-dispute",
            PRIVATE,
            Visibility.PRIVATE,
            authorized_observers=("npc-senior-guest", "npc-host"),
            authorized_relays=(),
        ),
    ))
    return runtime, ledger


class InformationRelayTests(unittest.TestCase):
    def test_exact_relay_preserves_original_source_and_parent_chain(self):
        runtime, ledger = relay_fixture()
        public_event = runtime.events[0].event_id
        first = ledger.observe("npc-host", public_event, "player-was-introduced", PUBLIC)
        second = ledger.relay("npc-host", "npc-companion", "player-was-introduced", PUBLIC)
        third = ledger.relay("npc-companion", "player", "player-was-introduced", PUBLIC)
        self.assertEqual(second.relayed_by, "npc-host")
        self.assertEqual(second.source_event_id, public_event)
        self.assertEqual(second.parent_observation_id, first.observation_id)
        self.assertEqual(third.relayed_by, "npc-companion")
        self.assertEqual(third.parent_observation_id, second.observation_id)
        self.assertEqual(ledger.view_for("player")[0][0].claim, PUBLIC)

    def test_private_fact_cannot_be_relayed_without_explicit_relay_grant(self):
        runtime, ledger = relay_fixture()
        private_event = runtime.events[1].event_id
        ledger.observe("npc-host", private_event, "senior-guest-private-dispute", PRIVATE)
        with self.assertRaisesRegex(KnowledgeError, "RELAY_NOT_AUTHORIZED"):
            ledger.relay("npc-host", "player", "senior-guest-private-dispute", PRIVATE)
        self.assertEqual(ledger.view_for("player")[0], ())

    def test_actor_cannot_relay_information_it_does_not_know(self):
        runtime, ledger = relay_fixture()
        with self.assertRaisesRegex(KnowledgeError, "RELAY_SOURCE_NOT_KNOWN"):
            ledger.relay("player", "npc-companion", "player-was-introduced", PUBLIC)

    def test_exact_relay_cannot_change_canonical_claim(self):
        runtime, ledger = relay_fixture()
        ledger.observe("npc-host", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
        with self.assertRaisesRegex(KnowledgeError, "RELAY_CLAIM_MISMATCH"):
            ledger.relay("npc-host", "npc-companion", "player-was-introduced",
                         "host privately endorsed the player's business proposal")

    def test_paraphrase_is_recorded_as_rumor_not_verified_fact(self):
        runtime, ledger = relay_fixture()
        ledger.observe("npc-host", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
        rumor = ledger.relay(
            "npc-host", "npc-companion", "player-was-introduced",
            "The host seems to know the new guest quite well.",
            transformation="paraphrase",
            uncertainty_label="second-hand paraphrase; interpretation added",
        )
        self.assertEqual(rumor.original_source_event_id, runtime.events[0].event_id)
        self.assertEqual(rumor.relay_actor_id, "npc-host")
        self.assertEqual(rumor.recipient_id, "npc-companion")
        self.assertEqual(rumor.transformation, "paraphrase")
        self.assertEqual(ledger.view_for("npc-companion")[0], ())
        self.assertEqual(ledger.rumors_for("npc-companion"), (rumor,))

    def test_rumor_requires_uncertainty_label(self):
        runtime, ledger = relay_fixture()
        ledger.observe("npc-host", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
        with self.assertRaisesRegex(KnowledgeError, "RUMOR_REQUIRES_CLAIM_AND_UNCERTAINTY"):
            ledger.relay("npc-host", "npc-companion", "player-was-introduced",
                         "The host knows the guest.", transformation="distorted")

    def test_relay_does_not_mutate_world_runtime(self):
        runtime, ledger = relay_fixture()
        before = tuple(runtime.events)
        ledger.observe("npc-host", runtime.events[0].event_id, "player-was-introduced", PUBLIC)
        ledger.relay("npc-host", "npc-companion", "player-was-introduced", PUBLIC)
        self.assertEqual(tuple(runtime.events), before)
        self.assertEqual(runtime.version, 2)
        self.assertTrue(ledger.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
