"""SeatAllocationInvariant commit-time negative matrix; clean process."""
import json

from seat_allocation import SeatAllocationInvariant
from world_runtime import CommitStatus, WorldRuntime, WorldTransaction


def tx(world_id, transaction_id, operations=None):
    return WorldTransaction(
        transaction_id=transaction_id,
        idempotency_key="idem-" + transaction_id,
        world_id=world_id,
        actor_id="npc-host",
        expected_version=0,
        operations=operations or ({
            "entity_id": "npc-host",
            "attribute": "current_action",
            "event_type": "HOST_ACTION_TICK",
            "value": "CONTINUE",
        },),
        authority_verified=True,
        preconditions_met=True,
    )


def run_case(name, state, expected_reason=None, operations=None):
    world_id = "seat-invariant-" + name
    runtime = WorldRuntime(
        world_id, state, invariants=(SeatAllocationInvariant(),)
    )
    result = runtime.commit(tx(world_id, name, operations=operations))
    if expected_reason is None:
        assert result.status is CommitStatus.COMMITTED, (name, result)
    else:
        assert result.status is CommitStatus.REJECTED, (name, result)
        assert expected_reason in result.reasons, (name, result.reasons)
        assert runtime.version == 0
    return {"status": result.status.value, "reasons": result.reasons, "version": runtime.version}


cases = {
    "unknown_seat_reference": run_case(
        "unknown-seat-reference",
        {"player": {"seat_id": "seat-missing"}, "npc-host": {"current_action": "idle"}},
        "SEAT_REFERENCE_UNKNOWN",
    ),
    "occupied_without_occupant": run_case(
        "occupied-without-occupant",
        {"npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "occupied", "occupied_by": "none", "offered_to": "none"}},
        "OCCUPIED_SEAT_WITHOUT_OCCUPANT",
    ),
    "offered_without_recipient": run_case(
        "offered-without-recipient",
        {"npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "offered", "occupied_by": "none", "offered_to": "none"}},
        "OFFERED_SEAT_RECIPIENT_MISSING",
    ),
    "seat_back_reference_mismatch": run_case(
        "seat-backref-mismatch",
        {"player": {"seat_id": "seat-x"}, "npc-host": {"current_action": "idle", "seat_id": "none"},
         "seat-x": {"kind": "seat", "status": "occupied", "occupied_by": "npc-host", "offered_to": "none"}},
        "SEAT_OCCUPANT_BACKREF_MISMATCH",
    ),
    "partial_assignment_batch": run_case(
        "partial-assignment",
        {"player": {"seat_id": "none"}, "npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "available", "occupied_by": "none", "offered_to": "none"}},
        "AVAILABLE_SEAT_ALREADY_ASSIGNED",
        operations=({
            "entity_id": "player", "attribute": "seat_id",
            "event_type": "PLAYER_PARTIAL_SEAT_ASSIGNMENT", "value": "seat-x",
        },),
    ),
    "seat_record_only_update": run_case(
        "seat-record-only-update",
        {"player": {"seat_id": "none"}, "npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "offered", "occupied_by": "none", "offered_to": "player"}},
        "SEAT_OCCUPANT_BACKREF_MISMATCH",
        operations=(
            {"entity_id": "seat-x", "attribute": "status", "event_type": "SEAT_OCCUPIED", "value": "occupied"},
            {"entity_id": "seat-x", "attribute": "occupied_by", "event_type": "SEAT_OCCUPANT_SET", "value": "player"},
            {"entity_id": "seat-x", "attribute": "offered_to", "event_type": "SEAT_OFFER_CLOSED", "value": "none"},
        ),
    ),
    "same_transaction_double_claim": run_case(
        "same-transaction-double-claim",
        {"player": {"seat_id": "none"}, "npc-companion": {"seat_id": "none"},
         "npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "available", "occupied_by": "none", "offered_to": "none"}},
        "SEAT_DOUBLE_ASSIGNED",
        operations=(
            {"entity_id": "player", "attribute": "seat_id", "event_type": "PLAYER_CLAIMS_SEAT", "value": "seat-x"},
            {"entity_id": "npc-companion", "attribute": "seat_id", "event_type": "COMPANION_CLAIMS_SEAT", "value": "seat-x"},
            {"entity_id": "seat-x", "attribute": "status", "event_type": "SEAT_OCCUPIED", "value": "occupied"},
            {"entity_id": "seat-x", "attribute": "occupied_by", "event_type": "SEAT_OCCUPANT_SET", "value": "player"},
            {"entity_id": "seat-x", "attribute": "offered_to", "event_type": "SEAT_OFFER_CLOSED", "value": "none"},
        ),
    ),
    "valid_unassigned_state": run_case(
        "valid-unassigned",
        {"player": {"seat_id": "none"}, "npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "available", "occupied_by": "none", "offered_to": "none"}},
    ),
    "valid_offered_state": run_case(
        "valid-offered",
        {"player": {"seat_id": "none"}, "npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "offered", "occupied_by": "none", "offered_to": "player"}},
    ),
    "valid_occupied_state": run_case(
        "valid-occupied",
        {"player": {"seat_id": "seat-x"}, "npc-host": {"current_action": "idle"},
         "seat-x": {"kind": "seat", "status": "occupied", "occupied_by": "player", "offered_to": "none"}},
    ),
}

print(json.dumps(cases, ensure_ascii=False, sort_keys=True))
