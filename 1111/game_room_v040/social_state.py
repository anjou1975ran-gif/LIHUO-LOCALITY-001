"""Actor-scoped social assessments and context-sensitive interaction load.

This prototype treats relationship readings as situated, uncertain assessments,
not objective global truth. Seating and etiquette are scenario inputs, not
universal cultural rules.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class SocialStateError(ValueError):
    """Social-state input violates ownership or contextual constraints."""


class SocialEvidenceKind(str, Enum):
    FACT = "fact"
    PERCEPTION = "perception"
    RUMOR = "rumor"


class ObligationStatus(str, Enum):
    PENDING = "pending"
    FULFILLED = "fulfilled"
    DECLINED = "declined"


@dataclass(frozen=True)
class RelationshipAssessment:
    assessment_id: str
    actor_id: str
    counterpart_id: str
    familiarity: float
    trust: float
    respect: float
    relationship_stakes: float
    confidence: float
    evidence_kind: SocialEvidenceKind
    evidence_ref: str
    uncertainty_label: str


@dataclass(frozen=True)
class SocialObligation:
    obligation_id: str
    counterpart_id: str
    description: str
    weight: float
    status: ObligationStatus = ObligationStatus.PENDING


@dataclass(frozen=True)
class SocialInteractionContext:
    actor_id: str
    scene_id: str
    role: str
    seat_position: str
    counterpart_ids: tuple[str, ...]
    role_pressure: float
    seat_salience: float
    public_visibility: float
    obligations: tuple[SocialObligation, ...] = ()
    local_convention_note: str = ""


@dataclass(frozen=True)
class SocialLoadResult:
    actor_id: str
    scene_id: str
    interaction_load: float
    relationship_component: float
    role_component: float
    seating_component: float
    visibility_component: float
    obligation_component: float
    pending_obligation_ids: tuple[str, ...]
    relationship_assessment_ids: tuple[str, ...]
    uncertainty_labels: tuple[str, ...]
    interpretation_boundary: str


class SocialStateLedger:
    """Stores what one character believes about a counterpart, with provenance."""

    def __init__(self, runtime, knowledge, perceptions):
        self._runtime = runtime
        self._knowledge = knowledge
        self._perceptions = perceptions
        self._assessments: dict[str, list[RelationshipAssessment]] = {}
        self._ids: set[tuple[str, str]] = set()

    def add_assessment(self, assessment: RelationshipAssessment) -> RelationshipAssessment:
        if assessment.actor_id not in self._runtime.state:
            raise SocialStateError("ACTOR_NOT_IN_WORLD")
        if assessment.counterpart_id not in self._runtime.state:
            raise SocialStateError("COUNTERPART_NOT_IN_WORLD")
        if assessment.actor_id == assessment.counterpart_id:
            raise SocialStateError("SELF_RELATIONSHIP_NOT_ALLOWED")
        if not assessment.assessment_id.strip():
            raise SocialStateError("ASSESSMENT_ID_REQUIRED")
        if not assessment.uncertainty_label.strip():
            raise SocialStateError("RELATIONSHIP_UNCERTAINTY_REQUIRED")
        if not assessment.evidence_ref.strip():
            raise SocialStateError("RELATIONSHIP_EVIDENCE_REQUIRED")
        for value in (
            assessment.familiarity, assessment.trust, assessment.respect,
            assessment.relationship_stakes, assessment.confidence,
        ):
            if not isinstance(value, (int, float)) or not (0.0 <= value <= 1.0):
                raise SocialStateError("RELATIONSHIP_SCORE_OUT_OF_RANGE")
        key = (assessment.actor_id, assessment.assessment_id)
        if key in self._ids:
            raise SocialStateError("ASSESSMENT_ID_ALREADY_EXISTS")

        actor = assessment.actor_id
        if assessment.evidence_kind is SocialEvidenceKind.FACT:
            known = {item.fact_id for item in self._knowledge.view_for(actor)[0]}
            if assessment.evidence_ref not in known:
                raise SocialStateError("RELATIONSHIP_FACT_NOT_KNOWN")
        elif assessment.evidence_kind is SocialEvidenceKind.PERCEPTION:
            known = {item.perception_id for item in self._perceptions.perceptions_for(actor)}
            if assessment.evidence_ref not in known:
                raise SocialStateError("RELATIONSHIP_PERCEPTION_NOT_OWNED")
        elif assessment.evidence_kind is SocialEvidenceKind.RUMOR:
            known = {item.rumor_id for item in self._knowledge.rumors_for(actor)}
            if assessment.evidence_ref not in known:
                raise SocialStateError("RELATIONSHIP_RUMOR_NOT_RECEIVED")
        else:
            raise SocialStateError("RELATIONSHIP_EVIDENCE_KIND_INVALID")

        self._assessments.setdefault(actor, []).append(assessment)
        self._ids.add(key)
        return assessment

    def assessments_for(
        self, actor_id: str, counterpart_ids: Iterable[str] | None = None
    ) -> tuple[RelationshipAssessment, ...]:
        if actor_id not in self._runtime.state:
            raise SocialStateError("ACTOR_NOT_IN_WORLD")
        selected = set(counterpart_ids) if counterpart_ids is not None else None
        return tuple(
            item for item in self._assessments.get(actor_id, ())
            if selected is None or item.counterpart_id in selected
        )


class SocialInteractionEvaluator:
    """Calculate a situated social load without imposing universal etiquette."""

    WEIGHTS = (
        ("relationship_stakes", 0.25),
        ("role_pressure", 0.25),
        ("seat_salience", 0.15),
        ("public_visibility", 0.15),
        ("pending_obligations", 0.20),
    )

    def __init__(self, ledger: SocialStateLedger):
        self._ledger = ledger
        self._runtime = ledger._runtime

    def evaluate(self, context: SocialInteractionContext) -> SocialLoadResult:
        if context.actor_id not in self._runtime.state:
            raise SocialStateError("ACTOR_NOT_IN_WORLD")
        if not context.scene_id.strip() or not context.role.strip():
            raise SocialStateError("SCENE_AND_ROLE_REQUIRED")
        if not context.seat_position.strip():
            raise SocialStateError("SEAT_POSITION_REQUIRED")
        if len(set(context.counterpart_ids)) != len(context.counterpart_ids):
            raise SocialStateError("DUPLICATE_COUNTERPART")
        if context.actor_id in context.counterpart_ids:
            raise SocialStateError("SELF_COUNTERPART_NOT_ALLOWED")
        for counterpart in context.counterpart_ids:
            if counterpart not in self._runtime.state:
                raise SocialStateError("COUNTERPART_NOT_IN_WORLD")
        for value in (context.role_pressure, context.seat_salience, context.public_visibility):
            if not isinstance(value, (int, float)) or not (0.0 <= value <= 1.0):
                raise SocialStateError("CONTEXT_PRESSURE_OUT_OF_RANGE")
        obligation_ids = [item.obligation_id for item in context.obligations]
        if len(set(obligation_ids)) != len(obligation_ids):
            raise SocialStateError("DUPLICATE_OBLIGATION_ID")
        for obligation in context.obligations:
            if not obligation.obligation_id.strip() or not obligation.description.strip():
                raise SocialStateError("OBLIGATION_FIELDS_REQUIRED")
            if obligation.counterpart_id not in context.counterpart_ids:
                raise SocialStateError("OBLIGATION_COUNTERPART_NOT_IN_CONTEXT")
            if not (0.0 <= obligation.weight <= 1.0):
                raise SocialStateError("OBLIGATION_WEIGHT_OUT_OF_RANGE")

        assessments = self._ledger.assessments_for(
            context.actor_id, context.counterpart_ids
        )
        if assessments:
            weighted = [
                item.relationship_stakes * item.confidence for item in assessments
            ]
            relationship = sum(weighted) / len(weighted)
        else:
            relationship = 0.0

        pending = tuple(
            item for item in context.obligations
            if item.status is ObligationStatus.PENDING
        )
        obligation_load = (
            sum(item.weight for item in pending) / len(pending)
            if pending else 0.0
        )
        total = (
            relationship * 0.25
            + context.role_pressure * 0.25
            + context.seat_salience * 0.15
            + context.public_visibility * 0.15
            + obligation_load * 0.20
        )
        return SocialLoadResult(
            actor_id=context.actor_id,
            scene_id=context.scene_id,
            interaction_load=round(total, 6),
            relationship_component=round(relationship, 6),
            role_component=round(context.role_pressure, 6),
            seating_component=round(context.seat_salience, 6),
            visibility_component=round(context.public_visibility, 6),
            obligation_component=round(obligation_load, 6),
            pending_obligation_ids=tuple(item.obligation_id for item in pending),
            relationship_assessment_ids=tuple(item.assessment_id for item in assessments),
            uncertainty_labels=tuple(item.uncertainty_label for item in assessments),
            interpretation_boundary=(
                "Situated scenario estimate only; seating, role, status, and etiquette "
                "are not universal cultural rules or objective relationship facts."
            ),
        )
