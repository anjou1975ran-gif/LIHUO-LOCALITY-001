"""Actor-scoped knowledge projection over verified World Runtime events.

Knowledge is not world truth. This module records what a character is
authorized to observe and what that character has actually observed.
Beliefs are separate, actor-owned interpretations of known fact IDs.
This is an isolated reference prototype; it does not persist SAVE data.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class KnowledgeError(ValueError):
    """A knowledge operation violates evidence or information boundaries."""


class Visibility(str, Enum):
    PUBLIC = "public"
    PARTICIPANTS = "participants"
    PRIVATE = "private"


@dataclass(frozen=True)
class FactSourcePolicy:
    source_event_id: str
    fact_id: str
    canonical_claim: str
    visibility: Visibility
    authorized_observers: tuple[str, ...] = ()
    authorized_relays: tuple[tuple[str, str], ...] = ()


@dataclass(frozen=True)
class KnowledgeObservation:
    observation_id: str
    actor_id: str
    fact_id: str
    claim: str
    source_event_id: str
    observed_at_world_version: int
    relayed_by: str | None = None
    parent_observation_id: str | None = None


@dataclass(frozen=True)
class InformationRumor:
    rumor_id: str
    recipient_id: str
    relay_actor_id: str
    fact_id: str
    original_source_event_id: str
    parent_observation_id: str
    transmitted_claim: str
    transformation: str
    uncertainty_label: str


@dataclass(frozen=True)
class CharacterBelief:
    belief_id: str
    actor_id: str
    statement: str
    basis_fact_ids: tuple[str, ...]
    formed_at_world_version: int


class CharacterKnowledgeLedger:
    """Append-only, actor-scoped knowledge and belief records.

    The ledger reads event evidence from a WorldRuntime-like object exposing
    `world_id`, `version`, `events`, and `state`. It never writes to that
    runtime and never infers visibility from LLM context.
    """

    def __init__(self, runtime, source_policies: Iterable[FactSourcePolicy]):
        self._runtime = runtime
        self._policies = {}
        self._observations: dict[str, list[KnowledgeObservation]] = {}
        self._beliefs: dict[str, list[CharacterBelief]] = {}
        self._rumors: dict[str, list[InformationRumor]] = {}
        self._rumor_ids: set[str] = set()
        self._observation_ids: set[str] = set()
        self._belief_ids: set[tuple[str, str]] = set()
        self._event_by_id = {event.event_id: event for event in runtime.events}
        for policy in source_policies:
            if policy.source_event_id not in self._event_by_id:
                raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
            if policy.source_event_id in self._policies:
                raise KnowledgeError("DUPLICATE_SOURCE_POLICY")
            if not policy.fact_id.strip() or not policy.canonical_claim.strip():
                raise KnowledgeError("FACT_ID_AND_CLAIM_REQUIRED")
            if not isinstance(policy.visibility, Visibility):
                raise KnowledgeError("VISIBILITY_ENUM_REQUIRED")
            if len(set(policy.authorized_observers)) != len(policy.authorized_observers):
                raise KnowledgeError("DUPLICATE_AUTHORIZED_OBSERVER")
            if len(set(policy.authorized_relays)) != len(policy.authorized_relays):
                raise KnowledgeError("DUPLICATE_AUTHORIZED_RELAY")
            self._policies[policy.source_event_id] = policy

    def can_access_source(self, actor_id: str, source_event_id: str) -> bool:
        """Return whether this actor may directly observe this event source."""
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if source_event_id not in self._event_by_id:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        policy = self._policies.get(source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        return (
            policy.visibility is Visibility.PUBLIC
            or actor_id in policy.authorized_observers
        )

    def source_event(self, source_event_id: str):
        """Return the immutable World Runtime event used as source evidence."""
        event = self._event_by_id.get(source_event_id)
        if event is None:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        return event

    def observe(
        self, actor_id: str, source_event_id: str, fact_id: str, claim: str
    ) -> KnowledgeObservation:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        event = self._event_by_id.get(source_event_id)
        if event is None:
            raise KnowledgeError("SOURCE_EVENT_NOT_IN_WORLD_LEDGER")
        policy = self._policies.get(source_event_id)
        if policy is None:
            raise KnowledgeError("SOURCE_POLICY_MISSING")
        if policy.fact_id != fact_id or policy.canonical_claim != claim:
            raise KnowledgeError("CLAIM_NOT_GROUNDED_IN_SOURCE")
        if policy.visibility is not Visibility.PUBLIC:
            if actor_id not in policy.authorized_observers:
                raise KnowledgeError("KNOWLEDGE_ACCESS_DENIED")
        if event.sequence > self._runtime.version:
            raise KnowledgeError("SOURCE_EVENT_FROM_FUTURE")

        observation_id = f"{actor_id}:{fact_id}:{source_event_id}"
        if observation_id in self._observation_ids:
            raise KnowledgeError("OBSERVATION_ALREADY_RECORDED")
        record = KnowledgeObservation(
            observation_id=observation_id,
            actor_id=actor_id,
            fact_id=fact_id,
            claim=claim,
            source_event_id=source_event_id,
            observed_at_world_version=self._runtime.version,
        )
        self._observations.setdefault(actor_id, []).append(record)
        self._observation_ids.add(observation_id)
        return record

    def relay(
        self,
        relay_actor_id: str,
        recipient_id: str,
        fact_id: str,
        transmitted_claim: str,
        *,
        transformation: str = "exact",
        uncertainty_label: str = "",
    ):
        """Forward a known fact exactly, or record a traceable rumor.

        Exact forwarding adds a recipient observation only when the source
        policy explicitly authorizes this actor-recipient pair. A paraphrase
        or distortion is stored as a rumor, never silently promoted to fact.
        """
        if relay_actor_id not in self._runtime.state or recipient_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        parent = next(
            (item for item in reversed(self._observations.get(relay_actor_id, ()))
             if item.fact_id == fact_id),
            None,
        )
        if parent is None:
            raise KnowledgeError("RELAY_SOURCE_NOT_KNOWN")
        policy = self._policies[parent.source_event_id]
        if (relay_actor_id, recipient_id) not in policy.authorized_relays:
            raise KnowledgeError("RELAY_NOT_AUTHORIZED")
        if transformation == "exact":
            if transmitted_claim != parent.claim:
                raise KnowledgeError("RELAY_CLAIM_MISMATCH")
            observation_id = (
                f"{recipient_id}:{fact_id}:{parent.source_event_id}:"
                f"via:{relay_actor_id}:{parent.observation_id}"
            )
            if observation_id in self._observation_ids:
                raise KnowledgeError("OBSERVATION_ALREADY_RECORDED")
            record = KnowledgeObservation(
                observation_id=observation_id,
                actor_id=recipient_id,
                fact_id=fact_id,
                claim=parent.claim,
                source_event_id=parent.source_event_id,
                observed_at_world_version=self._runtime.version,
                relayed_by=relay_actor_id,
                parent_observation_id=parent.observation_id,
            )
            self._observations.setdefault(recipient_id, []).append(record)
            self._observation_ids.add(observation_id)
            return record
        if transformation not in ("paraphrase", "distorted"):
            raise KnowledgeError("RELAY_TRANSFORMATION_INVALID")
        if not transmitted_claim.strip() or not uncertainty_label.strip():
            raise KnowledgeError("RUMOR_REQUIRES_CLAIM_AND_UNCERTAINTY")
        rumor_id = (
            f"{recipient_id}:{fact_id}:rumor:{relay_actor_id}:"
            f"{parent.observation_id}"
        )
        if rumor_id in self._rumor_ids:
            raise KnowledgeError("RUMOR_ALREADY_RECORDED")
        rumor = InformationRumor(
            rumor_id=rumor_id,
            recipient_id=recipient_id,
            relay_actor_id=relay_actor_id,
            fact_id=fact_id,
            original_source_event_id=parent.source_event_id,
            parent_observation_id=parent.observation_id,
            transmitted_claim=transmitted_claim,
            transformation=transformation,
            uncertainty_label=uncertainty_label,
        )
        self._rumors.setdefault(recipient_id, []).append(rumor)
        self._rumor_ids.add(rumor_id)
        return rumor

    def rumors_for(self, actor_id: str) -> tuple[InformationRumor, ...]:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        return tuple(self._rumors.get(actor_id, ()))

    def record_belief(
        self,
        actor_id: str,
        belief_id: str,
        statement: str,
        basis_fact_ids: Iterable[str],
    ) -> CharacterBelief:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        if not belief_id.strip() or not statement.strip():
            raise KnowledgeError("BELIEF_ID_AND_STATEMENT_REQUIRED")
        key = (actor_id, belief_id)
        if key in self._belief_ids:
            raise KnowledgeError("BELIEF_ID_ALREADY_RECORDED")
        basis = tuple(basis_fact_ids)
        if not basis:
            raise KnowledgeError("BELIEF_REQUIRES_KNOWN_BASIS")
        known = {item.fact_id for item in self._observations.get(actor_id, ())}
        if not set(basis).issubset(known):
            raise KnowledgeError("BELIEF_BASIS_NOT_KNOWN_BY_ACTOR")
        belief = CharacterBelief(
            belief_id=belief_id,
            actor_id=actor_id,
            statement=statement,
            basis_fact_ids=basis,
            formed_at_world_version=self._runtime.version,
        )
        self._beliefs.setdefault(actor_id, []).append(belief)
        self._belief_ids.add(key)
        return belief

    def view_for(self, actor_id: str) -> tuple[tuple[KnowledgeObservation, ...], tuple[CharacterBelief, ...]]:
        if actor_id not in self._runtime.state:
            raise KnowledgeError("CHARACTER_NOT_IN_WORLD")
        return (
            tuple(self._observations.get(actor_id, ())),
            tuple(self._beliefs.get(actor_id, ())),
        )

    def world_ledger_unchanged(self) -> bool:
        """The knowledge layer must not mutate the source Runtime."""
        return (
            len(self._runtime.events) == len(self._event_by_id)
            and all(
                self._runtime.events[index].event_id == event_id
                for index, event_id in enumerate(self._event_by_id)
            )
        )
