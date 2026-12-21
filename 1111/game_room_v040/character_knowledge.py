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


@dataclass(frozen=True)
class KnowledgeObservation:
    observation_id: str
    actor_id: str
    fact_id: str
    claim: str
    source_event_id: str
    observed_at_world_version: int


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
            self._policies[policy.source_event_id] = policy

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
