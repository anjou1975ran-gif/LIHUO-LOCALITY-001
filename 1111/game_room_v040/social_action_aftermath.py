"""Actor-specific observations and relationship revisions after social actions.

World Runtime events remain the record of what happened. This ledger separately
records what an authorized character noticed and how that character assessed
one relationship. No event is treated as a universal social conclusion.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


class AftermathError(ValueError):
    """An observation or relationship revision violates provenance rules."""


@dataclass(frozen=True)
class ActionObservationPolicy:
    event_id: str
    authorized_observers: tuple[str, ...]


@dataclass(frozen=True)
class ActionObservation:
    observation_id: str
    observer_id: str
    event_id: str
    action_id: str
    event_type: str
    observed_entity_id: str
    observed_attribute: str
    observed_value: object
    interpretation: str
    confidence: float
    uncertainty_label: str
    recorded_at_world_version: int


@dataclass(frozen=True)
class RelationshipRevision:
    revision_id: str
    actor_id: str
    counterpart_id: str
    action_id: str
    basis_observation_id: str
    familiarity: float
    trust: float
    respect: float
    relationship_stakes: float
    confidence: float
    interpretation: str
    uncertainty_label: str
    version_number: int
    supersedes_revision_id: str | None
    recorded_at_world_version: int


class SocialActionAftermathLedger:
    """Append-only, observer-owned post-action evidence and relationship views."""

    SOCIAL_EVENT_TYPES = {
        "SOCIAL_ACTION_PERFORMED",
        "SOCIAL_RESPONSE_RECORDED",
    }

    def __init__(
        self, runtime, policies: Iterable[ActionObservationPolicy]
    ):
        self._runtime = runtime
        self._events = {event.event_id: event for event in runtime.events}
        self._policies = {}
        self._observations: dict[str, list[ActionObservation]] = {}
        self._observation_ids: set[str] = set()
        self._revisions: dict[tuple[str, str], list[RelationshipRevision]] = {}
        self._revision_ids: set[str] = set()

        for policy in policies:
            event = self._events.get(policy.event_id)
            if event is None:
                raise AftermathError("POLICY_EVENT_NOT_IN_RUNTIME")
            if event.event_type not in self.SOCIAL_EVENT_TYPES:
                raise AftermathError("POLICY_EVENT_NOT_SOCIAL_ACTION")
            if not policy.authorized_observers:
                raise AftermathError("AUTHORIZED_OBSERVERS_REQUIRED")
            if len(set(policy.authorized_observers)) != len(policy.authorized_observers):
                raise AftermathError("DUPLICATE_AUTHORIZED_OBSERVER")
            if any(actor not in runtime.state for actor in policy.authorized_observers):
                raise AftermathError("AUTHORIZED_OBSERVER_NOT_IN_WORLD")
            if policy.event_id in self._policies:
                raise AftermathError("DUPLICATE_OBSERVATION_POLICY")
            self._policies[policy.event_id] = policy

    def observe(
        self,
        *,
        observer_id: str,
        event_id: str,
        observation_id: str,
        interpretation: str,
        confidence: float,
        uncertainty_label: str,
    ) -> ActionObservation:
        if observer_id not in self._runtime.state:
            raise AftermathError("OBSERVER_NOT_IN_WORLD")
        event = self._events.get(event_id)
        if event is None:
            raise AftermathError("EVENT_NOT_IN_SNAPSHOT")
        policy = self._policies.get(event_id)
        if policy is None or observer_id not in policy.authorized_observers:
            raise AftermathError("OBSERVER_NOT_AUTHORIZED_FOR_EVENT")
        if event.event_type not in self.SOCIAL_EVENT_TYPES:
            raise AftermathError("EVENT_NOT_SOCIAL_ACTION")
        if not observation_id.strip() or observation_id in self._observation_ids:
            raise AftermathError("OBSERVATION_ID_INVALID_OR_DUPLICATE")
        if not interpretation.strip() or not uncertainty_label.strip():
            raise AftermathError("INTERPRETATION_AND_UNCERTAINTY_REQUIRED")
        if not isinstance(confidence, (int, float)) or not (0.0 <= confidence <= 1.0):
            raise AftermathError("OBSERVATION_CONFIDENCE_OUT_OF_RANGE")
        value = event.value
        action_id = value.get("action_id") if isinstance(value, dict) else None
        if not action_id:
            raise AftermathError("SOCIAL_EVENT_ACTION_ID_MISSING")
        record = ActionObservation(
            observation_id=observation_id,
            observer_id=observer_id,
            event_id=event_id,
            action_id=action_id,
            event_type=event.event_type,
            observed_entity_id=event.entity_id,
            observed_attribute=event.attribute,
            observed_value=value,
            interpretation=interpretation,
            confidence=float(confidence),
            uncertainty_label=uncertainty_label,
            recorded_at_world_version=self._runtime.version,
        )
        self._observations.setdefault(observer_id, []).append(record)
        self._observation_ids.add(observation_id)
        return record

    def observations_for(self, observer_id: str) -> tuple[ActionObservation, ...]:
        if observer_id not in self._runtime.state:
            raise AftermathError("OBSERVER_NOT_IN_WORLD")
        return tuple(self._observations.get(observer_id, ()))

    def add_relationship_revision(
        self,
        *,
        actor_id: str,
        counterpart_id: str,
        revision_id: str,
        basis_observation_id: str,
        familiarity: float,
        trust: float,
        respect: float,
        relationship_stakes: float,
        confidence: float,
        interpretation: str,
        uncertainty_label: str,
        supersedes_revision_id: str | None = None,
    ) -> RelationshipRevision:
        if actor_id not in self._runtime.state:
            raise AftermathError("ACTOR_NOT_IN_WORLD")
        if counterpart_id not in self._runtime.state:
            raise AftermathError("COUNTERPART_NOT_IN_WORLD")
        if actor_id == counterpart_id:
            raise AftermathError("SELF_RELATIONSHIP_NOT_ALLOWED")
        if not revision_id.strip() or revision_id in self._revision_ids:
            raise AftermathError("REVISION_ID_INVALID_OR_DUPLICATE")
        if not interpretation.strip() or not uncertainty_label.strip():
            raise AftermathError("RELATIONSHIP_INTERPRETATION_REQUIRED")
        scores = (familiarity, trust, respect, relationship_stakes, confidence)
        if any(not isinstance(value, (int, float)) or not (0.0 <= value <= 1.0)
               for value in scores):
            raise AftermathError("RELATIONSHIP_SCORE_OUT_OF_RANGE")
        observation = next(
            (item for item in self._observations.get(actor_id, ())
             if item.observation_id == basis_observation_id),
            None,
        )
        if observation is None:
            raise AftermathError("RELATIONSHIP_BASIS_NOT_OWNED_BY_ACTOR")
        key = (actor_id, counterpart_id)
        history = self._revisions.get(key, ())
        if history:
            if supersedes_revision_id != history[-1].revision_id:
                raise AftermathError("STALE_RELATIONSHIP_REVISION")
        elif supersedes_revision_id is not None:
            raise AftermathError("RELATIONSHIP_SUPERSEDES_MISSING_HISTORY")
        revision = RelationshipRevision(
            revision_id=revision_id,
            actor_id=actor_id,
            counterpart_id=counterpart_id,
            action_id=observation.action_id,
            basis_observation_id=basis_observation_id,
            familiarity=float(familiarity),
            trust=float(trust),
            respect=float(respect),
            relationship_stakes=float(relationship_stakes),
            confidence=float(confidence),
            interpretation=interpretation,
            uncertainty_label=uncertainty_label,
            version_number=len(history) + 1,
            supersedes_revision_id=supersedes_revision_id,
            recorded_at_world_version=self._runtime.version,
        )
        self._revisions.setdefault(key, []).append(revision)
        self._revision_ids.add(revision_id)
        return revision

    def relationship_history(
        self, actor_id: str, counterpart_id: str
    ) -> tuple[RelationshipRevision, ...]:
        if actor_id not in self._runtime.state:
            raise AftermathError("ACTOR_NOT_IN_WORLD")
        return tuple(self._revisions.get((actor_id, counterpart_id), ()))

    def current_relationship(
        self, actor_id: str, counterpart_id: str
    ) -> RelationshipRevision | None:
        history = self.relationship_history(actor_id, counterpart_id)
        return history[-1] if history else None
