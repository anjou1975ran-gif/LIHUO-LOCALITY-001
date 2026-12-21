"""Walkthrough 017 tests: banquet information network and rumor boundaries."""
import unittest

from character_knowledge import KnowledgeError
from banquet_information_network import (
    AccessState, BanquetInformationNetwork, NetworkAuditError, RelayRoute,
)
from test_information_relay import relay_fixture, PUBLIC, PRIVATE


def network_fixture():
    runtime, knowledge = relay_fixture()
    public_event = runtime.events[0].event_id
    private_event = runtime.events[1].event_id
    host_fact = knowledge.observe("npc-host", public_event, "player-was-introduced", PUBLIC)
    companion_fact = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced", PUBLIC
    )
    player_fact = knowledge.relay(
        "npc-companion", "player", "player-was-introduced", PUBLIC
    )
    rumor = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced",
        "The host seems especially interested in the new guest.",
        transformation="paraphrase",
        uncertainty_label="interpretation added; not verified",
    )
    knowledge.observe("npc-host", private_event, "senior-guest-private-dispute", PRIVATE)
    knowledge.observe("npc-senior-guest", private_event, "senior-guest-private-dispute", PRIVATE)
    return runtime, knowledge, public_event, private_event, rumor, BanquetInformationNetwork(runtime, knowledge)


class BanquetNetworkTests(unittest.TestCase):
    def test_public_fact_reaches_only_actors_on_actual_relay_chain(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        snapshot = network.snapshot(
            fact_id="player-was-introduced", source_event_id=source,
            actor_ids=("npc-host", "npc-companion", "player", "npc-senior-guest"),
        )
        self.assertEqual(snapshot.verified_actor_ids, ("npc-host", "npc-companion", "player"))
        self.assertEqual(snapshot.no_access_actor_ids, ("npc-senior-guest",))

    def test_same_character_can_hold_verified_fact_and_distorted_rumor(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        snapshot = network.snapshot(
            fact_id="player-was-introduced", source_event_id=source,
            actor_ids=("npc-companion",),
        )
        self.assertEqual(snapshot.actors[0].access_state, AccessState.VERIFIED)
        self.assertEqual(snapshot.actors[0].rumor_ids, (rumor.rumor_id,))
        self.assertEqual(snapshot.actors[0].uncertainty_labels,
                         ("interpretation added; not verified",))

    def test_private_business_dispute_is_visible_only_to_authorized_observers(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        snapshot = network.snapshot(
            fact_id="senior-guest-private-dispute", source_event_id=private,
            actor_ids=("npc-host", "npc-senior-guest", "player", "npc-companion"),
        )
        self.assertEqual(snapshot.verified_actor_ids, ("npc-host", "npc-senior-guest"))
        self.assertEqual(snapshot.no_access_actor_ids, ("player", "npc-companion"))

    def test_unauthorized_private_relay_is_rejected_and_leaves_no_trace(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        with self.assertRaisesRegex(KnowledgeError, "RELAY_NOT_AUTHORIZED"):
            knowledge.relay(
                "npc-host", "player", "senior-guest-private-dispute",
                "The senior guest has a business dispute.",
                transformation="paraphrase",
                uncertainty_label="unverified",
            )
        self.assertNotIn(
            "senior-guest-private-dispute",
            {item.fact_id for item in knowledge.view_for("player")[0]},
        )
        self.assertEqual(knowledge.rumors_for("player"), ())

    def test_rumor_recipient_cannot_forward_rumor_as_if_it_were_a_fact(self):
        runtime, knowledge = relay_fixture()
        source = runtime.events[0].event_id
        knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
        rumor = knowledge.relay(
            "npc-host", "npc-companion", "player-was-introduced",
            "The host seems especially interested in the new guest.",
            transformation="paraphrase",
            uncertainty_label="interpretation added; not verified",
        )
        self.assertEqual(knowledge.view_for("npc-companion")[0], ())
        with self.assertRaisesRegex(KnowledgeError, "RELAY_SOURCE_NOT_KNOWN"):
            knowledge.relay(
                "npc-companion", "player", "player-was-introduced",
                rumor.transmitted_claim,
                transformation="paraphrase",
                uncertainty_label="second-hand",
            )

    def test_route_is_topology_not_proof_of_delivery(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        routes = (
            RelayRoute("npc-host", "npc-companion", "host-to-companion"),
            RelayRoute("npc-companion", "player", "companion-to-player"),
        )
        snapshot = network.snapshot(
            fact_id="player-was-introduced", source_event_id=source,
            actor_ids=("npc-host", "npc-companion", "player", "npc-senior-guest"),
            routes=routes,
        )
        self.assertEqual(snapshot.routes, routes)
        self.assertIn("not proof of transmission", snapshot.boundary)

    def test_unknown_actor_and_duplicate_actor_list_are_rejected(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        with self.assertRaisesRegex(NetworkAuditError, "ACTOR_NOT_IN_WORLD"):
            network.snapshot(fact_id="player-was-introduced", source_event_id=source,
                             actor_ids=("ghost",))
        with self.assertRaisesRegex(NetworkAuditError, "ACTOR_LIST_EMPTY_OR_DUPLICATED"):
            network.snapshot(fact_id="player-was-introduced", source_event_id=source,
                             actor_ids=("player", "player"))

    def test_network_snapshot_is_read_only(self):
        runtime, knowledge, source, private, rumor, network = network_fixture()
        events = tuple(runtime.events)
        views = {actor: knowledge.view_for(actor) for actor in runtime.state}
        rumors = {actor: knowledge.rumors_for(actor) for actor in runtime.state}
        network.snapshot(
            fact_id="player-was-introduced", source_event_id=source,
            actor_ids=tuple(runtime.state),
        )
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual({actor: knowledge.view_for(actor) for actor in runtime.state}, views)
        self.assertEqual({actor: knowledge.rumors_for(actor) for actor in runtime.state}, rumors)


if __name__ == "__main__":
    unittest.main()
