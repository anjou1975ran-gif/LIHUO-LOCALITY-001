"""Clean-process no-SAVE Walkthrough 024: independent source credibility axes."""
import json

from social_action_aftermath import ActionObservationPolicy, SocialActionAftermathLedger
from source_credibility import ClaimStatus, IncentivePosition, SourceCredibilityLedger
from social_actions import (
    RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit,
)
from test_character_knowledge import make_world

runtime, knowledge = make_world()
proposal = SocialActionProposal(
    action_id="host-response-claim-024",
    actor_id="player", recipient_id="npc-host",
    kind=SocialActionKind.TOAST, intent="Offer a respectful toast.",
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
    observation_id="player-source-evidence",
    interpretation="The host may not have heard.",
    confidence=0.45, uncertainty_label="noise limits certainty",
)
senior_obs = aftermath.observe(
    observer_id="npc-senior-guest", event_id=response_event,
    observation_id="senior-source-evidence",
    interpretation="The host may have deliberately ignored the toast.",
    confidence=0.4, uncertainty_label="motive not directly observable",
)
credibility = SourceCredibilityLedger(runtime, aftermath)
player = credibility.assess(
    actor_id="player", source_actor_id="npc-host", claim_id="host-intent-claim",
    assessment_id="player-source-view",
    evidence_observation_ids=(player_obs.observation_id,),
    reliability_evidence=0.5, relationship_trust=0.3,
    incentive_position=IncentivePosition.ADVERSE,
    conflict_of_interest=0.7, confidence=0.4,
    rationale="The host may have an incentive to minimize the slight.",
    uncertainty_label="motive unknown",
)
senior = credibility.assess(
    actor_id="npc-senior-guest", source_actor_id="npc-host",
    claim_id="host-intent-claim", assessment_id="senior-source-view",
    evidence_observation_ids=(senior_obs.observation_id,),
    reliability_evidence=0.65, relationship_trust=0.8,
    incentive_position=IncentivePosition.ALIGNED,
    conflict_of_interest=0.2, confidence=0.55,
    rationale="The host has generally treated me fairly, but this is one incident.",
    uncertainty_label="limited history",
)
assert player.claim_status is ClaimStatus.UNRESOLVED
assert senior.claim_status is ClaimStatus.UNRESOLVED
assert player.incentive_position != senior.incentive_position
assert runtime.verify_ledger()[0]

print(json.dumps({
    "walkthrough": "024",
    "assessments": {
        "player": {
            "relationship_trust": player.relationship_trust,
            "incentive_position": player.incentive_position.value,
            "conflict_of_interest": player.conflict_of_interest,
            "claim_status": player.claim_status.value,
        },
        "npc-senior-guest": {
            "relationship_trust": senior.relationship_trust,
            "incentive_position": senior.incentive_position.value,
            "conflict_of_interest": senior.conflict_of_interest,
            "claim_status": senior.claim_status.value,
        },
    },
    "truth_verdict": None,
    "runtime_ledger_valid": runtime.verify_ledger()[0],
    "runtime_version": runtime.version,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
