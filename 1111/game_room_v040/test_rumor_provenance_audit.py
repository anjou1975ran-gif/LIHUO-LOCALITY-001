"""Walkthrough 027 tests: incomplete, forged, unauthorized, and cyclic rumor provenance."""
import unittest
from dataclasses import replace

from rumor_provenance_audit import (
    ProvenanceStatus, RumorProvenanceAuditor,
)
from test_information_relay import relay_fixture, PUBLIC


def provenance_fixture():
    runtime, knowledge = relay_fixture()
    source = runtime.events[0].event_id
    root = knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
    first = knowledge.relay(
        "npc-host", "npc-companion", "player-was-introduced",
        "The host seems especially interested in the new guest.",
        transformation="paraphrase",
        uncertainty_label="host interpretation; unverified",
    )
    second = knowledge.relay_rumor(
        "npc-companion", "player", first.rumor_id, first.transmitted_claim,
    )
    return runtime, knowledge, root, first, second, RumorProvenanceAuditor(runtime, knowledge)


def replace_held_rumor(knowledge, holder, rumor_id, **changes):
    items = knowledge._rumors[holder]
    index = next(i for i, item in enumerate(items) if item.rumor_id == rumor_id)
    items[index] = replace(items[index], **changes)
    return items[index]


class RumorProvenanceAuditTests(unittest.TestCase):
    def test_valid_root_and_two_hop_chain_are_verified(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        first_result = auditor.audit("npc-companion", first.rumor_id)
        second_result = auditor.audit("player", second.rumor_id)
        self.assertEqual(first_result.status, ProvenanceStatus.VERIFIED)
        self.assertEqual(second_result.status, ProvenanceStatus.VERIFIED)
        self.assertEqual(second_result.root_observation_id, root.observation_id)
        self.assertEqual(second_result.relay_chain, ("npc-host", "npc-companion", "player"))

    def test_missing_root_observation_remains_unknown(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        replace_held_rumor(
            knowledge, "player", second.rumor_id,
            parent_observation_id="missing-root-observation",
        )
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.UNKNOWN)
        self.assertIn("ROOT_OBSERVATION_MISSING", result.reasons)

    def test_relay_chain_with_repeated_actor_is_held_as_cycle(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        replace_held_rumor(
            knowledge, "player", second.rumor_id,
            relay_chain=("npc-host", "npc-companion", "npc-host", "player"),
            hop_count=3,
        )
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.HOLD)
        self.assertIn("RELAY_CHAIN_INVALID_OR_CYCLIC", result.reasons)

    def test_missing_parent_rumor_is_held_not_reclassified_as_new_source(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        replace_held_rumor(
            knowledge, "player", second.rumor_id,
            parent_rumor_id="fabricated-parent-rumor",
        )
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.HOLD)
        self.assertIn("PARENT_RUMOR_NOT_FOUND_AT_PREVIOUS_HOP", result.reasons)

    def test_parent_and_child_relay_chain_discontinuity_is_held(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        policy = knowledge._policies[root.source_event_id]
        knowledge._policies[root.source_event_id] = replace(
            policy,
            authorized_relays=policy.authorized_relays + (
                ("npc-host", "npc-senior-guest"),
                ("npc-senior-guest", "player"),
            ),
        )
        replace_held_rumor(
            knowledge, "player", second.rumor_id,
            relay_chain=("npc-host", "npc-senior-guest", "player"),
            relay_actor_id="npc-senior-guest",
        )
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.HOLD)
        self.assertIn("PARENT_RUMOR_NOT_FOUND_AT_PREVIOUS_HOP", result.reasons)

    def test_unauthorized_edge_is_held(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        policy = knowledge._policies[root.source_event_id]
        knowledge._policies[root.source_event_id] = replace(
            policy, authorized_relays=(("npc-host", "npc-companion"),)
        )
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.HOLD)
        self.assertIn("RELAY_EDGE_NOT_AUTHORIZED", result.reasons)

    def test_missing_relay_chain_is_unknown_not_independent(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        replace_held_rumor(knowledge, "player", second.rumor_id, relay_chain=())
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.UNKNOWN)
        self.assertIn("RELAY_CHAIN_MISSING", result.reasons)

    def test_audit_is_read_only_and_does_not_repair_or_promote_records(self):
        runtime, knowledge, root, first, second, auditor = provenance_fixture()
        events_before = tuple(runtime.events)
        rumors_before = {
            actor: knowledge.rumors_for(actor) for actor in runtime.state
        }
        result = auditor.audit("player", second.rumor_id)
        self.assertEqual(result.status, ProvenanceStatus.VERIFIED)
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual({
            actor: knowledge.rumors_for(actor) for actor in runtime.state
        }, rumors_before)
        self.assertTrue(knowledge.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
