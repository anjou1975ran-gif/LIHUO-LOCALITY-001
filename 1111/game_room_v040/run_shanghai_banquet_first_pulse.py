"""Non-canonical, no-SAVE Shanghai banquet first-pulse walkthrough.

Runs in a clean Python process against the exact game-room V0.4 source snapshot.
"""
import json

from attention_runtime import PathCandidate, run_attention_pulse
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import AuthorityGrant, ExecutionContract, evaluate_execution_contract
from runtime_bridge import prepare_world_transaction
from world_runtime import CommitStatus, WorldRuntime


WORLD_ID = "shanghai-banquet-host-review-001"
unknowns = (
    "exact-seat-assignment-unknown",
    "full-seating-plan-unknown",
    "companion-preferred-seat-unknown",
    "commercial-bottom-line-unknown",
    "other-guests-private-motives-unknown",
)
relations = (
    "host-invited-player-through-mutual-acquaintance",
    "host-controls-introduction-order",
    "senior-guest-protects-existing-business-position",
    "young-partner-seeks-independent-opportunities",
    "companion-hostess-has-own-work-goals-and-refusal-right",
)
owners = {
    "player-action": "player",
    "banquet-seating": "host",
    "companion-work-and-position": "companion",
    "world-state": "world-runtime",
}
context = DAILFieldContext(
    world_id=WORLD_ID,
    world_scope="private business banquet in Shanghai; invitation-only room",
    relation_facts=relations,
    state_facts=(
        "player-has-entered-room", "host-is-greeting-player",
        "some-guests-are-already-seated", "first-round-conversation-has-not-started",
    ),
    unknowns=unknowns,
    owners=owners,
    constraints=(),
)

player_path = PathCandidate(
    path_id="player-wait-for-host-cue", actor_id="player",
    intent="accept greeting and wait for host cue",
    relevance=4, actor_drive=3, relation_weight=4,
    world_pressure=2, explicit_priority=1,
)
player_grounding = review_path_grounding(player_path, context)
assert player_grounding.status.value == "GROUNDED"
assert player_grounding.actor_id == player_path.actor_id
player_alternatives = [
    player_path,
    PathCandidate(
        path_id="player-self-select-seat", actor_id="player",
        intent="choose a seat before the host has assigned one",
        prerequisites_met=False,
        relevance=2, actor_drive=1, relation_weight=1,
        world_pressure=1, explicit_priority=0,
    ),
    PathCandidate(
        path_id="player-approach-senior-guest", actor_id="player",
        intent="approach senior guest before being introduced",
        prerequisites_met=False,
        relevance=2, actor_drive=2, relation_weight=1,
        world_pressure=1, explicit_priority=0,
    ),
    PathCandidate(
        path_id="player-observe-room", actor_id="player",
        intent="quietly observe the room",
        relevance=2, actor_drive=1, relation_weight=2,
        world_pressure=1, explicit_priority=0,
    ),
]
player_pulse = run_attention_pulse(
    "banquet-player-pulse-001", player_alternatives, context.constraints
)
assert player_pulse.selected_path_id == player_path.path_id

player_contract = ExecutionContract(
    contract_id="banquet-contract-player-001",
    path_id=player_path.path_id,
    actor_id="player",
    action_type="wait-for-host-cue",
    owner_id="player",
    executor_id="player",
    capability="social-approach",
    authority_grant_id="grant-player-invitation",
    approver_id=None,
    required_approver=False,
    world_id=WORLD_ID,
    preconditions=("invitation-valid", "player-at-entry"),
    preconditions_met=True,
    idempotency_key="banquet-player-wait-001",
)
player_grant = AuthorityGrant(
    "grant-player-invitation", "player", "wait-for-host-cue",
    WORLD_ID, True, "scenario-invitation-fixture",
)
player_gate = evaluate_execution_contract(
    player_pulse, player_grounding, player_contract, [player_grant],
    available_capabilities={"player": ("social-approach",)},
)
assert player_gate.status.value == "READY_FOR_RUNTIME", player_gate.reasons
player_bridge = prepare_world_transaction(
    player_gate, player_contract, expected_world_version=0,
    operations=({
        "entity_id": "player", "attribute": "position",
        "event_type": "PLAYER_WAITING_FOR_HOST_CUE",
        "value": "waiting-near-host",
    },),
)
assert player_bridge.accepted_for_runtime, player_bridge.reasons

runtime = WorldRuntime(
    WORLD_ID,
    {
        "player": {"position": "entry-threshold"},
        "npc-host": {"current_action": "greeting-new-guest"},
        "npc-senior-guest": {"seat_status": "seated"},
        "npc-young-partner": {"seat_status": "seated"},
        "npc-companion": {"current_activity": "observing-room"},
    },
)
first = runtime.commit(player_bridge.transaction)
assert first.status is CommitStatus.COMMITTED

host_context = DAILFieldContext(
    world_id=WORLD_ID,
    world_scope="same banquet room; host controls introductions and seating",
    relation_facts=relations,
    state_facts=(
        "player-is-waiting-near-host",
        "host-is-responsible-for-seating-and-introductions",
        "senior-guest-is-already-seated",
        "young-partner-is-already-seated",
        "companion-is-observing-and-not-yet-assigned-a-seat",
    ),
    unknowns=unknowns,
    owners=owners,
    constraints=(),
)
host_path = PathCandidate(
    path_id="host-asks-new-guest-to-wait", actor_id="npc-host",
    intent="acknowledge new guest and arrange introductions before seating",
    relevance=4, actor_drive=4, relation_weight=4,
    world_pressure=3, explicit_priority=1,
)
host_grounding = review_path_grounding(host_path, host_context)
assert host_grounding.status.value == "GROUNDED"
assert host_grounding.actor_id == host_path.actor_id
host_alternatives = [
    host_path,
    PathCandidate(
        path_id="host-assign-seat-immediately", actor_id="npc-host",
        intent="assign a specific seat before checking the full seating arrangement",
        prerequisites_met=False,
        relevance=3, actor_drive=2, relation_weight=2,
        world_pressure=2, explicit_priority=0,
    ),
    PathCandidate(
        path_id="host-start-business-talk", actor_id="npc-host",
        intent="start commercial negotiation before introductions",
        prerequisites_met=False,
        relevance=2, actor_drive=2, relation_weight=1,
        world_pressure=2, explicit_priority=0,
    ),
    PathCandidate(
        path_id="host-wait-for-senior-guest", actor_id="npc-host",
        intent="wait for the senior guest to finish a sentence",
        relevance=2, actor_drive=2, relation_weight=2,
        world_pressure=1, explicit_priority=0,
    ),
]
host_pulse = run_attention_pulse(
    "banquet-host-pulse-001", host_alternatives, host_context.constraints
)
assert host_pulse.selected_path_id == host_path.path_id
host_contract = ExecutionContract(
    contract_id="banquet-contract-host-001",
    path_id=host_path.path_id,
    actor_id="npc-host",
    action_type="acknowledge-and-hold-guest",
    owner_id="banquet-host",
    executor_id="npc-host",
    capability="social-hosting",
    authority_grant_id="grant-host-seating",
    approver_id=None,
    required_approver=False,
    world_id=WORLD_ID,
    preconditions=("host-present", "player-waiting"),
    preconditions_met=True,
    idempotency_key="banquet-host-wait-001",
)
host_grant = AuthorityGrant(
    "grant-host-seating", "npc-host", "acknowledge-and-hold-guest",
    WORLD_ID, True, "scenario-host-role-fixture",
)
host_gate = evaluate_execution_contract(
    host_pulse, host_grounding, host_contract, [host_grant],
    available_capabilities={"npc-host": ("social-hosting",)},
)
assert host_gate.status.value == "READY_FOR_RUNTIME", host_gate.reasons
host_bridge = prepare_world_transaction(
    host_gate, host_contract, expected_world_version=runtime.version,
    operations=({
        "entity_id": "npc-host", "attribute": "current_action",
        "event_type": "HOST_ASKS_GUEST_TO_WAIT",
        "value": "arrange-introductions-before-seating",
    },),
)
assert host_bridge.accepted_for_runtime, host_bridge.reasons
second = runtime.commit(host_bridge.transaction)
assert second.status is CommitStatus.COMMITTED

assert runtime.state["player"]["position"] == "waiting-near-host"
assert runtime.state["npc-host"]["current_action"] == "arrange-introductions-before-seating"
assert runtime.state["npc-companion"]["current_activity"] == "observing-room"
assert "seat_id" not in runtime.state["player"]
assert runtime.version == 2
assert len(runtime.events) == 2
assert runtime.verify_ledger()[0]

print(json.dumps({
    "world_id": WORLD_ID,
    "selected_paths": [player_pulse.selected_path_id, host_pulse.selected_path_id],
    "player_candidate_statuses": {
        d.path_id: d.status.value for d in player_pulse.decisions
    },
    "host_candidate_statuses": {
        d.path_id: d.status.value for d in host_pulse.decisions
    },
    "gate_statuses": [player_gate.status.value, host_gate.status.value],
    "grounding_actor_ids": [player_grounding.actor_id, host_grounding.actor_id],
    "bridge_acceptances": [player_bridge.accepted_for_runtime, host_bridge.accepted_for_runtime],
    "runtime_version": runtime.version,
    "event_count": len(runtime.events),
    "unknowns_preserved": (
        "companion-preferred-seat-unknown" in player_grounding.preserved_unknowns
        and "commercial-bottom-line-unknown" in host_grounding.preserved_unknowns
    ),
    "companion_agency_preserved": (
        runtime.state["npc-companion"]["current_activity"] == "observing-room"
    ),
    "seat_assigned": "seat_id" in runtime.state["player"],
    "save_created": False,
}, ensure_ascii=False, sort_keys=True))
