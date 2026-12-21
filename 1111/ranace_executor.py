"""RANACE execution-contract gate for AI殺很大! V0.4.

This module validates whether a selected PATH may be handed to a World Runtime.
It does not perform game actions, mutate state, or manufacture authorization.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
from typing import Mapping, Sequence

from attention_runtime import PathCandidate, PathStatus, PulseResult
from dail_adapter import GroundingReview, GroundingStatus


class GateStatus(str, Enum):
    READY = "READY_FOR_RUNTIME"
    HOLD = "HOLD"
    REJECTED = "REJECTED"
    NO_OP = "NO_OP"


@dataclass(frozen=True)
class AuthorityGrant:
    grant_id: str
    subject_id: str
    action_scope: str
    world_id: str
    valid: bool
    source: str


@dataclass(frozen=True)
class ExecutionContract:
    contract_id: str
    path_id: str
    actor_id: str
    action_type: str
    owner_id: str
    executor_id: str
    capability: str
    authority_grant_id: str
    approver_id: str | None
    required_approver: bool
    world_id: str
    preconditions: tuple[str, ...]
    preconditions_met: bool
    idempotency_key: str


@dataclass(frozen=True)
class ExecutionGateResult:
    contract_id: str | None
    status: GateStatus
    reasons: tuple[str, ...]
    audit_hash: str


def _fingerprint(payload: object) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def evaluate_execution_contract(
    pulse: PulseResult,
    grounding: GroundingReview,
    contract: ExecutionContract | None,
    grants: Sequence[AuthorityGrant],
    *,
    available_capabilities: Mapping[str, Sequence[str]],
    completed_idempotency_keys: Sequence[str] = (),
) -> ExecutionGateResult:
    """Validate authority and execution readiness without executing anything.

    Unknown or missing authority is HOLD, not implicit permission. A valid
    grant must match executor, world, and action scope. Owner, executor,
    capability holder, authority source and approver remain distinct roles.
    """
    reasons: list[str] = []

    if pulse.selected_path_id is None:
        result = GateStatus.NO_OP
        reasons.append(pulse.no_op_reason or "NO_PATH_SELECTED")
        payload = {"status": result.value, "reasons": reasons, "pulse": pulse.audit_hash}
        return ExecutionGateResult(None, result, tuple(reasons), _fingerprint(payload))

    if pulse.selected_path_id != grounding.path_id:
        result = GateStatus.HOLD
        reasons.append("PULSE_GROUNDING_PATH_MISMATCH")
    elif grounding.status is GroundingStatus.BLOCKED:
        result = GateStatus.REJECTED
        reasons.extend(grounding.reasons)
    elif grounding.status is GroundingStatus.HOLD_UNKNOWN:
        result = GateStatus.HOLD
        reasons.extend(grounding.reasons)
    elif contract is None:
        result = GateStatus.HOLD
        reasons.append("EXECUTION_CONTRACT_MISSING")
    else:
        if contract.path_id != pulse.selected_path_id:
            reasons.append("CONTRACT_PATH_MISMATCH")
        if contract.actor_id != grounding.actor_id:
            reasons.append("CONTRACT_ACTOR_MISMATCH")
        if not contract.owner_id.strip():
            reasons.append("OWNER_MISSING")
        if not contract.executor_id.strip():
            reasons.append("EXECUTOR_MISSING")
        if not contract.capability.strip():
            reasons.append("CAPABILITY_MISSING")
        if not contract.authority_grant_id.strip():
            reasons.append("AUTHORITY_REFERENCE_MISSING")
        if not contract.action_type.strip():
            reasons.append("ACTION_TYPE_MISSING")
        if not contract.world_id.strip():
            reasons.append("WORLD_ID_MISSING")
        if not contract.idempotency_key.strip():
            reasons.append("IDEMPOTENCY_KEY_MISSING")
        if contract.required_approver and not (contract.approver_id or "").strip():
            reasons.append("APPROVER_REQUIRED")
        if not contract.preconditions_met:
            reasons.append("PRECONDITIONS_NOT_MET")
        if contract.idempotency_key in completed_idempotency_keys:
            reasons.append("DUPLICATE_IDEMPOTENCY_KEY")

        grant = next((g for g in grants if g.grant_id == contract.authority_grant_id), None)
        if grant is None:
            reasons.append("AUTHORITY_GRANT_UNKNOWN")
        elif not grant.valid:
            reasons.append("AUTHORITY_GRANT_NOT_VALID")
        else:
            if grant.subject_id != contract.executor_id:
                reasons.append("AUTHORITY_SUBJECT_MISMATCH")
            if grant.world_id != contract.world_id:
                reasons.append("AUTHORITY_WORLD_MISMATCH")
            if grant.action_scope not in (contract.action_type, "*"):
                reasons.append("AUTHORITY_SCOPE_MISMATCH")
            if not grant.source.strip():
                reasons.append("AUTHORITY_SOURCE_MISSING")

        capabilities = available_capabilities.get(contract.executor_id, ())
        if contract.capability not in capabilities:
            reasons.append("EXECUTOR_CAPABILITY_NOT_AVAILABLE")

        result = GateStatus.HOLD if reasons else GateStatus.READY

    payload = {
        "pulse": pulse.audit_hash,
        "grounding": grounding.context_fingerprint,
        "contract": contract,
        "status": result.value,
        "reasons": reasons,
    }
    return ExecutionGateResult(
        contract.contract_id if contract else None,
        result,
        tuple(reasons),
        _fingerprint(payload),
    )
