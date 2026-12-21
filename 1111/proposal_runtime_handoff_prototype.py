"""Increment 025 isolated proposal-bound Runtime handoff prototype.

This is an adapter/test experiment only. It does not modify or wire into the
canonical Runtime, Bridge, or Registry. RuntimeCommitReceipt is not signed;
its evidence is checked against the supplied local Runtime ledger. The current
Runtime ledger does not persist proposal_id, so this is not a production
cross-boundary proof or a complete durable proposal-to-transaction binding.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping, Sequence

from durable_replay_registry_prototype import DurableReplayRegistry
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


def fixture_digest(value: Any) -> str:
    """Test-only deterministic JSON digest; not claimed as RFC 8785 JCS."""
    raw = json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def operation_manifest(operations: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "entity_id": op.get("entity_id"),
            "attribute": op.get("attribute"),
            "event_type": str(op.get("event_type", "STATE_CHANGED")),
            "value": op.get("value"),
        }
        for op in operations
    ]


def transaction_payload_digest(tx: WorldTransaction) -> str:
    return fixture_digest({
        "transaction_id": tx.transaction_id,
        "idempotency_key": tx.idempotency_key,
        "world_id": tx.world_id,
        "actor_id": tx.actor_id,
        "expected_version": tx.expected_version,
        "operations": operation_manifest(tx.operations),
    })


@dataclass(frozen=True)
class ProposalBinding:
    proposal_id: str
    receipt_id: str
    receipt_digest: str
    payload_digest: str
    contract_digest: str
    operation_manifest_digest: str
    world_id: str
    transaction_id: str
    idempotency_key: str
    actor_id: str
    expected_world_version: int

    @classmethod
    def from_transaction(
        cls, *, proposal_id: str, receipt_id: str, receipt_digest: str,
        contract_digest: str, transaction: WorldTransaction,
    ) -> "ProposalBinding":
        operation_digest = fixture_digest(operation_manifest(transaction.operations))
        payload = {
            "proposal_id": proposal_id,
            "receipt_id": receipt_id,
            "receipt_digest": receipt_digest,
            "contract_digest": contract_digest,
            "operation_manifest_digest": operation_digest,
            "world_id": transaction.world_id,
            "transaction_id": transaction.transaction_id,
            "idempotency_key": transaction.idempotency_key,
            "actor_id": transaction.actor_id,
            "expected_world_version": transaction.expected_version,
        }
        return cls(
            proposal_id=proposal_id,
            receipt_id=receipt_id,
            receipt_digest=receipt_digest,
            payload_digest=fixture_digest(payload),
            contract_digest=contract_digest,
            operation_manifest_digest=operation_digest,
            world_id=transaction.world_id,
            transaction_id=transaction.transaction_id,
            idempotency_key=transaction.idempotency_key,
            actor_id=transaction.actor_id,
            expected_world_version=transaction.expected_version,
        )


@dataclass(frozen=True)
class RuntimeCommitReceipt:
    proposal_id: str
    receipt_id: str
    receipt_digest: str
    payload_digest: str
    contract_digest: str
    operation_manifest_digest: str
    world_id: str
    transaction_id: str
    idempotency_key: str
    actor_id: str
    expected_world_version: int
    committed_world_version: int
    event_ids: tuple[str, ...]
    runtime_status: str
    runtime_event_digest: str


@dataclass(frozen=True)
class HandoffResult:
    status: str
    reasons: tuple[str, ...]
    runtime_status: str | None = None
    receipt: RuntimeCommitReceipt | None = None


def bind_transaction(
    binding: ProposalBinding, tx: WorldTransaction,
) -> tuple[bool, tuple[str, ...]]:
    reasons: list[str] = []
    if binding.world_id != tx.world_id:
        reasons.append("BOUND_WORLD_ID_MISMATCH")
    if binding.transaction_id != tx.transaction_id:
        reasons.append("BOUND_TRANSACTION_ID_MISMATCH")
    if binding.idempotency_key != tx.idempotency_key:
        reasons.append("BOUND_IDEMPOTENCY_KEY_MISMATCH")
    if binding.actor_id != tx.actor_id:
        reasons.append("BOUND_ACTOR_ID_MISMATCH")
    if binding.expected_world_version != tx.expected_version:
        reasons.append("BOUND_EXPECTED_VERSION_MISMATCH")
    operation_digest = fixture_digest(operation_manifest(tx.operations))
    if binding.operation_manifest_digest != operation_digest:
        reasons.append("BOUND_OPERATION_DIGEST_MISMATCH")
    expected_payload = ProposalBinding.from_transaction(
        proposal_id=binding.proposal_id,
        receipt_id=binding.receipt_id,
        receipt_digest=binding.receipt_digest,
        contract_digest=binding.contract_digest,
        transaction=tx,
    ).payload_digest
    if binding.payload_digest != expected_payload:
        reasons.append("BOUND_PAYLOAD_DIGEST_MISMATCH")
    return not reasons, tuple(reasons)


def _runtime_events(runtime: WorldRuntime, transaction_id: str):
    return tuple(e for e in runtime.events if e.transaction_id == transaction_id)


def build_runtime_commit_receipt(
    binding: ProposalBinding, tx: WorldTransaction,
    runtime: WorldRuntime, runtime_status: CommitStatus,
) -> HandoffResult:
    if runtime_status not in (CommitStatus.COMMITTED, CommitStatus.IDEMPOTENT_REPLAY):
        return HandoffResult(
            "HOLD", ("RUNTIME_DID_NOT_COMMIT",), runtime_status.value, None
        )
    valid, reasons = bind_transaction(binding, tx)
    if not valid:
        return HandoffResult("REJECTED", reasons, runtime_status.value, None)
    if runtime.world_id != binding.world_id:
        return HandoffResult("REJECTED", ("RUNTIME_WORLD_MISMATCH",), runtime_status.value)

    memory_ok, memory_errors = runtime.verify_ledger()
    if not memory_ok:
        return HandoffResult("HOLD", ("RUNTIME_MEMORY_LEDGER_INVALID",) + memory_errors,
                             runtime_status.value)
    store = getattr(runtime, "_ledger_store", None)
    if store is not None:
        durable_ok, _, durable_errors = store.verify_and_replay(binding.world_id)
        if not durable_ok:
            return HandoffResult("HOLD", ("RUNTIME_DURABLE_LEDGER_INVALID",) + durable_errors,
                                 runtime_status.value)

    events = _runtime_events(runtime, binding.transaction_id)
    expected_operations = operation_manifest(tx.operations)
    actual_operations = [
        {
            "entity_id": e.entity_id,
            "attribute": e.attribute,
            "event_type": e.event_type,
            "value": e.value,
        }
        for e in events
    ]
    if not events:
        return HandoffResult(
            "HOLD", ("RUNTIME_COMMIT_EVIDENCE_MISSING",), runtime_status.value
        )
    if actual_operations != expected_operations:
        return HandoffResult(
            "REJECTED", ("RUNTIME_REPLAY_PAYLOAD_MISMATCH",), runtime_status.value
        )

    expected_ids = tuple(
        f"{binding.transaction_id}:{index}"
        for index in range(1, len(expected_operations) + 1)
    )
    actual_ids = tuple(e.event_id for e in events)
    if actual_ids != expected_ids:
        return HandoffResult(
            "HOLD", ("RUNTIME_EVENT_IDENTITY_MISMATCH",), runtime_status.value
        )

    event_digest = fixture_digest([
        {
            "event_id": e.event_id,
            "sequence": e.sequence,
            "world_id": e.world_id,
            "actor_id": e.actor_id,
            "event_type": e.event_type,
            "entity_id": e.entity_id,
            "attribute": e.attribute,
            "value": e.value,
            "event_hash": e.event_hash,
        }
        for e in events
    ])
    receipt = RuntimeCommitReceipt(
        proposal_id=binding.proposal_id,
        receipt_id=binding.receipt_id,
        receipt_digest=binding.receipt_digest,
        payload_digest=binding.payload_digest,
        contract_digest=binding.contract_digest,
        operation_manifest_digest=binding.operation_manifest_digest,
        world_id=binding.world_id,
        transaction_id=binding.transaction_id,
        idempotency_key=binding.idempotency_key,
        actor_id=binding.actor_id,
        expected_world_version=binding.expected_world_version,
        committed_world_version=max(e.sequence for e in events),
        event_ids=actual_ids,
        runtime_status=runtime_status.value,
        runtime_event_digest=event_digest,
    )
    return HandoffResult("RECEIPT_READY", (), runtime_status.value, receipt)


def verify_runtime_commit_receipt(
    binding: ProposalBinding,
    receipt: RuntimeCommitReceipt,
    runtime: WorldRuntime,
) -> HandoffResult:
    fields = (
        "proposal_id", "receipt_id", "receipt_digest", "payload_digest",
        "contract_digest", "operation_manifest_digest", "world_id",
        "transaction_id", "idempotency_key", "actor_id",
        "expected_world_version",
    )
    mismatches = tuple(
        "RECEIPT_BINDING_MISMATCH:" + name
        for name in fields if getattr(receipt, name) != getattr(binding, name)
    )
    if mismatches:
        return HandoffResult("REJECTED", mismatches, receipt.runtime_status)
    if receipt.runtime_status not in (
        CommitStatus.COMMITTED.value, CommitStatus.IDEMPOTENT_REPLAY.value
    ):
        return HandoffResult("REJECTED", ("RECEIPT_STATUS_NOT_COMMITTED",),
                             receipt.runtime_status)
    if runtime.world_id != binding.world_id:
        return HandoffResult("REJECTED", ("RUNTIME_WORLD_MISMATCH",),
                             receipt.runtime_status)

    memory_ok, memory_errors = runtime.verify_ledger()
    if not memory_ok:
        return HandoffResult("HOLD", ("RUNTIME_MEMORY_LEDGER_INVALID",) + memory_errors,
                             receipt.runtime_status)
    store = getattr(runtime, "_ledger_store", None)
    if store is not None:
        durable_ok, _, durable_errors = store.verify_and_replay(binding.world_id)
        if not durable_ok:
            return HandoffResult("HOLD", ("RUNTIME_DURABLE_LEDGER_INVALID",) + durable_errors,
                                 receipt.runtime_status)

    events = _runtime_events(runtime, binding.transaction_id)
    actual_ids = tuple(e.event_id for e in events)
    if actual_ids != receipt.event_ids or not events:
        return HandoffResult("HOLD", ("RUNTIME_EVENT_EVIDENCE_MISMATCH",),
                             receipt.runtime_status)
    if any(e.world_id != binding.world_id or e.actor_id != binding.actor_id
           for e in events):
        return HandoffResult("REJECTED", ("RUNTIME_EVENT_ACTOR_OR_WORLD_MISMATCH",),
                             receipt.runtime_status)
    expected_sequences = tuple(
        range(binding.expected_world_version + 1,
              binding.expected_world_version + 1 + len(events))
    )
    if tuple(e.sequence for e in events) != expected_sequences:
        return HandoffResult("REJECTED", ("RUNTIME_EVENT_SEQUENCE_MISMATCH",),
                             receipt.runtime_status)
    actual_operations = [
        {
            "entity_id": e.entity_id,
            "attribute": e.attribute,
            "event_type": e.event_type,
            "value": e.value,
        }
        for e in events
    ]
    actual_operation_digest = fixture_digest(actual_operations)
    if actual_operation_digest != binding.operation_manifest_digest:
        return HandoffResult("REJECTED", ("RUNTIME_OPERATION_DIGEST_MISMATCH",),
                             receipt.runtime_status)
    expected_payload = fixture_digest({
        "proposal_id": binding.proposal_id,
        "receipt_id": binding.receipt_id,
        "receipt_digest": binding.receipt_digest,
        "contract_digest": binding.contract_digest,
        "operation_manifest_digest": actual_operation_digest,
        "world_id": binding.world_id,
        "transaction_id": binding.transaction_id,
        "idempotency_key": binding.idempotency_key,
        "actor_id": binding.actor_id,
        "expected_world_version": binding.expected_world_version,
    })
    if expected_payload != binding.payload_digest:
        return HandoffResult("REJECTED", ("RUNTIME_BOUND_PAYLOAD_DIGEST_MISMATCH",),
                             receipt.runtime_status)
    event_digest = fixture_digest([
        {
            "event_id": e.event_id, "sequence": e.sequence,
            "world_id": e.world_id, "actor_id": e.actor_id,
            "event_type": e.event_type, "entity_id": e.entity_id,
            "attribute": e.attribute, "value": e.value,
            "event_hash": e.event_hash,
        }
        for e in events
    ])
    if event_digest != receipt.runtime_event_digest:
        return HandoffResult("REJECTED", ("RUNTIME_EVENT_DIGEST_MISMATCH",),
                             receipt.runtime_status)
    if receipt.committed_world_version != max(e.sequence for e in events):
        return HandoffResult("REJECTED", ("RUNTIME_VERSION_EVIDENCE_MISMATCH",),
                             receipt.runtime_status)
    return HandoffResult("VERIFIED", (), receipt.runtime_status, receipt)


def reconcile_committed_proposal(
    registry: DurableReplayRegistry,
    binding: ProposalBinding,
    receipt: RuntimeCommitReceipt,
    runtime: WorldRuntime,
) -> HandoffResult:
    verification = verify_runtime_commit_receipt(binding, receipt, runtime)
    if verification.status != "VERIFIED":
        return verification
    # Read the durable proposal row and compare its receipt/payload binding.
    with registry._connect() as db:
        row = db.execute(
            "SELECT receipt_id, payload_digest FROM bridge_proposals WHERE proposal_id=?",
            (binding.proposal_id,),
        ).fetchone()
    if row is None:
        return HandoffResult("HOLD", ("BRIDGE_PROPOSAL_NOT_FOUND",),
                             receipt.runtime_status)
    if row["receipt_id"] != binding.receipt_id:
        return HandoffResult("REJECTED", ("BRIDGE_RECEIPT_ID_MISMATCH",),
                             receipt.runtime_status)
    if row["payload_digest"] != binding.payload_digest:
        return HandoffResult("REJECTED", ("BRIDGE_PAYLOAD_DIGEST_MISMATCH",),
                             receipt.runtime_status)
    recorded = registry.record_runtime_outcome(
        binding.proposal_id,
        runtime_status=receipt.runtime_status,
        world_version=receipt.committed_world_version,
    )
    if recorded.status not in ("RECORDED", "IDEMPOTENT_REPLAY"):
        return HandoffResult("HOLD", recorded.reasons, receipt.runtime_status)
    return HandoffResult("RECONCILED", (), receipt.runtime_status, receipt)
