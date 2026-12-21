"""Append-only, actor-local relationship assessment revisions.

A single interaction never mutates a global relationship truth. A character may
revise its own assessment only with evidence it actually owns and a reason.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RelationshipHistoryError(ValueError):
    """Relationship revision violates ownership, evidence, or version rules."""


class RelationshipEvidenceKind(str, Enum):
    FACT = "fact"
    PERCEPTION = "perception"
    RUMOR = "rumor"


@dataclass(frozen=True)
class RelationshipVersion:
    version_id: str
    actor_id: str
    counterpart_id: str
    version_number: int
    familiarity: float
    trust: float
    respect: float
    relationship_stakes: float
    confidence: float
    evidence_kind: RelationshipEvidenceKind
    evidence_ref: str
    uncertainty_label: str
    revision_reason: str
    supersedes_version_id: str | None
    recorded_at_world_version: int


class RelationshipAssessmentHistory:
    """Versioned relationship beliefs, isolated to each observing character."""

    def __init__(self, runtime, knowledge, perceptions):
        self._runtime = runtime
        self._knowledge = knowledge
        self._perceptions = perceptions
        self._history: dict[tuple[str, str], list[RelationshipVersion]] = {}
        self._version_ids: set[str] = set()

    def _validate(self, actor_id, counterpart_id, evidence_kind, evidence_ref):
        if actor_id not in self._runtime.state:
            raise RelationshipHistoryError("ACTOR_NOT_IN_WORLD")
        if counterpart_id not in self._runtime.state:
            raise RelationshipHistoryError("COUNTERPART_NOT_IN_WORLD")
        if actor_id == counterpart_id:
            raise RelationshipHistoryError("SELF_RELATIONSHIP_NOT_ALLOWED")
        if not evidence_ref.strip():
            raise RelationshipHistoryError("RELATIONSHIP_EVIDENCE_REQUIRED")
        if evidence_kind is RelationshipEvidenceKind.FACT:
            known = {item.fact_id for item in self._knowledge.view_for(actor_id)[0]}
            if evidence_ref not in known:
                raise RelationshipHistoryError("FACT_NOT_KNOWN_BY_ACTOR")
        elif evidence_kind is RelationshipEvidenceKind.PERCEPTION:
            known = {item.perception_id for item in self._perceptions.perceptions_for(actor_id)}
            if evidence_ref not in known:
                raise RelationshipHistoryError("PERCEPTION_NOT_OWNED_BY_ACTOR")
        elif evidence_kind is RelationshipEvidenceKind.RUMOR:
            known = {item.rumor_id for item in self._knowledge.rumors_for(actor_id)}
            if evidence_ref not in known:
                raise RelationshipHistoryError("RUMOR_NOT_RECEIVED_BY_ACTOR")
        else:
            raise RelationshipHistoryError("EVIDENCE_KIND_INVALID")

    @staticmethod
    def _validate_scores(*values):
        if any(not isinstance(value, (int, float)) or not (0.0 <= value <= 1.0)
               for value in values):
            raise RelationshipHistoryError("RELATIONSHIP_SCORE_OUT_OF_RANGE")

    def create(
        self, *, version_id, actor_id, counterpart_id,
        familiarity, trust, respect, relationship_stakes, confidence,
        evidence_kind, evidence_ref, uncertainty_label,
    ):
        key = (actor_id, counterpart_id)
        if key in self._history:
            raise RelationshipHistoryError("RELATIONSHIP_ASSESSMENT_ALREADY_EXISTS")
        if not version_id.strip() or version_id in self._version_ids:
            raise RelationshipHistoryError("VERSION_ID_INVALID_OR_DUPLICATE")
        if not uncertainty_label.strip():
            raise RelationshipHistoryError("UNCERTAINTY_LABEL_REQUIRED")
        self._validate_scores(familiarity, trust, respect, relationship_stakes, confidence)
        self._validate(actor_id, counterpart_id, evidence_kind, evidence_ref)
        version = RelationshipVersion(
            version_id, actor_id, counterpart_id, 1, familiarity, trust, respect,
            relationship_stakes, confidence, evidence_kind, evidence_ref,
            uncertainty_label, "initial assessment", None, self._runtime.version,
        )
        self._history[key] = [version]
        self._version_ids.add(version_id)
        return version

    def revise(
        self, *, actor_id, counterpart_id, version_id,
        supersedes_version_id, revision_reason,
        familiarity, trust, respect, relationship_stakes, confidence,
        evidence_kind, evidence_ref, uncertainty_label,
    ):
        key = (actor_id, counterpart_id)
        history = self._history.get(key)
        if not history:
            raise RelationshipHistoryError("RELATIONSHIP_ASSESSMENT_NOT_FOUND")
        if history[-1].version_id != supersedes_version_id:
            raise RelationshipHistoryError("STALE_RELATIONSHIP_REVISION")
        if not version_id.strip() or version_id in self._version_ids:
            raise RelationshipHistoryError("VERSION_ID_INVALID_OR_DUPLICATE")
        if not revision_reason.strip():
            raise RelationshipHistoryError("REVISION_REASON_REQUIRED")
        if not uncertainty_label.strip():
            raise RelationshipHistoryError("UNCERTAINTY_LABEL_REQUIRED")
        self._validate_scores(familiarity, trust, respect, relationship_stakes, confidence)
        self._validate(actor_id, counterpart_id, evidence_kind, evidence_ref)
        version = RelationshipVersion(
            version_id, actor_id, counterpart_id, history[-1].version_number + 1,
            familiarity, trust, respect, relationship_stakes, confidence,
            evidence_kind, evidence_ref, uncertainty_label, revision_reason,
            supersedes_version_id, self._runtime.version,
        )
        history.append(version)
        self._version_ids.add(version_id)
        return version

    def current_for(self, actor_id, counterpart_id):
        history = self._history.get((actor_id, counterpart_id), ())
        return history[-1] if history else None

    def history_for(self, actor_id, counterpart_id):
        return tuple(self._history.get((actor_id, counterpart_id), ()))
