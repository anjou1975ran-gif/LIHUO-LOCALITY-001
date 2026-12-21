"""Conversation-contract-aware disclosure assessment without automatic deception verdicts.

Silence, refusal, confidentiality, partial answers, material omission, and
asserted completeness are distinct. An omission can warrant review without
proving intent to deceive.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class DisclosureError(ValueError):
    """Disclosure record violates conversation-contract boundaries."""


class QuestionScope(str, Enum):
    NARROW = "NARROW"
    BROAD = "BROAD"


class ResponseKind(str, Enum):
    SILENCE = "SILENCE"
    REFUSAL = "REFUSAL"
    DISCLOSURE = "DISCLOSURE"
    PARTIAL_DISCLOSURE = "PARTIAL_DISCLOSURE"
    ASSERTION = "ASSERTION"


class DisclosureClassification(str, Enum):
    SILENCE_NO_ASSERTION = "SILENCE_NO_ASSERTION"
    EXPLICIT_REFUSAL = "EXPLICIT_REFUSAL"
    COMPLETE_RESPONSE = "COMPLETE_RESPONSE"
    LIMITED_RESPONSE = "LIMITED_RESPONSE"
    CONFIDENTIAL_WITHHOLDING = "CONFIDENTIAL_WITHHOLDING"
    POTENTIALLY_MISLEADING_OMISSION = "POTENTIALLY_MISLEADING_OMISSION"
    ASSERTION_REQUIRES_FACT_CHECK = "ASSERTION_REQUIRES_FACT_CHECK"


@dataclass(frozen=True)
class ConversationContract:
    contract_id: str
    question_id: str
    asker_id: str
    respondent_id: str
    scope: QuestionScope
    requested_proposition_ids: tuple[str, ...]
    material_proposition_ids: tuple[str, ...]
    confidentiality_protected_ids: tuple[str, ...]
    completeness_expected: bool


@dataclass(frozen=True)
class DisclosureResponse:
    response_id: str
    contract_id: str
    respondent_id: str
    kind: ResponseKind
    disclosed_proposition_ids: tuple[str, ...]
    claimed_completeness: bool
    wording: str


@dataclass(frozen=True)
class DisclosureAssessment:
    assessment_id: str
    response_id: str
    classification: DisclosureClassification
    omitted_proposition_ids: tuple[str, ...]
    material_omission_ids: tuple[str, ...]
    protected_omission_ids: tuple[str, ...]
    intent_verdict: str
    rationale: str
    uncertainty_label: str


class SelectiveDisclosureLedger:
    def __init__(self):
        self._contracts: dict[str, ConversationContract] = {}
        self._responses: dict[str, DisclosureResponse] = {}
        self._assessments: dict[str, DisclosureAssessment] = {}

    def create_contract(
        self, *, contract_id: str, question_id: str, asker_id: str,
        respondent_id: str, scope: QuestionScope,
        requested_proposition_ids: tuple[str, ...],
        material_proposition_ids: tuple[str, ...] = (),
        confidentiality_protected_ids: tuple[str, ...] = (),
        completeness_expected: bool = False,
    ) -> ConversationContract:
        if not contract_id.strip() or contract_id in self._contracts:
            raise DisclosureError("CONTRACT_ID_REQUIRED_OR_DUPLICATE")
        if not question_id.strip() or not asker_id.strip() or not respondent_id.strip():
            raise DisclosureError("CONVERSATION_PARTICIPANTS_REQUIRED")
        if asker_id == respondent_id:
            raise DisclosureError("SELF_QUESTION_NOT_ALLOWED")
        if not isinstance(scope, QuestionScope):
            raise DisclosureError("QUESTION_SCOPE_ENUM_REQUIRED")
        requested = tuple(requested_proposition_ids)
        material = tuple(material_proposition_ids)
        protected = tuple(confidentiality_protected_ids)
        if not requested or len(set(requested)) != len(requested):
            raise DisclosureError("UNIQUE_REQUESTED_PROPOSITIONS_REQUIRED")
        if not set(material).issubset(requested):
            raise DisclosureError("MATERIAL_PROPOSITION_OUTSIDE_QUESTION_SCOPE")
        if not set(protected).issubset(requested):
            raise DisclosureError("PROTECTED_PROPOSITION_OUTSIDE_QUESTION_SCOPE")
        contract = ConversationContract(
            contract_id, question_id, asker_id, respondent_id, scope,
            requested, material, protected, bool(completeness_expected),
        )
        self._contracts[contract_id] = contract
        return contract

    def record_response(
        self, *, response_id: str, contract_id: str, respondent_id: str,
        kind: ResponseKind, disclosed_proposition_ids: tuple[str, ...] = (),
        claimed_completeness: bool = False, wording: str = "",
    ) -> DisclosureResponse:
        if not response_id.strip() or response_id in self._responses:
            raise DisclosureError("RESPONSE_ID_REQUIRED_OR_DUPLICATE")
        contract = self._contracts.get(contract_id)
        if contract is None:
            raise DisclosureError("CONVERSATION_CONTRACT_NOT_FOUND")
        if respondent_id != contract.respondent_id:
            raise DisclosureError("RESPONDENT_CONTRACT_MISMATCH")
        if not isinstance(kind, ResponseKind):
            raise DisclosureError("RESPONSE_KIND_ENUM_REQUIRED")
        disclosed = tuple(disclosed_proposition_ids)
        if len(set(disclosed)) != len(disclosed):
            raise DisclosureError("DUPLICATE_DISCLOSED_PROPOSITION")
        if not set(disclosed).issubset(contract.requested_proposition_ids):
            raise DisclosureError("DISCLOSURE_OUTSIDE_QUESTION_SCOPE")
        if kind in (ResponseKind.SILENCE, ResponseKind.REFUSAL) and disclosed:
            raise DisclosureError("SILENCE_OR_REFUSAL_CANNOT_DISCLOSE_PROPOSITIONS")
        if kind is ResponseKind.SILENCE and wording.strip():
            raise DisclosureError("SILENCE_CANNOT_CONTAIN_WORDING")
        if kind is not ResponseKind.SILENCE and not wording.strip():
            raise DisclosureError("NON_SILENT_RESPONSE_REQUIRES_WORDING")
        if claimed_completeness and kind not in (
            ResponseKind.DISCLOSURE, ResponseKind.PARTIAL_DISCLOSURE,
            ResponseKind.ASSERTION,
        ):
            raise DisclosureError("COMPLETENESS_CLAIM_INVALID_FOR_RESPONSE_KIND")
        response = DisclosureResponse(
            response_id, contract_id, respondent_id, kind, disclosed,
            bool(claimed_completeness), wording,
        )
        self._responses[response_id] = response
        return response

    def assess(
        self, *, assessment_id: str, response_id: str,
        rationale: str, uncertainty_label: str,
    ) -> DisclosureAssessment:
        if not assessment_id.strip() or assessment_id in self._assessments:
            raise DisclosureError("ASSESSMENT_ID_REQUIRED_OR_DUPLICATE")
        if not rationale.strip() or not uncertainty_label.strip():
            raise DisclosureError("RATIONALE_AND_UNCERTAINTY_REQUIRED")
        response = self._responses.get(response_id)
        if response is None:
            raise DisclosureError("RESPONSE_NOT_FOUND")
        contract = self._contracts[response.contract_id]
        omitted = tuple(
            item for item in contract.requested_proposition_ids
            if item not in response.disclosed_proposition_ids
        )
        material = tuple(item for item in omitted if item in contract.material_proposition_ids)
        protected = tuple(item for item in omitted if item in contract.confidentiality_protected_ids)
        unprotected_material = tuple(item for item in material if item not in protected)

        if response.kind is ResponseKind.SILENCE:
            classification = DisclosureClassification.SILENCE_NO_ASSERTION
        elif response.kind is ResponseKind.REFUSAL:
            classification = DisclosureClassification.EXPLICIT_REFUSAL
        elif response.kind is ResponseKind.ASSERTION:
            classification = DisclosureClassification.ASSERTION_REQUIRES_FACT_CHECK
        elif not omitted:
            classification = DisclosureClassification.COMPLETE_RESPONSE
        elif protected and not unprotected_material:
            classification = DisclosureClassification.CONFIDENTIAL_WITHHOLDING
        elif (
            response.claimed_completeness
            and contract.completeness_expected
            and contract.scope is QuestionScope.BROAD
            and unprotected_material
        ):
            classification = DisclosureClassification.POTENTIALLY_MISLEADING_OMISSION
        else:
            classification = DisclosureClassification.LIMITED_RESPONSE

        assessment = DisclosureAssessment(
            assessment_id=assessment_id,
            response_id=response_id,
            classification=classification,
            omitted_proposition_ids=omitted,
            material_omission_ids=material,
            protected_omission_ids=protected,
            intent_verdict="UNRESOLVED",
            rationale=rationale,
            uncertainty_label=uncertainty_label,
        )
        self._assessments[assessment_id] = assessment
        return assessment
