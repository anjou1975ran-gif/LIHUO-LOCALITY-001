"""Isolated two-store Registry ↔ Runtime reconciliation adapter.

The Registry DB and proposal-bound Runtime Ledger DB remain separate. This
adapter never claims distributed atomic commit. It reconciles COMMITTED only
when the Runtime Ledger's proposal link and event replay verify and the
Registry's proposal receipt/payload identity matches.
"""
from __future__ import annotations

from dataclasses import dataclass

from durable_replay_registry_prototype import DurableReplayRegistry
from proposal_bound_sqlite_ledger_prototype import ProposalBoundSQLiteLedgerStore
from proposal_runtime_handoff_prototype import ProposalBinding


@dataclass(frozen=True)
class ReconciliationResult:
    status: str
    reasons: tuple[str, ...] = ()


def reconcile_registry_with_runtime(
    registry: DurableReplayRegistry,
    runtime_store: ProposalBoundSQLiteLedgerStore,
    binding: ProposalBinding,
) -> ReconciliationResult:
    ledger_ok, _, ledger_errors = runtime_store.verify_and_replay(binding.world_id)
    if not ledger_ok:
        return ReconciliationResult(
            "HOLD", ("RUNTIME_LEDGER_UNVERIFIED",) + tuple(ledger_errors)
        )

    link = runtime_store.proposal_link(binding.proposal_id)
    if link is None:
        return ReconciliationResult("HOLD", ("RUNTIME_PROPOSAL_LINK_MISSING",))

    link_fields = (
        ("world_id", binding.world_id),
        ("transaction_id", binding.transaction_id),
        ("proposal_id", binding.proposal_id),
        ("receipt_id", binding.receipt_id),
        ("receipt_digest", binding.receipt_digest),
        ("payload_digest", binding.payload_digest),
        ("contract_digest", binding.contract_digest),
        ("operation_manifest_digest", binding.operation_manifest_digest),
        ("idempotency_key", binding.idempotency_key),
        ("actor_id", binding.actor_id),
        ("expected_world_version", binding.expected_world_version),
    )
    mismatches = tuple(
        "RUNTIME_PROPOSAL_LINK_MISMATCH:" + field
        for field, expected in link_fields if link[field] != expected
    )
    if mismatches:
        return ReconciliationResult("REJECTED", mismatches)

    with registry._connect() as db:
        proposal = db.execute(
            "SELECT receipt_id, payload_digest, state FROM bridge_proposals WHERE proposal_id=?",
            (binding.proposal_id,),
        ).fetchone()
    if proposal is None:
        return ReconciliationResult("HOLD", ("REGISTRY_PROPOSAL_MISSING",))
    if proposal["receipt_id"] != binding.receipt_id:
        return ReconciliationResult("REJECTED", ("REGISTRY_RECEIPT_ID_MISMATCH",))
    if proposal["payload_digest"] != binding.payload_digest:
        return ReconciliationResult("REJECTED", ("REGISTRY_PAYLOAD_DIGEST_MISMATCH",))
    if proposal["state"] not in ("ACCEPTED", "COMMITTED"):
        return ReconciliationResult("HOLD", ("REGISTRY_PROPOSAL_NOT_RECONCILABLE",))

    try:
        recorded = registry.record_runtime_outcome(
            binding.proposal_id,
            runtime_status="COMMITTED",
            world_version=int(link["committed_world_version"]),
        )
    except Exception as exc:
        return ReconciliationResult(
            "HOLD", ("REGISTRY_OUTCOME_UPDATE_FAILED:" + type(exc).__name__,)
        )
    if recorded.status not in ("RECORDED", "IDEMPOTENT_REPLAY"):
        return ReconciliationResult("HOLD", recorded.reasons)
    return ReconciliationResult("RECONCILED")
