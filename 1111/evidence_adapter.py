"""Fail-closed adapter from verified World Runtime events to SAVE evidence.

This adapter does not invent route, owner, or world time. Those fields must
arrive in an explicit provenance attestation whose verification is performed
by a trusted upstream authority. The boolean/status below records that
upstream decision; this module does not perform signature verification.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from save_compiler import SourceEvidence
from world_runtime import WorldEvent, WorldRuntime


class BindingStatus(str, Enum):
    BOUND = "BOUND"
    HOLD = "HOLD"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class ProvenanceAttestation:
    attestation_ref: str
    verified_by: str
    verified: bool
    source_owner: str
    route_id: str
    world_time: str


@dataclass(frozen=True)
class EvidenceBindingResult:
    status: BindingStatus
    evidence: SourceEvidence | None
    reasons: tuple[str, ...]


def bind_world_event_to_save_evidence(
    runtime: WorldRuntime,
    event_id: str,
    attestation: ProvenanceAttestation | None,
) -> EvidenceBindingResult:
    """Bind one ledger event only when ledger and external provenance are sound."""
    matches = [event for event in runtime.events if event.event_id == event_id]
    if not matches:
        return EvidenceBindingResult(
            BindingStatus.HOLD, None, ("WORLD_EVENT_NOT_FOUND",)
        )
    if len(matches) != 1:
        return EvidenceBindingResult(
            BindingStatus.REJECTED, None, ("WORLD_EVENT_ID_NOT_UNIQUE",)
        )

    event: WorldEvent = matches[0]
    ledger_ok, ledger_errors = runtime.verify_ledger()
    if not ledger_ok:
        return EvidenceBindingResult(
            BindingStatus.REJECTED, None,
            tuple(f"LEDGER_INTEGRITY_FAILURE:{error}" for error in ledger_errors),
        )
    if event.world_id != runtime.world_id:
        return EvidenceBindingResult(
            BindingStatus.REJECTED, None, ("EVENT_WORLD_MISMATCH",)
        )
    if attestation is None:
        return EvidenceBindingResult(
            BindingStatus.HOLD, None, ("PROVENANCE_ATTESTATION_MISSING",)
        )
    if not attestation.verified:
        return EvidenceBindingResult(
            BindingStatus.HOLD, None, ("PROVENANCE_ATTESTATION_NOT_VERIFIED",)
        )

    required = (
        attestation.attestation_ref,
        attestation.verified_by,
        attestation.source_owner,
        attestation.route_id,
        attestation.world_time,
    )
    if not all(value.strip() for value in required):
        return EvidenceBindingResult(
            BindingStatus.HOLD, None, ("PROVENANCE_ATTESTATION_INCOMPLETE",)
        )

    source_ref = (
        f"world-event://{event.world_id}/{event.event_id}/{event.event_hash}"
    )
    fact = {
        "entity_id": event.entity_id,
        "attribute": event.attribute,
        "value": event.value,
        "event_type": event.event_type,
        "sequence": event.sequence,
        "actor_id": event.actor_id,
        "event_hash": event.event_hash,
        "provenance_attestation_ref": attestation.attestation_ref,
        "provenance_verified_by": attestation.verified_by,
    }
    evidence = SourceEvidence(
        ref=source_ref,
        owner=attestation.source_owner,
        route_id=attestation.route_id,
        event_id=event.event_id,
        occurred=True,
        valid=True,
        world_time=attestation.world_time,
        facts=(fact,),
    )
    return EvidenceBindingResult(BindingStatus.BOUND, evidence, ())
