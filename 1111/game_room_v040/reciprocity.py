"""Non-transferable reciprocity records with explicit consent and refusal.

A voluntary gift or favor creates no debt. A reciprocal obligation only exists
when its scope and return term are explicit and accepted by the other party.
No numerical debt balance or coercive relationship score is created.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ReciprocityError(ValueError):
    """A favor or reciprocal commitment violates its consent contract."""


class FavorStatus(str, Enum):
    OFFERED = "OFFERED"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    FULFILLED = "FULFILLED"
    RELEASED = "RELEASED"


class FavorKind(str, Enum):
    VOLUNTARY_GIFT = "VOLUNTARY_GIFT"
    REQUESTED_HELP = "REQUESTED_HELP"
    RECIPROCAL_EXCHANGE = "RECIPROCAL_EXCHANGE"


@dataclass(frozen=True)
class FavorProposal:
    favor_id: str
    provider_id: str
    recipient_id: str
    kind: FavorKind
    scope: str
    return_term: str
    status: FavorStatus
    accepted_by: str | None = None
    fulfillment_note: str = ""


@dataclass(frozen=True)
class ReciprocityObligation:
    obligation_id: str
    favor_id: str
    obligor_id: str
    beneficiary_id: str
    scope: str
    status: FavorStatus
    non_transferable: bool


class ReciprocityLedger:
    def __init__(self, runtime):
        self._runtime = runtime
        self._favors: dict[str, FavorProposal] = {}
        self._obligations: dict[str, ReciprocityObligation] = {}

    def _require_actor(self, actor_id):
        if actor_id not in self._runtime.state:
            raise ReciprocityError("CHARACTER_NOT_IN_WORLD")

    def propose(
        self, *, favor_id: str, provider_id: str, recipient_id: str,
        kind: FavorKind, scope: str, return_term: str = "",
    ) -> FavorProposal:
        self._require_actor(provider_id)
        self._require_actor(recipient_id)
        if provider_id == recipient_id:
            raise ReciprocityError("FAVOR_PARTIES_MUST_DIFFER")
        if not favor_id.strip() or favor_id in self._favors:
            raise ReciprocityError("FAVOR_ID_REQUIRED_OR_DUPLICATE")
        if not scope.strip():
            raise ReciprocityError("FAVOR_SCOPE_REQUIRED")
        if not isinstance(kind, FavorKind):
            raise ReciprocityError("FAVOR_KIND_ENUM_REQUIRED")
        if kind is FavorKind.VOLUNTARY_GIFT and return_term.strip():
            raise ReciprocityError("VOLUNTARY_GIFT_CANNOT_CARRY_RETURN_TERM")
        if kind is FavorKind.RECIPROCAL_EXCHANGE and not return_term.strip():
            raise ReciprocityError("RECIPROCAL_EXCHANGE_REQUIRES_EXPLICIT_RETURN_TERM")
        item = FavorProposal(
            favor_id, provider_id, recipient_id, kind, scope,
            return_term, FavorStatus.OFFERED,
        )
        self._favors[favor_id] = item
        return item

    def respond(self, favor_id: str, *, actor_id: str, accept: bool) -> FavorProposal:
        item = self._favors.get(favor_id)
        if item is None:
            raise ReciprocityError("FAVOR_NOT_FOUND")
        if actor_id != item.recipient_id:
            raise ReciprocityError("ONLY_RECIPIENT_MAY_RESPOND")
        if item.status is not FavorStatus.OFFERED:
            raise ReciprocityError("FAVOR_NOT_AWAITING_RESPONSE")
        status = FavorStatus.ACCEPTED if accept else FavorStatus.DECLINED
        updated = FavorProposal(
            item.favor_id, item.provider_id, item.recipient_id, item.kind,
            item.scope, item.return_term, status,
            accepted_by=actor_id if accept else None,
        )
        self._favors[favor_id] = updated
        if accept and item.kind is FavorKind.RECIPROCAL_EXCHANGE:
            obligation_id = f"reciprocity:{favor_id}"
            self._obligations[obligation_id] = ReciprocityObligation(
                obligation_id, favor_id, item.recipient_id, item.provider_id,
                item.return_term, FavorStatus.ACCEPTED, True,
            )
        return updated

    def record_fulfillment(
        self, favor_id: str, *, actor_id: str, note: str,
    ) -> FavorProposal:
        item = self._favors.get(favor_id)
        if item is None:
            raise ReciprocityError("FAVOR_NOT_FOUND")
        if item.status is not FavorStatus.ACCEPTED:
            raise ReciprocityError("ONLY_ACCEPTED_FAVOR_CAN_BE_FULFILLED")
        if actor_id != item.provider_id:
            raise ReciprocityError("ONLY_PROVIDER_RECORDS_FAVOR_FULFILLMENT")
        if not note.strip():
            raise ReciprocityError("FULFILLMENT_NOTE_REQUIRED")
        updated = FavorProposal(
            item.favor_id, item.provider_id, item.recipient_id, item.kind,
            item.scope, item.return_term, FavorStatus.FULFILLED,
            accepted_by=item.accepted_by, fulfillment_note=note,
        )
        self._favors[favor_id] = updated
        return updated

    def fulfill_return(self, favor_id: str, *, actor_id: str, note: str):
        obligation_id = f"reciprocity:{favor_id}"
        item = self._obligations.get(obligation_id)
        if item is None:
            raise ReciprocityError("RECIPROCAL_OBLIGATION_NOT_FOUND")
        if actor_id != item.obligor_id:
            raise ReciprocityError("ONLY_OBLIGOR_MAY_FULFILL_RETURN")
        if item.status is not FavorStatus.ACCEPTED:
            raise ReciprocityError("OBLIGATION_NOT_ACTIVE")
        if not note.strip():
            raise ReciprocityError("FULFILLMENT_NOTE_REQUIRED")
        updated = ReciprocityObligation(
            item.obligation_id, item.favor_id, item.obligor_id,
            item.beneficiary_id, item.scope, FavorStatus.FULFILLED, True,
        )
        self._obligations[obligation_id] = updated
        return updated

    def release_return(self, favor_id: str, *, authorized_by: str):
        obligation_id = f"reciprocity:{favor_id}"
        item = self._obligations.get(obligation_id)
        if item is None:
            raise ReciprocityError("RECIPROCAL_OBLIGATION_NOT_FOUND")
        if authorized_by != item.beneficiary_id:
            raise ReciprocityError("RELEASE_AUTHORITY_DENIED")
        if item.status is not FavorStatus.ACCEPTED:
            raise ReciprocityError("OBLIGATION_NOT_ACTIVE")
        updated = ReciprocityObligation(
            item.obligation_id, item.favor_id, item.obligor_id,
            item.beneficiary_id, item.scope, FavorStatus.RELEASED, True,
        )
        self._obligations[obligation_id] = updated
        return updated

    def transfer_return(self, favor_id: str, *, new_obligor_id: str):
        raise ReciprocityError("RECIPROCAL_OBLIGATION_NON_TRANSFERABLE")

    def favor(self, favor_id: str):
        return self._favors.get(favor_id)

    def obligation(self, favor_id: str):
        return self._obligations.get(f"reciprocity:{favor_id}")
