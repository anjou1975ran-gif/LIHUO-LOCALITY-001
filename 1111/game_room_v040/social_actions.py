"""Social action proposals and independently authored responses.

A proposal records intent; it does not imply acceptance. The response is a
separate input, and only a validated World Runtime transaction changes state.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


class SocialActionError(ValueError):
    """Social action or response violates its contract."""


class SocialActionKind(str, Enum):
    GREET = "GREET"
    SILENCE = "SILENCE"
    TOAST = "TOAST"
    CHANGE_TOPIC = "CHANGE_TOPIC"
    INTRODUCE = "INTRODUCE"
    LEAVE = "LEAVE"
    ACKNOWLEDGE_CORRECTION = "ACKNOWLEDGE_CORRECTION"
    ASK_FOLLOW_UP = "ASK_FOLLOW_UP"
    VERIFY_INDEPENDENTLY = "VERIFY_INDEPENDENTLY"
    STATE_DISAGREEMENT = "STATE_DISAGREEMENT"
    WAIT_AND_OBSERVE = "WAIT_AND_OBSERVE"


class RecipientResponse(str, Enum):
    ACCEPT = "ACCEPT"
    DECLINE = "DECLINE"
    IGNORE = "IGNORE"
    COUNTER = "COUNTER"


@dataclass(frozen=True)
class SocialActionProposal:
    action_id: str
    actor_id: str
    recipient_id: str
    kind: SocialActionKind
    intent: str
    preconditions_met: bool
    context_note: str = ""


@dataclass(frozen=True)
class SocialActionOutcome:
    action_id: str
    actor_id: str
    recipient_id: str
    kind: SocialActionKind
    intent: str
    recipient_response: RecipientResponse
    consequence_label: str
    committed_event_ids: tuple[str, ...]
    world_version: int
    status: str
    reasons: tuple[str, ...]


def resolve_and_commit(
    runtime: WorldRuntime,
    proposal: SocialActionProposal,
    response: RecipientResponse,
    *,
    expected_world_version: int,
    authority_verified: bool,
) -> SocialActionOutcome:
    """Commit actor intent and recipient response as separate world facts."""
    if not proposal.action_id.strip() or not proposal.intent.strip():
        raise SocialActionError("ACTION_ID_AND_INTENT_REQUIRED")
    if proposal.actor_id not in runtime.state:
        raise SocialActionError("ACTOR_NOT_IN_WORLD")
    if proposal.recipient_id not in runtime.state:
        raise SocialActionError("RECIPIENT_NOT_IN_WORLD")
    if proposal.actor_id == proposal.recipient_id:
        raise SocialActionError("SELF_INTERACTION_NOT_ALLOWED")
    if not isinstance(proposal.kind, SocialActionKind):
        raise SocialActionError("SOCIAL_ACTION_KIND_INVALID")
    if not isinstance(response, RecipientResponse):
        raise SocialActionError("RECIPIENT_RESPONSE_ENUM_REQUIRED")
    if not proposal.preconditions_met:
        raise SocialActionError("ACTION_PRECONDITIONS_NOT_MET")

    consequence = {
        RecipientResponse.ACCEPT: "RESPONSE_ACCEPTED",
        RecipientResponse.DECLINE: "RESPONSE_DECLINED",
        RecipientResponse.IGNORE: "NO_ACKNOWLEDGEMENT",
        RecipientResponse.COUNTER: "COUNTER_RESPONSE",
    }[response]
    tx = WorldTransaction(
        transaction_id=f"social-action:{proposal.action_id}",
        idempotency_key=f"social-action-idem:{proposal.action_id}",
        world_id=runtime.world_id,
        actor_id=proposal.actor_id,
        expected_version=expected_world_version,
        operations=(
            {
                "entity_id": proposal.actor_id,
                "attribute": "last_social_action",
                "event_type": "SOCIAL_ACTION_PERFORMED",
                "value": {
                    "action_id": proposal.action_id,
                    "kind": proposal.kind.value,
                    "recipient_id": proposal.recipient_id,
                    "intent": proposal.intent,
                    "context_note": proposal.context_note,
                },
            },
            {
                "entity_id": proposal.recipient_id,
                "attribute": "last_social_response",
                "event_type": "SOCIAL_RESPONSE_RECORDED",
                "value": {
                    "action_id": proposal.action_id,
                    "actor_id": proposal.actor_id,
                    "response": response.value,
                    "consequence": consequence,
                },
            },
        ),
        authority_verified=authority_verified,
        preconditions_met=True,
    )
    committed = runtime.commit(tx)
    return SocialActionOutcome(
        action_id=proposal.action_id,
        actor_id=proposal.actor_id,
        recipient_id=proposal.recipient_id,
        kind=proposal.kind,
        intent=proposal.intent,
        recipient_response=response,
        consequence_label=consequence,
        committed_event_ids=committed.committed_event_ids,
        world_version=committed.world_version,
        status=committed.status.value,
        reasons=committed.reasons,
    )
