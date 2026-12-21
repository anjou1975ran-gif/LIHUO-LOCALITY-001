"""Walkthrough 006 tests: character knowledge and belief boundaries."""
import unittest

from game_room_v040.world_runtime import CommitStatus, WorldRuntime, WorldTransaction
from character_knowledge import (
    CharacterKnowledgeLedger,
    FactSourcePolicy,
    KnowledgeError,
    Visibility,
)


def make_world():
    runtime = WorldRuntime("banquet-knowledge-006", {
        "player": {"position": "near-host"},
        "npc-host": {"role": "host"},
        "npc-senior-guest": {"role": "senior-guest"},
        "npc-companion": {"role": "companion"},
    })
    tx = WorldTransaction(
        transaction_id="public-introduction",
        idempotency_key="public-introduction-idem",
        world_id=runtime.world_id,
        actor_id="npc-host",
        expected_version=0,
        operations=(
            {"entity_id": "npc-host", "attribute": "last_action",
             "event_type": "HOST_INTRODUCES_GUEST",
             "value": "host-introduces-player-to-room"},
        ),
        authority_verified=True,
        preconditions_met=True,
    )
    result = runtime.commit(tx)
    if result.status is not CommitStatus.COMMITTED:
        raise AssertionError(result)
    tx2 = WorldTransaction(
        transaction_id="private-disclosure",
        idempotency_key="private-disclosure-idem",
        world_id=runtime.world_id,
        actor_id="npc-senior-guest",
        expected_version=runtime.version,
        operations=(
            {"entity_id": "npc-senior-guest", "attribute": "last_action",
             "event_type": "PRIVATE_DISCLOSURE_TO_HOST",
             "value": "senior-guest-discloses-business-dispute-to-host"},
        ),
        authority_verified=True,
        preconditions_met=True,
    )
    result2 = runtime.commit(tx2)
    if result2.status is not CommitStatus.COMMITTED:
        raise AssertionError(result2)
    policies = (
        FactSourcePolicy(
            source_event_id=runtime.events[0].event_id,
            fact_id="player-was-introduced",
            canonical_claim="host-introduces-player-to-room",
            visibility=Visibility.PUBLIC,
        ),
        FactSourcePolicy(
            source_event_id=runtime.events[1].event_id,
            fact_id="senior-guest-private-dispute",
            canonical_claim="senior-guest-discloses-business-dispute-to-host",
            visibility=Visibility.PRIVATE,
            authorized_observers=("npc-senior-guest", "npc-host"),
        ),
    )
    return runtime, CharacterKnowledgeLedger(runtime, policies)


class CharacterKnowledgeTests(unittest.TestCase):
    def test_public_event_can_be_observed_by_multiple_characters(self):
        runtime, ledger = make_world()
        source = runtime.events[0].event_id
        for actor in ("player", "npc-host", "npc-companion"):
            ledger.observe(actor, source, "player-was-introduced",
                           "host-introduces-player-to-room")
        self.assertEqual(len(ledger.view_for("player")[0]), 1)
        self.assertEqual(len(ledger.view_for("npc-companion")[0]), 1)

    def test_private_disclosure_is_visible_only_to_authorized_observers(self):
        runtime, ledger = make_world()
        source = runtime.events[1].event_id
        ledger.observe("npc-host", source, "senior-guest-private-dispute",
                       "senior-guest-discloses-business-dispute-to-host")
        ledger.observe("npc-senior-guest", source, "senior-guest-private-dispute",
                       "senior-guest-discloses-business-dispute-to-host")
        with self.assertRaisesRegex(KnowledgeError, "KNOWLEDGE_ACCESS_DENIED"):
            ledger.observe("player", source, "senior-guest-private-dispute",
                           "senior-guest-discloses-business-dispute-to-host")
        with self.assertRaisesRegex(KnowledgeError, "KNOWLEDGE_ACCESS_DENIED"):
            ledger.observe("npc-companion", source, "senior-guest-private-dispute",
                           "senior-guest-discloses-business-dispute-to-host")

    def test_llm_visible_claim_cannot_be_injected_without_matching_source(self):
        runtime, ledger = make_world()
        source = runtime.events[0].event_id
        with self.assertRaisesRegex(KnowledgeError, "CLAIM_NOT_GROUNDED_IN_SOURCE"):
            ledger.observe("player", source, "senior-guest-private-dispute",
                           "senior-guest-discloses-business-dispute-to-host")

    def test_belief_is_separate_from_world_truth_and_requires_known_basis(self):
        runtime, ledger = make_world()
        source = runtime.events[0].event_id
        ledger.observe("player", source, "player-was-introduced",
                       "host-introduces-player-to-room")
        belief = ledger.record_belief(
            "player", "player-belief-001",
            "The host may be testing whether the new guest understands local etiquette.",
            ("player-was-introduced",),
        )
        self.assertEqual(belief.actor_id, "player")
        self.assertEqual(belief.basis_fact_ids, ("player-was-introduced",))
        with self.assertRaisesRegex(KnowledgeError, "BELIEF_BASIS_NOT_KNOWN_BY_ACTOR"):
            ledger.record_belief(
                "player", "player-belief-002", "The senior guest distrusts the partner.",
                ("senior-guest-private-dispute",),
            )

    def test_character_views_are_isolated(self):
        runtime, ledger = make_world()
        public_source = runtime.events[0].event_id
        private_source = runtime.events[1].event_id
        ledger.observe("npc-host", public_source, "player-was-introduced",
                       "host-introduces-player-to-room")
        ledger.observe("npc-host", private_source, "senior-guest-private-dispute",
                       "senior-guest-discloses-business-dispute-to-host")
        ledger.observe("player", public_source, "player-was-introduced",
                       "host-introduces-player-to-room")
        host_facts = {x.fact_id for x in ledger.view_for("npc-host")[0]}
        player_facts = {x.fact_id for x in ledger.view_for("player")[0]}
        self.assertEqual(host_facts, {"player-was-introduced", "senior-guest-private-dispute"})
        self.assertEqual(player_facts, {"player-was-introduced"})

    def test_duplicate_observation_is_rejected(self):
        runtime, ledger = make_world()
        source = runtime.events[0].event_id
        args = ("player", source, "player-was-introduced", "host-introduces-player-to-room")
        ledger.observe(*args)
        with self.assertRaisesRegex(KnowledgeError, "OBSERVATION_ALREADY_RECORDED"):
            ledger.observe(*args)

    def test_missing_source_event_and_unknown_character_are_rejected(self):
        runtime, ledger = make_world()
        with self.assertRaisesRegex(KnowledgeError, "CHARACTER_NOT_IN_WORLD"):
            ledger.observe("not-a-character", runtime.events[0].event_id,
                           "player-was-introduced", "host-introduces-player-to-room")
        with self.assertRaisesRegex(KnowledgeError, "SOURCE_EVENT_NOT_IN_WORLD_LEDGER"):
            FactSourcePolicy(
                source_event_id="missing-event", fact_id="x", canonical_claim="y",
                visibility=Visibility.PUBLIC,
            )
            # Constructor validation occurs when a ledger is built.
        with self.assertRaisesRegex(KnowledgeError, "SOURCE_EVENT_NOT_IN_WORLD_LEDGER"):
            CharacterKnowledgeLedger(runtime, (
                FactSourcePolicy("missing-event", "x", "y", Visibility.PUBLIC),
            ))

    def test_knowledge_layer_does_not_mutate_world_runtime(self):
        runtime, ledger = make_world()
        before_version = runtime.version
        before_events = tuple(runtime.events)
        source = runtime.events[0].event_id
        ledger.observe("player", source, "player-was-introduced",
                       "host-introduces-player-to-room")
        ledger.record_belief("player", "b-1", "The host is being cautious.",
                             ("player-was-introduced",))
        self.assertEqual(runtime.version, before_version)
        self.assertEqual(tuple(runtime.events), before_events)
        self.assertTrue(ledger.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
