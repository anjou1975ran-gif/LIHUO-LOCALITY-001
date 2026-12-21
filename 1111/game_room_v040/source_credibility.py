"""Actor-local source credibility assessments without automatic truth verdicts.

Reliability evidence, relationship trust, incentive position, and conflict of
interest remain separate dimensions. A source's interests do not prove a claim
true or false. The factual status remains UNRESOLVED in this prototype.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class CredibilityError(ValueError):
    """Credibility assessment violates evidence ownership or revision rules."""


class IncentivePosition(str, Enum):
    ALIGNED = "ALIGNED"
    ADVERSE = "ADVERSE"
    MIXED = "MIXED"
    UNKNOWN = "UNKNOWN"


class ClaimStatus(str, Enum):
    UNRESOLVED = "UNRESOLVED"


@dataclass(frozen=True)
class SourceCredibilityAssessment:
    assessment_id: str
    actor_id: str
    source_actor_id: str
    claim_id: str
    evidence_observation_ids: tuple[str, ...]
    reliability_evidence: float
    relationship_trust: float
    incentive_position: IncentivePosition
    conflict_of_interest: float
    confidence: float
    rationale: str
    uncertainty_label: str
    claim_status: ClaimStatus
    version_number: int
    supersedes_assessment_id: str | None
    recorded_at_world_version: int


class SourceCredibilityLedger:
    """Stores each actor's multi-axis source assessment as append-only history."""

    def __init__(self, runtime, aftermath):
        self._runtime = runtime
        self._aftermath = aftermath
        self._assessments: dict[tuple[str, str, str], list[SourceCredibilityAssessment]] = {}
        self._ids: set[str] = set()

    def assess(
        self,
        *,
        actor_id: str,
        source_actor_id: str,
        claim_id: str,
        assessment_id: str,
        evidence_observation_ids: tuple[str, ...],
        reliability_evidence: float,
        relationship_trust: float,
        incentive_position: IncentivePosition,
        conflict_of_interest: float,
        confidence: float,
        rationale: str,
        uncertainty_label: str,
        supersedes_assessment_id: str | None = None,
    ) -> SourceCredibilityAssessment:
        if actor_id not in self._runtime.state:
            raise CredibilityError("ASSESSING_ACTOR_NOT_IN_WORLD")
        if source_actor_id not in self._runtime.state:
            raise CredibilityError("SOURCE_ACTOR_NOT_IN_WORLD")
        if actor_id == source_actor_id:
            raise CredibilityError("SELF_SOURCE_ASSESSMENT_NOT_ALLOWED")
        if not claim_id.strip() or not assessment_id.strip() or assessment_id in self._ids:
            raise CredibilityError("ASSESSMENT_ID_AND_CLAIM_REQUIRED")
        if not isinstance(incentive_position, IncentivePosition):
            raise CredibilityError("INCENTIVE_POSITION_ENUM_REQUIRED")
        if not rationale.strip() or not uncertainty_label.strip():
            raise CredibilityError("RATIONALE_AND_UNCERTAINTY_REQUIRED")
        scores = (
            reliability_evidence, relationship_trust,
            conflict_of_interest, confidence,
        )
        if any(not isinstance(value, (int, float)) or not (0.0 <= value <= 1.0)
               for value in scores):
            raise CredibilityError("CREDIBILITY_DIMENSION_OUT_OF_RANGE")
        if not evidence_observation_ids or len(set(evidence_observation_ids)) != len(evidence_observation_ids):
            raise CredibilityError("UNIQUE_EVIDENCE_OBSERVATIONS_REQUIRED")
        owned = {
            item.observation_id
            for item in self._aftermath.observations_for(actor_id)
        }
        if not set(evidence_observation_ids).issubset(owned):
            raise CredibilityError("CREDIBILITY_EVIDENCE_NOT_OWNED_BY_ACTOR")

        key = (actor_id, source_actor_id, claim_id)
        history = self._assessments.get(key, ())
        if history:
            if supersedes_assessment_id != history[-1].assessment_id:
                raise CredibilityError("STALE_CREDIBILITY_REVISION")
        elif supersedes_assessment_id is not None:
            raise CredibilityError("CREDIBILITY_SUPERSEDES_MISSING_HISTORY")

        assessment = SourceCredibilityAssessment(
            assessment_id=assessment_id,
            actor_id=actor_id,
            source_actor_id=source_actor_id,
            claim_id=claim_id,
            evidence_observation_ids=tuple(evidence_observation_ids),
            reliability_evidence=float(reliability_evidence),
            relationship_trust=float(relationship_trust),
            incentive_position=incentive_position,
            conflict_of_interest=float(conflict_of_interest),
            confidence=float(confidence),
            rationale=rationale,
            uncertainty_label=uncertainty_label,
            claim_status=ClaimStatus.UNRESOLVED,
            version_number=len(history) + 1,
            supersedes_assessment_id=supersedes_assessment_id,
            recorded_at_world_version=self._runtime.version,
        )
        self._assessments.setdefault(key, []).append(assessment)
        self._ids.add(assessment_id)
        return assessment

    def history_for(
        self, actor_id: str, source_actor_id: str, claim_id: str
    ) -> tuple[SourceCredibilityAssessment, ...]:
        if actor_id not in self._runtime.state:
            raise CredibilityError("ASSESSING_ACTOR_NOT_IN_WORLD")
        return tuple(self._assessments.get((actor_id, source_actor_id, claim_id), ()))

    def current_for(
        self, actor_id: str, source_actor_id: str, claim_id: str
    ) -> SourceCredibilityAssessment | None:
        history = self.history_for(actor_id, source_actor_id, claim_id)
        return history[-1] if history else None
