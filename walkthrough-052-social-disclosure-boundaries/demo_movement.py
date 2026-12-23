"""Bounded DEMO movement adapter. Session supplies actor and turn.
Translator proposals are not authority; only the local movement policy grants it.
"""
from attention_runtime import PathCandidate, run_attention_pulse
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import ExecutionContract, AuthorityGrant, evaluate_execution_contract
from runtime_bridge import prepare_world_transaction

ACTORS = frozenset(("R_XIAXIN","R_XIAYUCHENG","R_XIABINGBING","R_LINSISI"))
ROOMS = frozenset(("客廳","廚房"))

def execute_movement(world, intent, session_actor, turn):
    if intent.actor_id != session_actor or session_actor not in ACTORS:
        return None
    if world.world_id != "SCENE_DINNER_1930" or intent.action != "move" or intent.target not in ROOMS:
        return None
    if session_actor not in world.state or world.state[session_actor].get("location") not in ROOMS:
        return None
    key = f"demo-move-{session_actor}-{turn}"
    path = PathCandidate(key, session_actor, "move", actor_drive=3)
    context = DAILFieldContext(world.world_id, "banquet movement")
    pulse = run_attention_pulse(key, [path], ())
    grounding = review_path_grounding(path, context)
    contract = ExecutionContract(key,key,session_actor,"move",session_actor,session_actor,
        "movement",key,None,False,world.world_id,(),True,key)
    grant = AuthorityGrant(key,session_actor,"move",world.world_id,True,"demo-room-policy")
    gate = evaluate_execution_contract(pulse,grounding,contract,[grant],
        available_capabilities={session_actor:("movement",)})
    bridge = prepare_world_transaction(gate,contract,expected_world_version=world.version,
        operations=({"entity_id":session_actor,"attribute":"location","value":intent.target},))
    if not bridge.accepted_for_runtime:
        return None
    return world.commit(bridge.transaction)
