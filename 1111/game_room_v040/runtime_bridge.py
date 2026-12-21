"""Narrow hand-off from a passed RANACE gate to World Runtime.

The bridge accepts only a READY gate result and a matching execution contract.
It builds a proposed transaction; World Runtime still performs its own
version, precondition, idempotency and atomic-batch checks.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from ranace_executor import ExecutionContract, ExecutionGateResult, GateStatus
from world_runtime import WorldTransaction


@dataclass(frozen=True)
class BridgeResult:
    accepted_for_runtime: bool
    transaction: WorldTransaction | None
    reasons: tuple[str, ...]


def prepare_world_transaction(
    gate: ExecutionGateResult,
    contract: ExecutionContract,
    *,
    expected_world_version: int,
    operations: Sequence[Mapping[str, Any]],
) -> BridgeResult:
    reasons: list[str] = []
    if gate.status is not GateStatus.READY:
        reasons.append("EXECUTION_GATE_NOT_READY")
    if gate.contract_id != contract.contract_id:
        reasons.append("GATE_CONTRACT_ID_MISMATCH")
    if not contract.preconditions_met:
        reasons.append("CONTRACT_PRECONDITIONS_NOT_MET")
    if not operations:
        reasons.append("NO_WORLD_OPERATIONS")
    if reasons:
        return BridgeResult(False, None, tuple(reasons))

    tx = WorldTransaction(
        transaction_id=contract.contract_id,
        idempotency_key=contract.idempotency_key,
        world_id=contract.world_id,
        actor_id=contract.actor_id,
        expected_version=expected_world_version,
        operations=tuple(dict(op) for op in operations),
        authority_verified=True,
        preconditions_met=True,
    )
    return BridgeResult(True, tx, ())
