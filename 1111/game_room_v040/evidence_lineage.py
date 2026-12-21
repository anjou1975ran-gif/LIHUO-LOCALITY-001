"""Evidence lineage and corroboration without echo-chamber inflation.

Repeated relays of one observation remain one origin lineage. Distinct origins
may still share incentives; this is reported as correlation risk, not proof.
No corroboration count is a truth verdict.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CorroborationError(ValueError):
    """Evidence lineage request violates ownership or provenance rules."""


class IndependenceStatus(str, Enum):
    SINGLE_LINE = "SINGLE_LINE"
    DEPENDENT_ECHO = "DEPENDENT_ECHO"
    POTENTIALLY_CORRELATED = "POTENTIALLY_CORRELATED"
    MULTIPLE_ORIGINS_UNVERIFIED = "MULTIPLE_ORIGINS_UNVERIFIED"


@dataclass(frozen=True)
class EvidenceLineage:
    evidence_id: str
    holder_id: str
    claim_id: str
    evidence_kind: str
    root_observation_id: str
    root_source_actor_id: str
    original_source_event_id: str
    relay_chain: tuple[str, ...]
    shared_interest_group_id: str | None


@dataclass(frozen=True)
class CorroborationReport:
    actor_id: str
    claim_id: str
    submitted_evidence_ids: tuple[str, ...]
    evidence_count: int
    unique_root_observation_count: int
    unique_origin_source_count: int
    relay_paths: tuple[tuple[str, ...], ...]
    shared_interest_groups: tuple[str, ...]
    independence_status: IndependenceStatus
    truth_status: str
    boundary: str


class EvidenceLineageLedger:
    def __init__(self, runtime, knowledge):
        self._runtime = runtime
        self._knowledge = knowledge
        self._items: dict[tuple[str, str], EvidenceLineage] = {}

    def _root_observation(self, observation_id: str):
        found = []
        for actor_id in self._runtime.state:
            observations = self._knowledge.view_for(actor_id)[0]
            found.extend(item for item in observations if item.observation_id == observation_id)
        if len(found) != 1:
            raise CorroborationError("ROOT_OBSERVATION_NOT_UNIQUELY_FOUND")
        return found[0]

    def add_observation(
        self, *, holder_id: str, observation_id: str, claim_id: str,
        shared_interest_group_id: str | None = None,
    ) -> EvidenceLineage:
        if holder_id not in self._runtime.state:
            raise CorroborationError("HOLDER_NOT_IN_WORLD")
        observation = next(
            (item for item in self._knowledge.view_for(holder_id)[0]
             if item.observation_id == observation_id),
            None,
        )
        if observation is None:
            raise CorroborationError("OBSERVATION_NOT_OWNED_BY_HOLDER")
        root_id = observation.parent_observation_id or observation.observation_id
        root = self._root_observation(root_id)
        chain = (root.actor_id,) if root.actor_id == holder_id else (
            root.actor_id, observation.relayed_by or holder_id, holder_id
        )
        return self._store(
            holder_id=holder_id, evidence_id=observation_id, claim_id=claim_id,
            evidence_kind="OBSERVATION", root=root, relay_chain=chain,
            shared_interest_group_id=shared_interest_group_id,
        )

    def add_rumor(
        self, *, holder_id: str, rumor_id: str, claim_id: str,
        shared_interest_group_id: str | None = None,
    ) -> EvidenceLineage:
        if holder_id not in self._runtime.state:
            raise CorroborationError("HOLDER_NOT_IN_WORLD")
        rumor = next(
            (item for item in self._knowledge.rumors_for(holder_id)
             if item.rumor_id == rumor_id),
            None,
        )
        if rumor is None:
            raise CorroborationError("RUMOR_NOT_OWNED_BY_HOLDER")
        root = self._root_observation(rumor.parent_observation_id)
        chain = rumor.relay_chain or (rumor.relay_actor_id, holder_id)
        return self._store(
            holder_id=holder_id, evidence_id=rumor_id, claim_id=claim_id,
            evidence_kind="RUMOR", root=root, relay_chain=chain,
            shared_interest_group_id=shared_interest_group_id,
        )

    def _store(
        self, *, holder_id, evidence_id, claim_id, evidence_kind,
        root, relay_chain, shared_interest_group_id,
    ):
        if not claim_id.strip():
            raise CorroborationError("CLAIM_ID_REQUIRED")
        key = (holder_id, evidence_id)
        if key in self._items:
            raise CorroborationError("EVIDENCE_ALREADY_REGISTERED")
        if shared_interest_group_id is not None and not shared_interest_group_id.strip():
            raise CorroborationError("INTEREST_GROUP_ID_INVALID")
        item = EvidenceLineage(
            evidence_id=evidence_id,
            holder_id=holder_id,
            claim_id=claim_id,
            evidence_kind=evidence_kind,
            root_observation_id=root.observation_id,
            root_source_actor_id=root.actor_id,
            original_source_event_id=root.source_event_id,
            relay_chain=tuple(relay_chain),
            shared_interest_group_id=shared_interest_group_id,
        )
        self._items[key] = item
        return item

    def lineage_for(self, holder_id: str, evidence_id: str) -> EvidenceLineage | None:
        return self._items.get((holder_id, evidence_id))

    def assess(
        self, *, actor_id: str, claim_id: str, evidence_ids: tuple[str, ...]
    ) -> CorroborationReport:
        if actor_id not in self._runtime.state:
            raise CorroborationError("ASSESSING_ACTOR_NOT_IN_WORLD")
        if not claim_id.strip() or not evidence_ids:
            raise CorroborationError("CLAIM_AND_EVIDENCE_REQUIRED")
        if len(set(evidence_ids)) != len(evidence_ids):
            raise CorroborationError("DUPLICATE_EVIDENCE_REFERENCE")
        items = []
        for evidence_id in evidence_ids:
            item = self._items.get((actor_id, evidence_id))
            if item is None:
                raise CorroborationError("EVIDENCE_NOT_REGISTERED_FOR_ACTOR")
            if item.claim_id != claim_id:
                raise CorroborationError("EVIDENCE_CLAIM_MISMATCH")
            items.append(item)

        roots = {item.root_observation_id for item in items}
        sources = {item.root_source_actor_id for item in items}
        groups = tuple(sorted({
            item.shared_interest_group_id for item in items
            if item.shared_interest_group_id is not None
        }))
        if len(items) == 1:
            status = IndependenceStatus.SINGLE_LINE
        elif len(roots) == 1 or len(sources) == 1:
            status = IndependenceStatus.DEPENDENT_ECHO
        elif groups:
            status = IndependenceStatus.POTENTIALLY_CORRELATED
        else:
            status = IndependenceStatus.MULTIPLE_ORIGINS_UNVERIFIED

        return CorroborationReport(
            actor_id=actor_id,
            claim_id=claim_id,
            submitted_evidence_ids=tuple(evidence_ids),
            evidence_count=len(items),
            unique_root_observation_count=len(roots),
            unique_origin_source_count=len(sources),
            relay_paths=tuple(item.relay_chain for item in items),
            shared_interest_groups=groups,
            independence_status=status,
            truth_status="UNRESOLVED",
            boundary=(
                "Lineage and correlation report only. Evidence count is not a truth "
                "score; shared interests are a correlation warning, not proof of deceit. "
                "No character belief or World Runtime state is changed."
            ),
        )
