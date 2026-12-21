"""Walkthrough 024 tests: separate source reliability, relationship, incentives, and unresolved truth."""
import unittest

from social_action_aftermath import ActionObservationPolicy, SocialActionAftermathLedger
from source_credibility import (
    ClaimStatus, CredibilityError, IncentivePosition, SourceCredibilityLedger,
)
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world


def credibility_fixture():
    runtime, knowledge = make_world()
    proposal = SocialActionProposal(
        action_id="host-response-claim-024",
        actor_id="player", recipient_id="npc-host",
        kind=SocialActionKind.TOAST,
        intent="Offer a respectful toast to the host.",
        preconditions_met=True, context_note="Formal banquet.",
    )
    outcome = resolve_and_commit(
        runtime, proposal, RecipientResponse.IGNORE,
        expected_world_version=runtime.version, authority_verified=True,
    )
    action_event, response_event = outcome.committed_event_ids
    aftermath = SocialActionAftermathLedger(
        runtime,
        (
            ActionObservationPolicy(action_event, ("player", "npc-senior-guest")),
            ActionObservationPolicy(response_event, ("player", "npc-senior-guest")),
        ),
    )
    player_obs = aftermath.observe(
        observer_id="player", event_id=response_event,
        observation_id="player-observes-host-response",
        interpretation="The host may not have heard over the room noise.",
        confidence=0.45, uncertainty_label="distance and noise limit certainty",
    )
    senior_obs = aftermath.observe(
        observer_id="npc-senior-guest", event_id=response_event,
        observation_id="senior-observes-host-response",
        interpretation="The host may have deliberately ignored the toast.",
        confidence=0.4, uncertainty_label="motive is not directly observable",
    )
    ledger = SourceCredibilityLedger(runtime, aftermath)
    return runtime, knowledge, aftermath, ledger, player_obs, senior_obs


class SourceCredibilityTests(unittest.TestCase):
    def test_same_source_can_receive_different_actor_local_assessments(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        player = ledger.assess(
            actor_id="player", source_actor_id="npc-host", claim_id="host-intent-claim",
            assessment_id="player-source-view",
            evidence_observation_ids=(player_obs.observation_id,),
            reliability_evidence=0.5, relationship_trust=0.3,
            incentive_position=IncentivePosition.ADVERSE,
            conflict_of_interest=0.7, confidence=0.4,
            rationale="The host may have an incentive to minimize the slight.",
            uncertainty_label="motive unknown",
        )
        senior = ledger.assess(
            actor_id="npc-senior-guest", source_actor_id="npc-host",
            claim_id="host-intent-claim", assessment_id="senior-source-view",
            evidence_observation_ids=(senior_obs.observation_id,),
            reliability_evidence=0.65, relationship_trust=0.8,
            incentive_position=IncentivePosition.ALIGNED,
            conflict_of_interest=0.2, confidence=0.55,
            rationale="The host has generally treated me fairly, but this is one incident.",
            uncertainty_label="limited history",
        )
        self.assertNotEqual(player.relationship_trust, senior.relationship_trust)
        self.assertNotEqual(player.incentive_position, senior.incentive_position)
        self.assertEqual(player.claim_status, ClaimStatus.UNRESOLVED)
        self.assertEqual(senior.claim_status, ClaimStatus.UNRESOLVED)

    def test_source_interest_does_not_mechanically_decide_truth(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        assessment = ledger.assess(
            actor_id="player", source_actor_id="npc-host", claim_id="host-intent-claim",
            assessment_id="interest-not-verdict",
            evidence_observation_ids=(player_obs.observation_id,),
            reliability_evidence=0.9, relationship_trust=0.1,
            incentive_position=IncentivePosition.ADVERSE,
            conflict_of_interest=1.0, confidence=0.6,
            rationale="Strong incentive concern, but no direct proof of falsehood.",
            uncertainty_label="potential conflict only",
        )
        self.assertEqual(assessment.claim_status, ClaimStatus.UNRESOLVED)

    def test_each_assessment_must_reference_actor_owned_observations(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        with self.assertRaisesRegex(CredibilityError, "CREDIBILITY_EVIDENCE_NOT_OWNED_BY_ACTOR"):
            ledger.assess(
                actor_id="player", source_actor_id="npc-host", claim_id="claim",
                assessment_id="forged-source-view",
                evidence_observation_ids=(senior_obs.observation_id,),
                reliability_evidence=0.5, relationship_trust=0.5,
                incentive_position=IncentivePosition.UNKNOWN,
                conflict_of_interest=0.5, confidence=0.5,
                rationale="Borrowed evidence.", uncertainty_label="unverified",
            )

    def test_source_and_assessing_actor_must_be_distinct_world_entities(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        with self.assertRaisesRegex(CredibilityError, "SELF_SOURCE_ASSESSMENT_NOT_ALLOWED"):
            ledger.assess(
                actor_id="player", source_actor_id="player", claim_id="claim",
                assessment_id="self-assessment",
                evidence_observation_ids=(player_obs.observation_id,),
                reliability_evidence=0.5, relationship_trust=0.5,
                incentive_position=IncentivePosition.UNKNOWN,
                conflict_of_interest=0.0, confidence=0.5,
                rationale="Self rating.", uncertainty_label="limited",
            )

    def test_dimension_ranges_and_explicit_uncertainty_are_required(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        with self.assertRaisesRegex(CredibilityError, "CREDIBILITY_DIMENSION_OUT_OF_RANGE"):
            ledger.assess(
                actor_id="player", source_actor_id="npc-host", claim_id="claim",
                assessment_id="invalid-score",
                evidence_observation_ids=(player_obs.observation_id,),
                reliability_evidence=1.2, relationship_trust=0.5,
                incentive_position=IncentivePosition.UNKNOWN,
                conflict_of_interest=0.0, confidence=0.5,
                rationale="Invalid.", uncertainty_label="uncertain",
            )
        with self.assertRaisesRegex(CredibilityError, "RATIONALE_AND_UNCERTAINTY_REQUIRED"):
            ledger.assess(
                actor_id="player", source_actor_id="npc-host", claim_id="claim",
                assessment_id="missing-uncertainty",
                evidence_observation_ids=(player_obs.observation_id,),
                reliability_evidence=0.5, relationship_trust=0.5,
                incentive_position=IncentivePosition.UNKNOWN,
                conflict_of_interest=0.0, confidence=0.5,
                rationale="Has rationale.", uncertainty_label=" ",
            )

    def test_credibility_revision_is_append_only_and_rejects_stale_parent(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        first = ledger.assess(
            actor_id="player", source_actor_id="npc-host", claim_id="claim",
            assessment_id="credibility-v1",
            evidence_observation_ids=(player_obs.observation_id,),
            reliability_evidence=0.4, relationship_trust=0.3,
            incentive_position=IncentivePosition.ADVERSE,
            conflict_of_interest=0.7, confidence=0.4,
            rationale="Initial suspicion.", uncertainty_label="initial",
        )
        second = ledger.assess(
            actor_id="player", source_actor_id="npc-host", claim_id="claim",
            assessment_id="credibility-v2",
            evidence_observation_ids=(player_obs.observation_id,),
            reliability_evidence=0.4, relationship_trust=0.3,
            incentive_position=IncentivePosition.MIXED,
            conflict_of_interest=0.5, confidence=0.5,
            rationale="Additional context reduces certainty.", uncertainty_label="revised",
            supersedes_assessment_id=first.assessment_id,
        )
        self.assertEqual(ledger.history_for("player", "npc-host", "claim"), (first, second))
        with self.assertRaisesRegex(CredibilityError, "STALE_CREDIBILITY_REVISION"):
            ledger.assess(
                actor_id="player", source_actor_id="npc-host", claim_id="claim",
                assessment_id="credibility-stale",
                evidence_observation_ids=(player_obs.observation_id,),
                reliability_evidence=0.8, relationship_trust=0.8,
                incentive_position=IncentivePosition.ALIGNED,
                conflict_of_interest=0.0, confidence=0.8,
                rationale="Stale overwrite.", uncertainty_label="stale",
                supersedes_assessment_id=first.assessment_id,
            )

    def test_duplicate_evidence_refs_and_unknown_incentive_enum_are_rejected(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        with self.assertRaisesRegex(CredibilityError, "UNIQUE_EVIDENCE_OBSERVATIONS_REQUIRED"):
            ledger.assess(
                actor_id="player", source_actor_id="npc-host", claim_id="claim",
                assessment_id="duplicate-evidence",
                evidence_observation_ids=(player_obs.observation_id, player_obs.observation_id),
                reliability_evidence=0.5, relationship_trust=0.5,
                incentive_position=IncentivePosition.UNKNOWN,
                conflict_of_interest=0.0, confidence=0.5,
                rationale="Duplicate.", uncertainty_label="uncertain",
            )
        with self.assertRaisesRegex(CredibilityError, "INCENTIVE_POSITION_ENUM_REQUIRED"):
            ledger.assess(
                actor_id="player", source_actor_id="npc-host", claim_id="claim",
                assessment_id="invalid-incentive",
                evidence_observation_ids=(player_obs.observation_id,),
                reliability_evidence=0.5, relationship_trust=0.5,
                incentive_position="MAYBE",
                conflict_of_interest=0.0, confidence=0.5,
                rationale="Invalid enum.", uncertainty_label="uncertain",
            )

    def test_assessments_do_not_mutate_runtime_or_other_ledgers(self):
        runtime, knowledge, aftermath, ledger, player_obs, senior_obs = credibility_fixture()
        events_before = tuple(runtime.events)
        observations_before = {
            actor: aftermath.observations_for(actor) for actor in runtime.state
        }
        ledger.assess(
            actor_id="player", source_actor_id="npc-host", claim_id="claim",
            assessment_id="read-only-assessment",
            evidence_observation_ids=(player_obs.observation_id,),
            reliability_evidence=0.5, relationship_trust=0.5,
            incentive_position=IncentivePosition.UNKNOWN,
            conflict_of_interest=0.5, confidence=0.5,
            rationale="No additional evidence.", uncertainty_label="unresolved",
        )
        self.assertEqual(tuple(runtime.events), events_before)
        self.assertEqual({
            actor: aftermath.observations_for(actor) for actor in runtime.state
        }, observations_before)
        self.assertTrue(runtime.verify_ledger()[0])


if __name__ == "__main__":
    unittest.main()
