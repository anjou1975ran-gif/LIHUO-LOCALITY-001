"""Staged actor decision -> recipient response -> Runtime execution (038).

A selected candidate is only a pending proposal. A separate recipient response,
verified authority, satisfied preconditions, and unchanged world version are
required before the 035 action cycle can commit.
"""
from dataclasses import dataclass

from scene_decision_arbitration_036 import ActorDecision
from social_actions import RecipientResponse, SocialActionKind, SocialActionProposal, resolve_and_commit


class StagedActionError(ValueError):
    pass


@dataclass(frozen=True)
class PendingSocialProposal038:
    proposal_id: str
    actor_id: str
    recipient_id: str
    kind: SocialActionKind
    intent: str
    selected_candidate_id: str
    staged_at_world_version: int
    status: str
    boundary: str


@dataclass(frozen=True)
class StagedExecutionResult038:
    proposal: PendingSocialProposal038
    status: str
    world_version_before: int
    world_version_after: int
    committed_event_ids: tuple[str, ...]
    reasons: tuple[str, ...]
    boundary: str


_ACTION_MAP = {
    "GREET": SocialActionKind.GREET,
    "INTRODUCE": SocialActionKind.INTRODUCE,
    "ASK_FOLLOW_UP": SocialActionKind.ASK_FOLLOW_UP,
    "ACKNOWLEDGE_COMMITMENT": SocialActionKind.ACKNOWLEDGE_CORRECTION,
    "DECLINE_TO_ANSWER": SocialActionKind.SILENCE,
}


def stage_selected_decision038(decision: ActorDecision, *, proposal_id: str,
                               expected_world_version: int) -> PendingSocialProposal038:
    if decision.runtime_mutated:
        raise StagedActionError("DECISION_ALREADY_MUTATED_RUNTIME")
    if not proposal_id.strip():
        raise StagedActionError("PROPOSAL_ID_REQUIRED")
    if decision.selected_action == "WAIT_AND_OBSERVE":
        raise StagedActionError("WAIT_IS_NON_ACTION_AND_CANNOT_BE_STAGED_FOR_COMMIT")
    kind = _ACTION_MAP.get(decision.selected_action)
    if kind is None:
        raise StagedActionError("SELECTED_ACTION_NOT_EXECUTABLE")
    recipient = decision.selected_recipient_id
    if not recipient or recipient == decision.actor_id:
        raise StagedActionError("VALID_RECIPIENT_REQUIRED")
    return PendingSocialProposal038(
        proposal_id, decision.actor_id, recipient, kind,
        decision.rationale, decision.selected_candidate_id,
        expected_world_version, "PENDING_RECIPIENT_RESPONSE",
        "A staged proposal is not a world event. The recipient has not responded.",
    )


def resolve_staged_proposal038(runtime, proposal: PendingSocialProposal038,
                               response: RecipientResponse, *,
                               authority_verified: bool,
                               preconditions_met: bool) -> StagedExecutionResult038:
    if proposal.status != "PENDING_RECIPIENT_RESPONSE":
        raise StagedActionError("PROPOSAL_NOT_PENDING")
    if not isinstance(response, RecipientResponse):
        raise StagedActionError("EXPLICIT_RECIPIENT_RESPONSE_REQUIRED")
    before = runtime.version
    if not authority_verified:
        return StagedExecutionResult038(
            proposal, "HOLD", before, runtime.version, (), ("AUTHORITY_NOT_VERIFIED",),
            "No Runtime commit; pending proposal remains a non-event.",
        )
    if not preconditions_met:
        return StagedExecutionResult038(
            proposal, "HOLD", before, runtime.version, (), ("PRECONDITIONS_NOT_MET",),
            "No Runtime commit; preconditions must be satisfied before execution.",
        )
    if before != proposal.staged_at_world_version:
        return StagedExecutionResult038(
            proposal, "HOLD", before, runtime.version, (), ("WORLD_VERSION_CONFLICT",),
            "World changed after proposal staging; refresh the actor view and decide again.",
        )
    action = SocialActionProposal(
        action_id=proposal.proposal_id,
        actor_id=proposal.actor_id,
        recipient_id=proposal.recipient_id,
        kind=proposal.kind,
        intent=proposal.intent,
        preconditions_met=True,
        context_note=f"selected_candidate:{proposal.selected_candidate_id}",
    )
    outcome = resolve_and_commit(
        runtime, action, response,
        expected_world_version=proposal.staged_at_world_version,
        authority_verified=True,
    )
    return StagedExecutionResult038(
        proposal, outcome.status, before, runtime.version,
        outcome.committed_event_ids, outcome.reasons,
        "Only the explicit recipient response plus verified authority and valid preconditions can produce Runtime events.",
    )
