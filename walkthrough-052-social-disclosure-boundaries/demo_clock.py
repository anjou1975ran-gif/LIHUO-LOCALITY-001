"""DEMO clock policy: one minute per explicit world round.
Clock is a runtime transaction, not a narrator assertion.
"""
from world_runtime import WorldTransaction

def advance_clock(world, round_id):
    if world.world_id != "SCENE_DINNER_1930":
        raise ValueError("WRONG_WORLD")
    current = world.state["scene"]["time"]
    hour, minute = map(int,current.split(":"))
    if not (0 <= hour < 24 and 0 <= minute < 60):
        raise ValueError("INVALID_CLOCK")
    total = hour*60+minute+1
    if total >= 1440:
        raise ValueError("DAY_BOUNDARY_UNSUPPORTED")
    key = f"demo-clock-{round_id}"
    return world.commit(WorldTransaction(key,key,world.world_id,"scene",world.version,
        ({"entity_id":"scene","attribute":"time","value":f"{total//60:02d}:{total%60:02d}"},),
        True,True))
