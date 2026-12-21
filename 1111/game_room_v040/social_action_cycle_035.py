"""Explicit banquet action -> independent response -> authorized observations.

The coordinator commits no action on its own. The caller supplies an actor
proposal, the recipient's independently authored response, authority and
preconditions, plus explicit observer policies. Only committed Runtime events
can enter the aftermath ledger.
"""
from dataclasses import dataclass
from typing import Mapping

from social_actions import (
    RecipientResponse, SocialActionProposal, resolve_and_commit,
)
from social_action_aftermath import (
    ActionObservationPolicy, SocialActionAftermathLedger,
)


class SocialCycleError(ValueError):
    pass


@dataclass(frozen=True)
class ObservationInput:
    observer_id: str
    event_id: str
    observation_id: str
    interpretation: str
    confidence: float
    uncertainty_label: str


@dataclass(frozen=True)
class SocialCycleResult:
    outcome: object
    aftermath: object | None
    observations: tuple[object, ...]
    boundary: str


def execute_social_cycle(
    runtime,
    proposal: SocialActionProposal,
    recipient_response: RecipientResponse,
    *,
    expected_world_version: int,
    authority_verified: bool,
    authorized_observers_by_event: Mapping[str, tuple[str, ...]],
    observations: tuple[ObservationInput, ...] = (),
) -> SocialCycleResult:
    """Commit the two-party event pair, then record only authorized observations."""
    outcome = resolve_and_commit(
        runtime, proposal, recipient_response,
        expected_world_version=expected_world_version,
        authority_verified=authority_verified,
    )
    if outcome.status not in ("COMMITTED", "IDEMPOTENT_REPLAY"):
        if observations:
            raise SocialCycleError("UNCOMMITTED_ACTION_CANNOT_HAVE_OBSERVATIONS")
        if authorized_observers_by_event:
            raise SocialCycleError("UNCOMMITTED_ACTION_CANNOT_HAVE_OBSERVER_POLICIES")
        return SocialCycleResult(
            outcome, None, (),
            "No Runtime commit; no aftermath ledger or observations were created.",
        )

    if len(outcome.committed_event_ids) != 2:
        raise SocialCycleError("SOCIAL_ACTION_EVENT_PAIR_REQUIRED")
    event_ids = set(outcome.committed_event_ids)
    if set(authorized_observers_by_event) != event_ids:
        raise SocialCycleError("OBSERVER_POLICIES_MUST_MATCH_COMMITTED_EVENT_PAIR")

    policies = tuple(
        ActionObservationPolicy(event_id, tuple(authorized_observers_by_event[event_id]))
        for event_id in outcome.committed_event_ids
    )
    aftermath = SocialActionAftermathLedger(runtime, policies)
    records = []
    for item in observations:
        if item.event_id not in event_ids:
            raise SocialCycleError("OBSERVATION_EVENT_NOT_IN_ACTION_PAIR")
        records.append(aftermath.observe(
            observer_id=item.observer_id,
            event_id=item.event_id,
            observation_id=item.observation_id,
            interpretation=item.interpretation,
            confidence=item.confidence,
            uncertainty_label=item.uncertainty_label,
        ))
    return SocialCycleResult(
        outcome, aftermath, tuple(records),
        "Runtime events are canonical. Observations are actor-owned and policy-scoped; no automatic sharing or universal interpretation occurs.",
    )
