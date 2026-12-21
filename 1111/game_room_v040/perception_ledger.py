"""Actor-owned perception and append-only belief revision prototype."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable

from character_knowledge import CharacterKnowledgeLedger, KnowledgeError


class PerceptionError(ValueError):
    """Perception or belief evidence violates actor-scoped provenance."""


class PerceptionMode(str, Enum):
    DIRECT = "direct"
    PARTIAL = "partial"
    HEARSAY = "hearsay"
    INFERENCE = "inference"


@dataclass(frozen=True)
class PerceptionRecord:
    perception_id: str
    actor_id: str
    mode: PerceptionMode
    content: str
    source_event_id: str | None
    source_actor_id: str | None
    source_rumor_id: str | None
    basis_fact_ids: tuple[str, ...]
    basis_perception_ids: tuple[str, ...]
    reliability_label: str
    uncertainty_label: str
    recorded_at_world_version: int
    root_observation_id: str | None = None
    relay_chain: tuple[str, ...] = ()


@dataclass(frozen=True)
class BeliefVersion:
    version_id: str
    belief_id: str
    actor_id: str
    version_number: int
    statement: str
    basis_fact_ids: tuple[str, ...]
    basis_perception_ids: tuple[str, ...]
    revision_reason: str
    supersedes_version_id: str | None
    recorded_at_world_version: int


class PerceptionLedger:
    """Stores actor-scoped perceptions and append-only belief versions.

    Direct/partial perceptions require source access. Hearsay requires an
    existing rumor received by that actor. Inferences require actor-owned
    evidence. None of these records mutate World Runtime or canonical facts.
    """

    RELIABILITY_LABELS = {"high", "medium", "low", "unverified"}

    def __init__(self, knowledge: CharacterKnowledgeLedger):
        self._knowledge = knowledge
        self._runtime = knowledge._runtime
        self._perceptions: dict[str, list[PerceptionRecord]] = {}
        self._perception_ids: set[tuple[str, str]] = set()
        self._belief_versions: dict[tuple[str, str], list[BeliefVersion]] = {}
        self._version_ids: set[str] = set()

    def _validate_basis(
        self, actor_id: str, fact_ids: tuple[str, ...], perception_ids: tuple[str, ...]
    ) -> None:
        known_facts = {item.fact_id for item in self._knowledge.view_for(actor_id)[0]}
        known_perceptions = {
            item.perception_id for item in self._perceptions.get(actor_id, ())
        }
        if not set(fact_ids).issubset(known_facts):
            raise PerceptionError("BASIS_FACT_NOT_KNOWN_BY_ACTOR")
        if not set(perception_ids).issubset(known_perceptions):
            raise PerceptionError("BASIS_PERCEPTION_NOT_OWNED_BY_ACTOR")
        if not fact_ids and not perception_ids:
            raise PerceptionError("EVIDENCE_BASIS_REQUIRED")

    def record_perception(
        self,
        actor_id: str,
        perception_id: str,
        mode: PerceptionMode,
        content: str,
        *,
        source_event_id: str | None = None,
        source_rumor_id: str | None = None,
        basis_fact_ids: Iterable[str] = (),
        basis_perception_ids: Iterable[str] = (),
        reliability_label: str = "unverified",
        uncertainty_label: str = "uncertain",
    ) -> PerceptionRecord:
        if actor_id not in self._runtime.state:
            raise PerceptionError("CHARACTER_NOT_IN_WORLD")
        if not perception_id.strip() or not content.strip():
            raise PerceptionError("PERCEPTION_ID_AND_CONTENT_REQUIRED")
        if not isinstance(mode, PerceptionMode):
            raise PerceptionError("PERCEPTION_MODE_ENUM_REQUIRED")
        if reliability_label not in self.RELIABILITY_LABELS:
            raise PerceptionError("RELIABILITY_LABEL_INVALID")
        if not uncertainty_label.strip():
            raise PerceptionError("UNCERTAINTY_LABEL_REQUIRED")
        key = (actor_id, perception_id)
        if key in self._perception_ids:
            raise PerceptionError("PERCEPTION_ID_ALREADY_RECORDED")

        facts = tuple(basis_fact_ids)
        perceptions = tuple(basis_perception_ids)
        source_actor_id = None
        root_observation_id = None
        relay_chain = ()

        if mode in (PerceptionMode.DIRECT, PerceptionMode.PARTIAL):
            if source_event_id is None or source_rumor_id is not None:
                raise PerceptionError("DIRECT_PERCEPTION_REQUIRES_WORLD_EVENT")
            if facts or perceptions:
                raise PerceptionError("DIRECT_PERCEPTION_CANNOT_CLAIM_INFERENTIAL_BASIS")
            if not self._knowledge.can_access_source(actor_id, source_event_id):
                raise PerceptionError("DIRECT_SOURCE_ACCESS_DENIED")
            source_actor_id = self._knowledge.source_event(source_event_id).actor_id
            if mode is PerceptionMode.DIRECT:
                canonical_claim = self._knowledge.canonical_claim_for(source_event_id)
                if content != canonical_claim:
                    raise PerceptionError("DIRECT_CONTENT_NOT_CANONICAL_SOURCE_CLAIM")
        elif mode is PerceptionMode.HEARSAY:
            if source_event_id is not None or source_rumor_id is None:
                raise PerceptionError("HEARSAY_REQUIRES_RECEIVED_RUMOR")
            rumor = next(
                (item for item in self._knowledge.rumors_for(actor_id)
                 if item.rumor_id == source_rumor_id),
                None,
            )
            if rumor is None:
                raise PerceptionError("RUMOR_NOT_RECEIVED_BY_ACTOR")
            if content != rumor.transmitted_claim:
                raise PerceptionError("HEARSAY_CONTENT_MISMATCH")
            source_event_id = rumor.original_source_event_id
            source_actor_id = rumor.relay_chain[0] if rumor.relay_chain else rumor.relay_actor_id
            root_observation_id = rumor.parent_observation_id
            relay_chain = rumor.relay_chain
        elif mode is PerceptionMode.INFERENCE:
            if source_event_id is not None or source_rumor_id is not None:
                raise PerceptionError("INFERENCE_CANNOT_CLAIM_DIRECT_SOURCE")
            self._validate_basis(actor_id, facts, perceptions)
        record = PerceptionRecord(
            perception_id=perception_id,
            actor_id=actor_id,
            mode=mode,
            content=content,
            source_event_id=source_event_id,
            source_actor_id=source_actor_id,
            source_rumor_id=source_rumor_id,
            basis_fact_ids=facts,
            basis_perception_ids=perceptions,
            reliability_label=reliability_label,
            uncertainty_label=uncertainty_label,
            recorded_at_world_version=self._runtime.version,
            root_observation_id=root_observation_id,
            relay_chain=relay_chain,
        )
        self._perceptions.setdefault(actor_id, []).append(record)
        self._perception_ids.add(key)
        return record

    def create_belief(
        self,
        actor_id: str,
        belief_id: str,
        version_id: str,
        statement: str,
        *,
        basis_fact_ids: Iterable[str] = (),
        basis_perception_ids: Iterable[str] = (),
    ) -> BeliefVersion:
        if actor_id not in self._runtime.state:
            raise PerceptionError("CHARACTER_NOT_IN_WORLD")
        if not belief_id.strip() or not version_id.strip() or not statement.strip():
            raise PerceptionError("BELIEF_FIELDS_REQUIRED")
        key = (actor_id, belief_id)
        if key in self._belief_versions:
            raise PerceptionError("BELIEF_ALREADY_EXISTS")
        if version_id in self._version_ids:
            raise PerceptionError("BELIEF_VERSION_ID_COLLISION")
        facts, perceptions = tuple(basis_fact_ids), tuple(basis_perception_ids)
        self._validate_basis(actor_id, facts, perceptions)
        version = BeliefVersion(
            version_id=version_id, belief_id=belief_id, actor_id=actor_id,
            version_number=1, statement=statement,
            basis_fact_ids=facts, basis_perception_ids=perceptions,
            revision_reason="initial", supersedes_version_id=None,
            recorded_at_world_version=self._runtime.version,
        )
        self._belief_versions[key] = [version]
        self._version_ids.add(version_id)
        return version

    def revise_belief(
        self,
        actor_id: str,
        belief_id: str,
        version_id: str,
        statement: str,
        *,
        supersedes_version_id: str,
        revision_reason: str,
        basis_fact_ids: Iterable[str] = (),
        basis_perception_ids: Iterable[str] = (),
    ) -> BeliefVersion:
        key = (actor_id, belief_id)
        history = self._belief_versions.get(key)
        if not history:
            raise PerceptionError("BELIEF_NOT_FOUND_FOR_ACTOR")
        if history[-1].version_id != supersedes_version_id:
            raise PerceptionError("STALE_BELIEF_REVISION")
        if not version_id.strip() or not statement.strip() or not revision_reason.strip():
            raise PerceptionError("REVISION_FIELDS_REQUIRED")
        if version_id in self._version_ids:
            raise PerceptionError("BELIEF_VERSION_ID_COLLISION")
        facts, perceptions = tuple(basis_fact_ids), tuple(basis_perception_ids)
        self._validate_basis(actor_id, facts, perceptions)
        version = BeliefVersion(
            version_id=version_id, belief_id=belief_id, actor_id=actor_id,
            version_number=history[-1].version_number + 1,
            statement=statement, basis_fact_ids=facts,
            basis_perception_ids=perceptions,
            revision_reason=revision_reason,
            supersedes_version_id=supersedes_version_id,
            recorded_at_world_version=self._runtime.version,
        )
        history.append(version)
        self._version_ids.add(version_id)
        return version

    def perceptions_for(self, actor_id: str) -> tuple[PerceptionRecord, ...]:
        if actor_id not in self._runtime.state:
            raise PerceptionError("CHARACTER_NOT_IN_WORLD")
        return tuple(self._perceptions.get(actor_id, ()))

    def belief_history(self, actor_id: str, belief_id: str) -> tuple[BeliefVersion, ...]:
        if actor_id not in self._runtime.state:
            raise PerceptionError("CHARACTER_NOT_IN_WORLD")
        return tuple(self._belief_versions.get((actor_id, belief_id), ()))
