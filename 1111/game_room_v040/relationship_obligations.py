"""Relationship obligations: confidentiality, bounded loyalty, and conflicts of interest.

A confidentiality duty is scoped and party-specific. Loyalty is a bounded
commitment, not ownership over another character. Conflicts are disclosed and
reviewed separately from breach or intent. This module does not mutate Runtime.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RelationshipError(ValueError):
    """Relationship or obligation record violates its contract."""


class ObligationStatus(str, Enum):
    ACTIVE = "ACTIVE"
    RELEASED = "RELEASED"
    EXPIRED = "EXPIRED"


class DisclosureStatus(str, Enum):
    AUTHORIZED = "AUTHORIZED"
    UNAUTHORIZED = "UNAUTHORIZED"
    NO_ACTIVE_DUTY = "NO_ACTIVE_DUTY"


class ConflictStatus(str, Enum):
    NO_DECLARED_CONFLICT = "NO_DECLARED_CONFLICT"
    POTENTIAL_CONFLICT_REQUIRES_REVIEW = "POTENTIAL_CONFLICT_REQUIRES_REVIEW"
    DISCLOSED_CONFLICT_REQUIRES_INDEPENDENT_REVIEW = "DISCLOSED_CONFLICT_REQUIRES_INDEPENDENT_REVIEW"


@dataclass(frozen=True)
class ConfidentialityObligation:
    obligation_id: str
    obligor_id: str
    beneficiary_id: str
    covered_information_ids: tuple[str, ...]
    permitted_recipient_ids: tuple[str, ...]
    exception_labels: tuple[str, ...]
    status: ObligationStatus
    basis: str


@dataclass(frozen=True)
class LoyaltyCommitment:
    commitment_id: str
    obligor_id: str
    beneficiary_id: str
    scope_labels: tuple[str, ...]
    excluded_actions: tuple[str, ...]
    status: ObligationStatus
    basis: str


@dataclass(frozen=True)
class DisclosureEvent:
    disclosure_id: str
    actor_id: str
    recipient_id: str
    information_ids: tuple[str, ...]
    knowledge_observation_ids: tuple[str, ...]
    exception_label: str = ""


@dataclass(frozen=True)
class DisclosureReview:
    disclosure_id: str
    status: DisclosureStatus
    applicable_obligation_ids: tuple[str, ...]
    breached_obligation_ids: tuple[str, ...]
    intent_verdict: str
    rationale: str


@dataclass(frozen=True)
class ConflictDeclaration:
    declaration_id: str
    actor_id: str
    decision_id: str
    interest_id: str
    affected_party_ids: tuple[str, ...]
    disclosed: bool
    description: str


@dataclass(frozen=True)
class ConflictReview:
    declaration_id: str
    status: ConflictStatus
    overlapping_commitment_ids: tuple[str, ...]
    independent_review_recommended: bool
    misconduct_verdict: str


class RelationshipObligationLedger:
    def __init__(self, runtime, knowledge):
        self._runtime = runtime
        self._knowledge = knowledge
        self._confidentiality: dict[str, ConfidentialityObligation] = {}
        self._loyalty: dict[str, LoyaltyCommitment] = {}
        self._disclosures: dict[str, DisclosureEvent] = {}
        self._disclosure_reviews: dict[str, DisclosureReview] = {}
        self._conflicts: dict[str, ConflictDeclaration] = {}
        self._conflict_reviews: dict[str, ConflictReview] = {}

    def _require_actor(self, actor_id: str):
        if actor_id not in self._runtime.state:
            raise RelationshipError("CHARACTER_NOT_IN_WORLD")

    @staticmethod
    def _unique_nonempty(values, error):
        items = tuple(values)
        if not items or any(not isinstance(x, str) or not x.strip() for x in items):
            raise RelationshipError(error)
        if len(set(items)) != len(items):
            raise RelationshipError(error)
        return items

    def add_confidentiality_obligation(
        self, *, obligation_id: str, obligor_id: str, beneficiary_id: str,
        covered_information_ids: tuple[str, ...],
        permitted_recipient_ids: tuple[str, ...] = (),
        exception_labels: tuple[str, ...] = (),
        basis: str,
    ) -> ConfidentialityObligation:
        self._require_actor(obligor_id)
        self._require_actor(beneficiary_id)
        if obligor_id == beneficiary_id:
            raise RelationshipError("OBLIGOR_AND_BENEFICIARY_MUST_DIFFER")
        if not obligation_id.strip() or obligation_id in self._confidentiality:
            raise RelationshipError("OBLIGATION_ID_REQUIRED_OR_DUPLICATE")
        covered = self._unique_nonempty(covered_information_ids, "COVERED_INFORMATION_REQUIRED")
        permitted = tuple(permitted_recipient_ids)
        exceptions = tuple(exception_labels)
        if len(set(permitted)) != len(permitted) or len(set(exceptions)) != len(exceptions):
            raise RelationshipError("DUPLICATE_PERMISSION_OR_EXCEPTION")
        for actor in permitted:
            self._require_actor(actor)
        if not basis.strip():
            raise RelationshipError("OBLIGATION_BASIS_REQUIRED")
        item = ConfidentialityObligation(
            obligation_id, obligor_id, beneficiary_id, covered, permitted,
            exceptions, ObligationStatus.ACTIVE, basis,
        )
        self._confidentiality[obligation_id] = item
        return item

    def add_loyalty_commitment(
        self, *, commitment_id: str, obligor_id: str, beneficiary_id: str,
        scope_labels: tuple[str, ...], excluded_actions: tuple[str, ...] = (),
        basis: str,
    ) -> LoyaltyCommitment:
        self._require_actor(obligor_id)
        self._require_actor(beneficiary_id)
        if obligor_id == beneficiary_id:
            raise RelationshipError("COMMITMENT_PARTIES_MUST_DIFFER")
        if not commitment_id.strip() or commitment_id in self._loyalty:
            raise RelationshipError("COMMITMENT_ID_REQUIRED_OR_DUPLICATE")
        scopes = self._unique_nonempty(scope_labels, "LOYALTY_SCOPE_REQUIRED")
        excluded = tuple(excluded_actions)
        if len(set(excluded)) != len(excluded):
            raise RelationshipError("DUPLICATE_EXCLUDED_ACTION")
        if not basis.strip():
            raise RelationshipError("COMMITMENT_BASIS_REQUIRED")
        item = LoyaltyCommitment(
            commitment_id, obligor_id, beneficiary_id, scopes, excluded,
            ObligationStatus.ACTIVE, basis,
        )
        self._loyalty[commitment_id] = item
        return item

    def release_confidentiality(self, obligation_id: str, *, authorized_by: str):
        item = self._confidentiality.get(obligation_id)
        if item is None:
            raise RelationshipError("OBLIGATION_NOT_FOUND")
        if authorized_by != item.beneficiary_id:
            raise RelationshipError("RELEASE_AUTHORITY_DENIED")
        self._confidentiality[obligation_id] = ConfidentialityObligation(
            item.obligation_id, item.obligor_id, item.beneficiary_id,
            item.covered_information_ids, item.permitted_recipient_ids,
            item.exception_labels, ObligationStatus.RELEASED, item.basis,
        )

    def release_loyalty(self, commitment_id: str, *, authorized_by: str):
        item = self._loyalty.get(commitment_id)
        if item is None:
            raise RelationshipError("COMMITMENT_NOT_FOUND")
        if authorized_by != item.beneficiary_id:
            raise RelationshipError("RELEASE_AUTHORITY_DENIED")
        self._loyalty[commitment_id] = LoyaltyCommitment(
            item.commitment_id, item.obligor_id, item.beneficiary_id,
            item.scope_labels, item.excluded_actions, ObligationStatus.RELEASED, item.basis,
        )

    def record_disclosure(
        self, *, disclosure_id: str, actor_id: str, recipient_id: str,
        information_ids: tuple[str, ...], knowledge_observation_ids: tuple[str, ...],
        exception_label: str = "",
    ) -> DisclosureEvent:
        self._require_actor(actor_id)
        self._require_actor(recipient_id)
        if actor_id == recipient_id:
            raise RelationshipError("SELF_DISCLOSURE_NOT_ALLOWED")
        if not disclosure_id.strip() or disclosure_id in self._disclosures:
            raise RelationshipError("DISCLOSURE_ID_REQUIRED_OR_DUPLICATE")
        info = self._unique_nonempty(information_ids, "DISCLOSED_INFORMATION_REQUIRED")
        observations = self._unique_nonempty(
            knowledge_observation_ids, "KNOWLEDGE_EVIDENCE_REQUIRED"
        )
        owned = {x.observation_id: x for x in self._knowledge.view_for(actor_id)[0]}
        if any(x not in owned for x in observations):
            raise RelationshipError("DISCLOSURE_KNOWLEDGE_NOT_OWNED")
        if any(owned[x].fact_id not in info for x in observations):
            raise RelationshipError("DISCLOSURE_KNOWLEDGE_SCOPE_MISMATCH")
        item = DisclosureEvent(
            disclosure_id, actor_id, recipient_id, info, observations, exception_label
        )
        self._disclosures[disclosure_id] = item
        return item

    def review_disclosure(self, disclosure_id: str) -> DisclosureReview:
        event = self._disclosures.get(disclosure_id)
        if event is None:
            raise RelationshipError("DISCLOSURE_NOT_FOUND")
        applicable = tuple(
            item for item in self._confidentiality.values()
            if item.status is ObligationStatus.ACTIVE
            and item.obligor_id == event.actor_id
            and set(item.covered_information_ids).intersection(event.information_ids)
        )
        breached = tuple(
            item.obligation_id for item in applicable
            if event.recipient_id not in item.permitted_recipient_ids
            and not (
                event.exception_label
                and event.exception_label in item.exception_labels
            )
        )
        if not applicable:
            status = DisclosureStatus.NO_ACTIVE_DUTY
        elif breached:
            status = DisclosureStatus.UNAUTHORIZED
        else:
            status = DisclosureStatus.AUTHORIZED
        review = DisclosureReview(
            disclosure_id, status, tuple(x.obligation_id for x in applicable),
            breached, "UNRESOLVED",
            "This is an obligation-scope review, not a finding of conspiracy or intent.",
        )
        self._disclosure_reviews[disclosure_id] = review
        return review

    def declare_conflict(
        self, *, declaration_id: str, actor_id: str, decision_id: str,
        interest_id: str, affected_party_ids: tuple[str, ...],
        disclosed: bool, description: str,
    ) -> ConflictDeclaration:
        self._require_actor(actor_id)
        if not declaration_id.strip() or declaration_id in self._conflicts:
            raise RelationshipError("CONFLICT_DECLARATION_ID_REQUIRED_OR_DUPLICATE")
        if not decision_id.strip() or not interest_id.strip() or not description.strip():
            raise RelationshipError("CONFLICT_DETAILS_REQUIRED")
        affected = self._unique_nonempty(affected_party_ids, "AFFECTED_PARTIES_REQUIRED")
        for actor in affected:
            self._require_actor(actor)
        item = ConflictDeclaration(
            declaration_id, actor_id, decision_id, interest_id, affected,
            bool(disclosed), description,
        )
        self._conflicts[declaration_id] = item
        return item

    def review_conflict(self, declaration_id: str) -> ConflictReview:
        item = self._conflicts.get(declaration_id)
        if item is None:
            raise RelationshipError("CONFLICT_DECLARATION_NOT_FOUND")
        overlapping = tuple(
            commitment.commitment_id for commitment in self._loyalty.values()
            if commitment.status is ObligationStatus.ACTIVE
            and commitment.obligor_id == item.actor_id
            and commitment.beneficiary_id in item.affected_party_ids
        )
        if not overlapping:
            status = ConflictStatus.NO_DECLARED_CONFLICT
        elif item.disclosed:
            status = ConflictStatus.DISCLOSED_CONFLICT_REQUIRES_INDEPENDENT_REVIEW
        else:
            status = ConflictStatus.POTENTIAL_CONFLICT_REQUIRES_REVIEW
        result = ConflictReview(
            declaration_id, status, overlapping,
            bool(overlapping), "UNRESOLVED",
        )
        self._conflict_reviews[declaration_id] = result
        return result

    def confidentiality_obligation(self, obligation_id: str):
        return self._confidentiality.get(obligation_id)

    def loyalty_commitment(self, commitment_id: str):
        return self._loyalty.get(commitment_id)
