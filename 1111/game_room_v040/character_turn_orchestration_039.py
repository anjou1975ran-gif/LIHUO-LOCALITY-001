"""End-to-end actor turn orchestration for banquet walkthrough 039.

Consumes one already-built 034 actor view, generates 037 candidates, arbitrates
with 036, then stages/resolves through 038. It never constructs an omniscient
view and never supplies authority or precondition truth on its own.
"""
from dataclasses import dataclass

from actor_candidate_generation_037 import ActorActionPolicy037, ActorCandidateGenerator037
from scene_decision_arbitration_036 import ActorDecisionProfile, SceneDecisionArbitrator036
from staged_social_execution_038 import (
    PendingSocialProposal038, StagedExecutionResult038,
    resolve_staged_proposal038, stage_selected_decision038,
)
from social_actions import RecipientResponse


class CharacterTurnError039(ValueError):
    pass


@dataclass(frozen=True)
class CharacterTurnResult039:
    actor_id: str
    scene_id: str
    candidate_ids: tuple[str, ...]
    decision: object
    pending_proposal: PendingSocialProposal038 | None
    execution: StagedExecutionResult038 | None
    status: str
    runtime_version_before: int
    runtime_version_after: int
    boundary: str


def run_character_turn039(
    runtime, view, action_policy: ActorActionPolicy037,
    decision_profile: ActorDecisionProfile, *, proposal_id: str,
    recipient_response: RecipientResponse | None = None,
    authority_verified: bool = False, preconditions_met: bool = False,
) -> CharacterTurnResult039:
    before = runtime.version
    if view.actor_id not in runtime.state:
        raise CharacterTurnError039("ACTOR_NOT_IN_RUNTIME")
    if action_policy.actor_id != view.actor_id or decision_profile.actor_id != view.actor_id:
        raise CharacterTurnError039("ACTOR_CONTEXT_MISMATCH")

    candidates = ActorCandidateGenerator037().generate(view, action_policy)
    for candidate in candidates:
        if candidate.recipient_id is not None and candidate.recipient_id not in runtime.state:
            raise CharacterTurnError039("RECIPIENT_NOT_IN_RUNTIME")
    decision = SceneDecisionArbitrator036().decide(view, decision_profile, candidates)

    if decision.selected_action == "WAIT_AND_OBSERVE":
        if recipient_response is not None:
            raise CharacterTurnError039("WAIT_HAS_NO_RECIPIENT_RESPONSE")
        return CharacterTurnResult039(
            view.actor_id, view.scene_id, tuple(x.candidate_id for x in candidates),
            decision, None, None, "NO_ACTION_WAITING", before, runtime.version,
            "Actor chose to wait. No proposal, response, Runtime event, or SAVE write.",
        )

    pending = stage_selected_decision038(
        decision, proposal_id=proposal_id, expected_world_version=runtime.version
    )
    if recipient_response is None:
        return CharacterTurnResult039(
            view.actor_id, view.scene_id, tuple(x.candidate_id for x in candidates),
            decision, pending, None, "PROPOSAL_PENDING", before, runtime.version,
            "Proposal staged only. Recipient response and Runtime commit have not occurred.",
        )

    execution = resolve_staged_proposal038(
        runtime, pending, recipient_response,
        authority_verified=authority_verified,
        preconditions_met=preconditions_met,
    )
    return CharacterTurnResult039(
        view.actor_id, view.scene_id, tuple(x.candidate_id for x in candidates),
        decision, pending, execution, execution.status, before, runtime.version,
        execution.boundary,
    )
