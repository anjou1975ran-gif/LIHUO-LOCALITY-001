"""Non-normative in-process Contract Binding prototype.

This is an isolated design experiment, NOT a production security boundary.
Python object identity is only a cooperative same-process capability pattern;
arbitrary code execution in the same process can inspect or subvert it.
No Runtime or production authorization code is modified.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping, Sequence


def canonical_digest(value: Any) -> str:
    """Stable JSON digest; reject non-JSON and non-finite values."""
    raw = json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class GateReceipt:
    decision_id: str
    issuer_id: str
    status: str
    path_id: str
    grounding_digest: str
    contract_digest: str
    operations_digest: str
    world_id: str
    expected_world_version: int
    grant_snapshot_digest: str
    nonce: str
    _issuer_capability: object


@dataclass(frozen=True)
class BoundProposal:
    accepted: bool
    receipt: GateReceipt | None
    contract_digest: str | None
    operations_digest: str | None
    reasons: tuple[str, ...]


class InProcessReceiptIssuer:
    """Trusted-component fixture; do not expose this object to untrusted callers."""

    def __init__(self, issuer_id: str):
        if not issuer_id.strip():
            raise ValueError("issuer_id required")
        self.issuer_id = issuer_id
        self.__capability = object()

    def issue(
        self, *, status: str, decision_id: str, path_id: str,
        grounding_digest: str, contract: Mapping[str, Any],
        operations: Sequence[Mapping[str, Any]],
        grant_snapshot_digest: str, nonce: str,
    ) -> GateReceipt:
        if status != "READY":
            raise ValueError("ONLY_READY_DECISIONS_MAY_ISSUE_RECEIPTS")
        if not decision_id or not path_id or not grounding_digest or not nonce:
            raise ValueError("RECEIPT_IDENTITY_FIELDS_REQUIRED")
        contract_digest = canonical_digest(contract)
        operations_digest = canonical_digest(list(operations))
        return GateReceipt(
            decision_id=decision_id,
            issuer_id=self.issuer_id,
            status=status,
            path_id=path_id,
            grounding_digest=grounding_digest,
            contract_digest=contract_digest,
            operations_digest=operations_digest,
            world_id=str(contract["world_id"]),
            expected_world_version=int(contract["expected_world_version"]),
            grant_snapshot_digest=grant_snapshot_digest,
            nonce=nonce,
            _issuer_capability=self.__capability,
        )

    def recognizes(self, receipt: GateReceipt) -> bool:
        return (
            receipt.issuer_id == self.issuer_id
            and receipt._issuer_capability is self.__capability
        )


class InProcessBoundBridge:
    """Checks that proposal bytes match one READY receipt from its issuer."""

    def __init__(self, issuer: InProcessReceiptIssuer):
        self._issuer = issuer
        self._consumed_nonces: set[str] = set()

    def prepare(
        self, receipt: GateReceipt, contract: Mapping[str, Any],
        operations: Sequence[Mapping[str, Any]], *,
        current_world_version: int,
    ) -> BoundProposal:
        reasons: list[str] = []
        contract_digest = canonical_digest(contract)
        operations_digest = canonical_digest(list(operations))

        if not self._issuer.recognizes(receipt):
            reasons.append("GATE_RECEIPT_PROVENANCE_INVALID")
        if receipt.status != "READY":
            reasons.append("GATE_RECEIPT_NOT_READY")
        if receipt.path_id != contract.get("path_id"):
            reasons.append("PATH_ID_MISMATCH")
        if receipt.contract_digest != contract_digest:
            reasons.append("CONTRACT_DIGEST_MISMATCH")
        if receipt.operations_digest != operations_digest:
            reasons.append("OPERATION_MANIFEST_DIGEST_MISMATCH")
        if receipt.world_id != contract.get("world_id"):
            reasons.append("WORLD_ID_MISMATCH")
        if receipt.expected_world_version != contract.get("expected_world_version"):
            reasons.append("EXPECTED_VERSION_CONTRACT_MISMATCH")
        if current_world_version != receipt.expected_world_version:
            reasons.append("WORLD_VERSION_STALE")
        if not receipt.grant_snapshot_digest:
            reasons.append("GRANT_SNAPSHOT_MISSING")
        if not receipt.nonce:
            reasons.append("RECEIPT_NONCE_MISSING")
        elif receipt.nonce in self._consumed_nonces:
            reasons.append("GATE_RECEIPT_REPLAYED")

        if reasons:
            return BoundProposal(
                False, None, contract_digest, operations_digest, tuple(reasons)
            )

        self._consumed_nonces.add(receipt.nonce)
        return BoundProposal(
            True, receipt, contract_digest, operations_digest, ()
        )
