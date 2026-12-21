"""Structured statement and intent-signal assessment without automatic lie verdicts.

Factual contradiction, speaker knowledge, and intent signals are independent.
Knowing a contrary fact does not prove deliberate deception. Intent remains
UNRESOLVED; evidence of interests or incentives is not an intent signal.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class DeceptionAssessmentError(ValueError):
    """Statement assessment violates evidence ownership or timing rules."""


class IntentSignal(str, Enum):
    UNKNOWN = "UNKNOWN"
    EXPLICIT_ADMISSION = "EXPLICIT_ADMISSION"
    DOCUMENTED_PLAN = "DOCUMENTED_PLAN"
    ACCIDENTAL_ERROR = "ACCIDENTAL_ERROR"
    MISUNDERSTANDING = "MISUNDERSTANDING"
    CONCEALMENT = "CONCEALMENT"


class ContradictionStatus(str, Enum):
    NO_VERIFIED_CONTRADICTION = "NO_VERIFIED_CONTRADICTION"
    CONTRADICTION_WITHOUT_KNOWLEDGE_EVIDENCE = "CONTRADICTION_WITHOUT_KNOWLEDGE_EVIDENCE"
    CONTRADICTION_WITH_PRIOR_KNOWLEDGE = "CONTRADICTION_WITH_PRIOR_KNOWLEDGE"


@dataclass(frozen=True)
class StatementRecord:
    statement_id: str
    speaker_id: str
    proposition_id: str
    asserted_value: bool
    wording: str
    recorded_at_world_version: int


@dataclass(frozen=True)
class IntentAssessment:
    assessment_id: str
    assessor_id: str
    statement_id: str
    contradiction_status: ContradictionStatus
    contradiction_observation_ids: tuple[str, ...]
    speaker_knowledge_observation_ids: tuple[str, ...]
    intent_signal: IntentSignal
    intent_evidence_observation_ids: tuple[str, ...]
    intent_verdict: str
    rationale: str
    uncertainty_label: str
    recorded_at_world_version: int


class StatementIntentLedger:
    """Actor-scoped statement and intent assessment; never mutates World Runtime."""

    def __init__(self, runtime, knowledge):
        self._runtime = runtime
        self._knowledge = knowledge
        self._statements: dict[str, StatementRecord] = {}
        self._assessments: dict[str, IntentAssessment] = {}

    def record_statement(
        self, *, speaker_id: str, statement_id: str, proposition_id: str,
        asserted_value: bool, wording: str,
    ) -> StatementRecord:
        if speaker_id not in self._runtime.state:
            raise DeceptionAssessmentError("SPEAKER_NOT_IN_WORLD")
        if not statement_id.strip() or statement_id in self._statements:
            raise DeceptionAssessmentError("STATEMENT_ID_REQUIRED_OR_DUPLICATE")
        if not proposition_id.strip() or not wording.strip():
            raise DeceptionAssessmentError("PROPOSITION_AND_WORDING_REQUIRED")
        if not isinstance(asserted_value, bool):
            raise DeceptionAssessmentError("ASSERTED_VALUE_MUST_BE_BOOLEAN")
        record = StatementRecord(
            statement_id=statement_id,
            speaker_id=speaker_id,
            proposition_id=proposition_id,
            asserted_value=asserted_value,
            wording=wording,
            recorded_at_world_version=self._runtime.version,
        )
        self._statements[statement_id] = record
        return record

    def _owned_observations(self, actor_id):
        return self._knowledge.view_for(actor_id)[0]

    def assess(
        self, *, assessor_id: str, assessment_id: str, statement_id: str,
        contradiction_observation_ids: tuple[str, ...] = (),
        speaker_knowledge_observation_ids: tuple[str, ...] = (),
        intent_signal: IntentSignal = IntentSignal.UNKNOWN,
        intent_evidence_observation_ids: tuple[str, ...] = (),
        rationale: str, uncertainty_label: str,
    ) -> IntentAssessment:
        if assessor_id not in self._runtime.state:
            raise DeceptionAssessmentError("ASSESSOR_NOT_IN_WORLD")
        if not assessment_id.strip() or assessment_id in self._assessments:
            raise DeceptionAssessmentError("ASSESSMENT_ID_REQUIRED_OR_DUPLICATE")
        statement = self._statements.get(statement_id)
        if statement is None:
            raise DeceptionAssessmentError("STATEMENT_NOT_FOUND")
        if statement.speaker_id == assessor_id:
            raise DeceptionAssessmentError("SELF_ASSESSMENT_NOT_ALLOWED")
        if not isinstance(intent_signal, IntentSignal):
            raise DeceptionAssessmentError("INTENT_SIGNAL_ENUM_REQUIRED")
        if not rationale.strip() or not uncertainty_label.strip():
            raise DeceptionAssessmentError("RATIONALE_AND_UNCERTAINTY_REQUIRED")

        contradiction_ids = tuple(contradiction_observation_ids)
        knowledge_ids = tuple(speaker_knowledge_observation_ids)
        intent_ids = tuple(intent_evidence_observation_ids)
        all_assessor_ids = contradiction_ids + intent_ids
        if len(set(all_assessor_ids)) != len(all_assessor_ids):
            raise DeceptionAssessmentError("DUPLICATE_ASSESSOR_EVIDENCE")
        if len(set(knowledge_ids)) != len(knowledge_ids):
            raise DeceptionAssessmentError("DUPLICATE_SPEAKER_KNOWLEDGE_EVIDENCE")

        assessor_obs = {item.observation_id: item for item in self._owned_observations(assessor_id)}
        speaker_obs = {
            item.observation_id: item
            for item in self._owned_observations(statement.speaker_id)
        }
        if any(item_id not in assessor_obs for item_id in all_assessor_ids):
            raise DeceptionAssessmentError("ASSESSOR_EVIDENCE_NOT_OWNED")
        if any(item_id not in speaker_obs for item_id in knowledge_ids):
            raise DeceptionAssessmentError("SPEAKER_KNOWLEDGE_EVIDENCE_NOT_OWNED")

        contradiction_items = [assessor_obs[item_id] for item_id in contradiction_ids]
        if any(item.fact_id != statement.proposition_id for item in contradiction_items):
            raise DeceptionAssessmentError("CONTRADICTION_EVIDENCE_PROPOSITION_MISMATCH")
        if any(item.observed_at_world_version > statement.recorded_at_world_version
               for item in contradiction_items):
            raise DeceptionAssessmentError("CONTRADICTION_EVIDENCE_POSTDATES_STATEMENT")

        knowledge_items = [speaker_obs[item_id] for item_id in knowledge_ids]
        if any(item.fact_id != statement.proposition_id for item in knowledge_items):
            raise DeceptionAssessmentError("SPEAKER_KNOWLEDGE_PROPOSITION_MISMATCH")
        if any(item.observed_at_world_version > statement.recorded_at_world_version
               for item in knowledge_items):
            raise DeceptionAssessmentError("SPEAKER_KNOWLEDGE_POSTDATES_STATEMENT")

        intent_items = [assessor_obs[item_id] for item_id in intent_ids]
        if any(item.observed_at_world_version > self._runtime.version for item in intent_items):
            raise DeceptionAssessmentError("INTENT_EVIDENCE_FROM_FUTURE")
        if intent_signal is IntentSignal.UNKNOWN and intent_ids:
            raise DeceptionAssessmentError("UNKNOWN_INTENT_CANNOT_CARRY_SIGNAL_EVIDENCE")
        if intent_signal is not IntentSignal.UNKNOWN and not intent_ids:
            raise DeceptionAssessmentError("INTENT_SIGNAL_REQUIRES_EVIDENCE")

        if statement.asserted_value is True or not contradiction_items:
            contradiction_status = ContradictionStatus.NO_VERIFIED_CONTRADICTION
        elif knowledge_items:
            contradiction_status = ContradictionStatus.CONTRADICTION_WITH_PRIOR_KNOWLEDGE
        else:
            contradiction_status = ContradictionStatus.CONTRADICTION_WITHOUT_KNOWLEDGE_EVIDENCE

        assessment = IntentAssessment(
            assessment_id=assessment_id,
            assessor_id=assessor_id,
            statement_id=statement_id,
            contradiction_status=contradiction_status,
            contradiction_observation_ids=contradiction_ids,
            speaker_knowledge_observation_ids=knowledge_ids,
            intent_signal=intent_signal,
            intent_evidence_observation_ids=intent_ids,
            intent_verdict="UNRESOLVED",
            rationale=rationale,
            uncertainty_label=uncertainty_label,
            recorded_at_world_version=self._runtime.version,
        )
        self._assessments[assessment_id] = assessment
        return assessment

    def statement(self, statement_id: str) -> StatementRecord | None:
        return self._statements.get(statement_id)

    def assessment(self, assessment_id: str) -> IntentAssessment | None:
        return self._assessments.get(assessment_id)
