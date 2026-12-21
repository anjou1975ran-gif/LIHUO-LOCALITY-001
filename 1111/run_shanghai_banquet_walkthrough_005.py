"""Walkthrough 005: factory-enforced seat invariant, isolated and NO-SAVE."""
import json

from game_room_v040.world_runtime import CommitStatus, WorldTransaction
from shanghai_banquet_factory import (
    InvalidInitialWorldState,
    create_shanghai_banquet_world,
)


def tx(runtime, operations, suffix):
    return WorldTransaction(
        transaction_id="walkthrough-005-" + suffix,
        idempotency_key="walkthrough-005-idem-" + suffix,
        world_id=runtime.world_id,
        actor_id="player",
        expected_version=runtime.version,
        operations=tuple(operations),
        authority_verified=True,
        preconditions_met=True,
    )


initial = {
    "player": {"seat_id": "none", "seat_offer_status": "pending"},
    "npc-host": {"current_action": "offers-seat"},
    "npc-companion": {"seat_id": "none"},
    "seat-04": {"kind": "seat", "status": "offered",
                "offered_to": "player", "occupied_by": "none"},
}

accept = create_shanghai_banquet_world("walkthrough-005-accept", initial)
accept_result = accept.commit(tx(accept, (
    {"entity_id": "player", "attribute": "seat_id", "value": "seat-04"},
    {"entity_id": "player", "attribute": "seat_offer_status", "value": "accepted"},
    {"entity_id": "seat-04", "attribute": "status", "value": "occupied"},
    {"entity_id": "seat-04", "attribute": "occupied_by", "value": "player"},
    {"entity_id": "seat-04", "attribute": "offered_to", "value": "none"},
), "accept"))

partial = create_shanghai_banquet_world("walkthrough-005-partial", initial)
partial_result = partial.commit(tx(partial, (
    {"entity_id": "player", "attribute": "seat_id", "value": "seat-04"},
), "partial"))

invalid_initial_rejected = False
try:
    create_shanghai_banquet_world("walkthrough-005-invalid", {
        "seat-04": {"kind": "seat", "status": "occupied",
                    "occupied_by": "none", "offered_to": "none"},
    })
except InvalidInitialWorldState:
    invalid_initial_rejected = True

assert accept_result.status is CommitStatus.COMMITTED
assert partial_result.status is CommitStatus.REJECTED
assert "OFFERED_SEAT_ALREADY_ASSIGNED" in partial_result.reasons
assert accept.state["seat-04"]["occupied_by"] == "player"
assert partial.version == 0
assert invalid_initial_rejected

print(json.dumps({
    "walkthrough": "005",
    "factory_enforces_invariant": True,
    "accept_branch": accept_result.status.value,
    "partial_assignment": {
        "status": partial_result.status.value,
        "reasons": partial_result.reasons,
        "world_version_after_rejection": partial.version,
    },
    "invalid_initial_state_rejected": invalid_initial_rejected,
    "main_modified": False,
    "save_created": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
