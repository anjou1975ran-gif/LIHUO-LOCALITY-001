"""Walkthrough 030 tests: confidentiality, bounded loyalty, and conflict review."""
import unittest

from relationship_obligations import (
    ConflictStatus, DisclosureStatus, RelationshipError,
    RelationshipObligationLedger,
)
from test_character_knowledge import make_world


def fixture():
    runtime, knowledge = make_world()
    source = runtime.events[0].event_id
    obs = knowledge.observe(
        "npc-host", source, "player-was-introduced",
        "host-introduces-player-to-room",
    )
    return runtime, knowledge, RelationshipObligationLedger(runtime, knowledge), obs


class RelationshipObligationTests(unittest.TestCase):
    def test_confidentiality_is_scoped_to_specific_information_and_recipient(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_confidentiality_obligation(
            obligation_id="secret-001", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            covered_information_ids=("player-was-introduced",),
            permitted_recipient_ids=("npc-companion",),
            basis="explicit private confidence",
        )
        ledger.record_disclosure(
            disclosure_id="disclose-001", actor_id="npc-host",
            recipient_id="npc-companion",
            information_ids=("player-was-introduced",),
            knowledge_observation_ids=(obs.observation_id,),
        )
        result = ledger.review_disclosure("disclose-001")
        self.assertEqual(result.status, DisclosureStatus.AUTHORIZED)
        self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_unauthorized_disclosure_is_obligation_breach_not_automatic_conspiracy(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_confidentiality_obligation(
            obligation_id="secret-002", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            covered_information_ids=("player-was-introduced",),
            permitted_recipient_ids=("npc-companion",),
            basis="explicit private confidence",
        )
        ledger.record_disclosure(
            disclosure_id="disclose-002", actor_id="npc-host",
            recipient_id="player", information_ids=("player-was-introduced",),
            knowledge_observation_ids=(obs.observation_id,),
        )
        result = ledger.review_disclosure("disclose-002")
        self.assertEqual(result.status, DisclosureStatus.UNAUTHORIZED)
        self.assertEqual(result.breached_obligation_ids, ("secret-002",))
        self.assertEqual(result.intent_verdict, "UNRESOLVED")

    def test_explicit_exception_can_authorize_disclosure(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_confidentiality_obligation(
            obligation_id="secret-003", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            covered_information_ids=("player-was-introduced",),
            permitted_recipient_ids=(),
            exception_labels=("imminent-harm",),
            basis="private confidence with stated exception",
        )
        ledger.record_disclosure(
            disclosure_id="disclose-003", actor_id="npc-host",
            recipient_id="player", information_ids=("player-was-introduced",),
            knowledge_observation_ids=(obs.observation_id,),
            exception_label="imminent-harm",
        )
        self.assertEqual(
            ledger.review_disclosure("disclose-003").status,
            DisclosureStatus.AUTHORIZED,
        )

    def test_released_obligation_no_longer_blocks_disclosure(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_confidentiality_obligation(
            obligation_id="secret-004", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            covered_information_ids=("player-was-introduced",),
            basis="temporary confidence",
        )
        ledger.release_confidentiality("secret-004", authorized_by="npc-senior-guest")
        ledger.record_disclosure(
            disclosure_id="disclose-004", actor_id="npc-host",
            recipient_id="player", information_ids=("player-was-introduced",),
            knowledge_observation_ids=(obs.observation_id,),
        )
        self.assertEqual(
            ledger.review_disclosure("disclose-004").status,
            DisclosureStatus.NO_ACTIVE_DUTY,
        )

    def test_unrelated_information_is_outside_confidentiality_scope(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_confidentiality_obligation(
            obligation_id="secret-005", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            covered_information_ids=("different-secret",),
            basis="narrow confidence",
        )
        ledger.record_disclosure(
            disclosure_id="disclose-005", actor_id="npc-host",
            recipient_id="player", information_ids=("player-was-introduced",),
            knowledge_observation_ids=(obs.observation_id,),
        )
        self.assertEqual(
            ledger.review_disclosure("disclose-005").status,
            DisclosureStatus.NO_ACTIVE_DUTY,
        )

    def test_loyalty_is_bounded_and_conflict_is_separately_flagged(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_loyalty_commitment(
            commitment_id="loyalty-001", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            scope_labels=("business-negotiation",),
            excluded_actions=("conceal-personal-interest",),
            basis="explicit limited business alliance",
        )
        ledger.declare_conflict(
            declaration_id="conflict-001", actor_id="npc-host",
            decision_id="deal-001", interest_id="commission-001",
            affected_party_ids=("npc-senior-guest",),
            disclosed=False, description="Host may receive a commission.",
        )
        result = ledger.review_conflict("conflict-001")
        self.assertEqual(
            result.status, ConflictStatus.POTENTIAL_CONFLICT_REQUIRES_REVIEW
        )
        self.assertEqual(result.misconduct_verdict, "UNRESOLVED")

    def test_disclosed_conflict_still_needs_independent_review(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_loyalty_commitment(
            commitment_id="loyalty-002", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            scope_labels=("business-negotiation",),
            basis="explicit limited commitment",
        )
        ledger.declare_conflict(
            declaration_id="conflict-002", actor_id="npc-host",
            decision_id="deal-002", interest_id="commission-002",
            affected_party_ids=("npc-senior-guest",),
            disclosed=True, description="Commission disclosed before decision.",
        )
        result = ledger.review_conflict("conflict-002")
        self.assertEqual(
            result.status,
            ConflictStatus.DISCLOSED_CONFLICT_REQUIRES_INDEPENDENT_REVIEW,
        )
        self.assertTrue(result.independent_review_recommended)

    def test_beneficiary_alone_can_release_its_confidentiality_obligation(self):
        runtime, knowledge, ledger, obs = fixture()
        ledger.add_confidentiality_obligation(
            obligation_id="secret-006", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest",
            covered_information_ids=("player-was-introduced",),
            basis="private confidence",
        )
        with self.assertRaisesRegex(RelationshipError, "RELEASE_AUTHORITY_DENIED"):
            ledger.release_confidentiality("secret-006", authorized_by="player")

    def test_disclosure_requires_actor_owned_knowledge_evidence(self):
        runtime, knowledge, ledger, obs = fixture()
        with self.assertRaisesRegex(RelationshipError, "DISCLOSURE_KNOWLEDGE_NOT_OWNED"):
            ledger.record_disclosure(
                disclosure_id="borrowed", actor_id="npc-host",
                recipient_id="player", information_ids=("player-was-introduced",),
                knowledge_observation_ids=("player:player-was-introduced:fake",),
            )

    def test_relationship_review_does_not_mutate_world_or_knowledge(self):
        runtime, knowledge, ledger, obs = fixture()
        events = tuple(runtime.events)
        before = knowledge.view_for("npc-host")
        ledger.add_loyalty_commitment(
            commitment_id="loyalty-003", obligor_id="npc-host",
            beneficiary_id="npc-senior-guest", scope_labels=("greeting",),
            basis="courtesy promise",
        )
        self.assertEqual(tuple(runtime.events), events)
        self.assertEqual(knowledge.view_for("npc-host"), before)
        self.assertTrue(knowledge.world_ledger_unchanged())


if __name__ == "__main__":
    unittest.main()
