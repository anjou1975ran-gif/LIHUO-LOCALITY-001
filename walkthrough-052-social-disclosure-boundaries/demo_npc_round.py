"""Bounded NPC policy candidate for the banquet DEMO.
Uses actual selected PATH for execution; no private player intent is consumed.
"""
from attention_runtime import PathCandidate, run_attention_pulse
from dail_adapter import DAILFieldContext, review_path_grounding
from ranace_executor import ExecutionContract, AuthorityGrant, evaluate_execution_contract
from runtime_bridge import prepare_world_transaction
from demo_movement import ACTORS

POLICY = {
    "R_XIAXIN": ("提醒父親休息", "觀察周圍"),
    "R_XIAYUCHENG": ("觀察兄長", "保持沉默"),
    "R_XIABINGBING": ("關心祖父", "觀察周圍"),
    "R_LINSISI": ("準備牛奶", "觀察周圍"),
}

def npc_round(world, player, round_id):
    if player not in ACTORS:
        raise ValueError("INVALID_PLAYER")
    results = []
    for actor in sorted(ACTORS - {player}):
        state = world.state[actor]
        key = f"npc-{round_id}-{actor}"
        choices = [PathCandidate(f"{key}-{i}", actor, action,
            actor_drive=3, relevance=0 if state.get("last_action")==action else 2,
            prerequisites_met=(action!="準備牛奶" or state.get("location")=="廚房"))
            for i,action in enumerate(POLICY[actor])]
        pulse = run_attention_pulse(key, choices, ())
        if pulse.selected_path_id is None:
            continue
        path = next(p for p in choices if p.path_id==pulse.selected_path_id)
        grounding = review_path_grounding(path, DAILFieldContext(world.world_id,"banquet NPC"))
        contract = ExecutionContract(key,path.path_id,actor,path.intent,actor,actor,
            "social",key,None,False,world.world_id,(),True,key)
        grant = AuthorityGrant(key,actor,path.intent,world.world_id,True,"demo-npc-policy")
        gate = evaluate_execution_contract(pulse,grounding,contract,[grant],
            available_capabilities={actor:("social",)})
        bridge = prepare_world_transaction(gate,contract,expected_world_version=world.version,
            operations=({"entity_id":actor,"attribute":"last_action","value":path.intent},))
        if bridge.accepted_for_runtime:
            results.append((actor,world.commit(bridge.transaction)))
    return tuple(results)
