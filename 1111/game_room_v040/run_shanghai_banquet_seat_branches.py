"""Walkthrough 003: accept/decline seat offer and characterize seat collision.

Runs the exact game-room V0.4 source snapshot in a clean Python process.
All branches are isolated, non-canonical, and NO-SAVE.
"""
import json

from attention_runtime import PathCandidate, run_attention_pulse
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import AuthorityGrant, ExecutionContract, evaluate_execution_contract
from runtime_bridge import prepare_world_transaction
from seat_allocation import SeatAllocationInvariant
from world_runtime import CommitStatus, WorldRuntime


WORLD = "shanghai-banquet-seat-walkthrough-003"
UNKNOWN = (
    "companion-preferred-seat-unknown",
    "companion-private-client-relations-unknown",
    "commercial-bottom-line-unknown",
)
INITIAL = {
    "player": {
        "position": "waiting-near-host",
        "seat_offer": "seat-04-near-host",
        "seat_offer_status": "pending",
    },
    "npc-host": {"current_action": "offers-seat-04-near-host"},
    "npc-companion": {
        "current_activity": "continues-observing-from-service-area",
        "seat_id": "none",
    },
    "seat-04-near-host": {
        "kind": "seat",
        "status": "offered",
        "offered_to": "player",
        "occupied_by": "none",
    },
}
RELATIONS = (
    "host-offered-seat-04-to-player",
    "player-controls-whether-to-accept-offer",
    "companion-controls-her-own-work-position",
    "seat-must-have-at-most-one-occupant",
)
OWNERS = {
    "player-seat-choice": "player",
    "seat-offer": "banquet-host",
    "companion-position": "npc-companion",
    "world-state": "world-runtime",
}


def player_context(choice):
    return DAILFieldContext(
        world_id=WORLD,
        world_scope="Shanghai banquet room; player has received one explicit seat offer",
        relation_facts=RELATIONS,
        state_facts=(
            "seat-04-is-offered-to-player",
            "player-has-not-yet-accepted-or-declined",
            "companion-remains-at-service-position",
        ),
        unknowns=UNKNOWN,
        owners=OWNERS,
        constraints=(),
    )


def player_branch(choice):
    runtime = WorldRuntime(WORLD + "-" + choice, INITIAL, invariants=(SeatAllocationInvariant(),))
    action = "accept-seat-offer" if choice == "accept" else "decline-seat-offer"
    path = PathCandidate(
        path_id="player-" + action,
        actor_id="player",
        intent="player explicitly chooses to " + choice + " the offered seat",
        relevance=4, actor_drive=4, relation_weight=3,
        world_pressure=2, explicit_priority=1,
    )
    context = player_context(choice)
    grounding = review_path_grounding(path, context)
    assert grounding.status.value == "GROUNDED"
    assert grounding.actor_id == "player"
    pulse = run_attention_pulse(
        "seat-choice-pulse-" + choice, [path], context.constraints
    )
    assert pulse.selected_path_id == path.path_id
    contract = ExecutionContract(
        contract_id="seat-choice-contract-" + choice,
        path_id=path.path_id,
        actor_id="player",
        action_type=action,
        owner_id="player",
        executor_id="player",
        capability="seat-choice",
        authority_grant_id="grant-player-seat-choice",
        approver_id=None,
        required_approver=False,
        world_id=runtime.world_id,
        preconditions=("seat-offer-exists", "seat-offer-addressed-to-player"),
        preconditions_met=True,
        idempotency_key="seat-choice-idem-" + choice,
    )
    grant = AuthorityGrant(
        "grant-player-seat-choice", "player", action,
        runtime.world_id, True, "explicit-player-choice-fixture",
    )
    gate = evaluate_execution_contract(
        pulse, grounding, contract, [grant],
        available_capabilities={"player": ("seat-choice",)},
    )
    assert gate.status.value == "READY_FOR_RUNTIME", gate.reasons
    if choice == "accept":
        operations = (
            {"entity_id": "player", "attribute": "seat_id",
             "event_type": "PLAYER_ACCEPTS_SEAT_OFFER", "value": "seat-04-near-host"},
            {"entity_id": "player", "attribute": "seat_offer_status",
             "event_type": "SEAT_OFFER_ACCEPTED", "value": "accepted"},
            {"entity_id": "seat-04-near-host", "attribute": "status",
             "event_type": "SEAT_OCCUPIED", "value": "occupied"},
            {"entity_id": "seat-04-near-host", "attribute": "occupied_by",
             "event_type": "SEAT_OCCUPANT_SET", "value": "player"},
            {"entity_id": "seat-04-near-host", "attribute": "offered_to",
             "event_type": "SEAT_OFFER_CLOSED", "value": "none"},
        )
    else:
        operations = (
            {"entity_id": "player", "attribute": "seat_offer_status",
             "event_type": "SEAT_OFFER_DECLINED", "value": "declined"},
            {"entity_id": "seat-04-near-host", "attribute": "status",
             "event_type": "SEAT_OFFER_RELEASED", "value": "available"},
            {"entity_id": "seat-04-near-host", "attribute": "offered_to",
             "event_type": "SEAT_OFFER_WITHDRAWN", "value": "none"},
        )
    bridge = prepare_world_transaction(
        gate, contract, expected_world_version=0, operations=operations
    )
    assert bridge.accepted_for_runtime
    result = runtime.commit(bridge.transaction)
    assert result.status is CommitStatus.COMMITTED
    return runtime, path.path_id, gate.status.value


accepted, accept_path, accept_gate = player_branch("accept")
declined, decline_path, decline_gate = player_branch("decline")

assert accepted.state["player"]["seat_id"] == "seat-04-near-host"
assert accepted.state["seat-04-near-host"]["occupied_by"] == "player"
assert accepted.state["player"]["seat_offer_status"] == "accepted"
assert "seat_id" not in declined.state["player"]
assert declined.state["player"]["seat_offer_status"] == "declined"
assert declined.state["seat-04-near-host"]["status"] == "available"
assert declined.state["seat-04-near-host"]["offered_to"] == "none"

# Characterization: current generic WorldRuntime has no seat uniqueness invariant.
collision = WorldRuntime(WORLD + "-collision", accepted.state, invariants=(SeatAllocationInvariant(),))
collision_tx = __import__("world_runtime").WorldTransaction(
    transaction_id="companion-claims-player-seat",
    idempotency_key="companion-seat-collision-001",
    world_id=collision.world_id,
    actor_id="npc-companion",
    expected_version=0,
    operations=(
        {"entity_id": "npc-companion", "attribute": "seat_id",
         "event_type": "COMPANION_SEAT_CLAIMED", "value": "seat-04-near-host"},
        {"entity_id": "seat-04-near-host", "attribute": "occupied_by",
         "event_type": "SEAT_OCCUPANT_OVERWRITTEN", "value": "npc-companion"},
    ),
    authority_verified=True,
    preconditions_met=True,
)
collision_result = collision.commit(collision_tx)
collision_allowed = collision_result.status is CommitStatus.COMMITTED
assert not collision_allowed
assert "SEAT_DOUBLE_ASSIGNED" in collision_result.reasons
assert collision.state["player"]["seat_id"] == "seat-04-near-host"
assert collision.state["npc-companion"]["seat_id"] == "none"
assert collision.state["seat-04-near-host"]["occupied_by"] == "player"

print(json.dumps({
    "accept_branch": {
        "path": accept_path, "gate": accept_gate,
        "seat_id": accepted.state["player"]["seat_id"],
        "seat_occupied_by": accepted.state["seat-04-near-host"]["occupied_by"],
        "runtime_version": accepted.version,
    },
    "decline_branch": {
        "path": decline_path, "gate": decline_gate,
        "seat_assigned": "seat_id" in declined.state["player"],
        "offer_status": declined.state["player"]["seat_offer_status"],
        "seat_status": declined.state["seat-04-near-host"]["status"],
    },
    "seat_collision_characterization": {
        "runtime_commit_status": collision_result.status.value,
        "runtime_reasons": collision_result.reasons,
        "duplicate_assignment_allowed": collision_allowed,
        "player_seat_id": collision.state["player"]["seat_id"],
        "companion_seat_id": collision.state["npc-companion"]["seat_id"],
        "seat_record_occupied_by": collision.state["seat-04-near-host"]["occupied_by"],
    },
    "unknowns_preserved": True,
    "save_created": False,
}, ensure_ascii=False, sort_keys=True))
