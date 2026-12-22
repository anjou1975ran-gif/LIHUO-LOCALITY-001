"""Isolated DEMO checkpoint, not canonical SAVE or authenticated storage.
Only single-operation transactions with transaction ID equal to idempotency key
are supported by this candidate. Initial world comes from trusted caller.
"""
from dataclasses import asdict
from world_runtime import WorldTransaction, CommitStatus
from demo_session import DemoSession

def checkpoint(session):
    return {"schema":1,"actor":session.actor,"turn":session.turn,
            "world_id":session.world.world_id,"events":[asdict(e) for e in session.world.events],
            "state_hash":session.world.state_hash}

def restore(saved, opening_factory, translator):
    if saved["schema"] != 1 or type(saved["turn"]) is not int or saved["turn"] < 0:
        raise ValueError("INVALID_CHECKPOINT")
    world = opening_factory()
    if saved["world_id"] != world.world_id:
        raise ValueError("WORLD_MISMATCH")
    for event in saved["events"]:
        key = event["transaction_id"]
        tx = WorldTransaction(key,key,event["world_id"],event["actor_id"],world.version,
            ({"entity_id":event["entity_id"],"attribute":event["attribute"],
              "event_type":event["event_type"],"value":event["value"]},),True,True)
        if world.commit(tx).status is not CommitStatus.COMMITTED or asdict(world.events[-1]) != event:
            raise ValueError("REPLAY_MISMATCH")
    if world.state_hash != saved["state_hash"] or world.verify_ledger() != (True,()):
        raise ValueError("CHECKPOINT_MISMATCH")
    session = DemoSession(world,saved["actor"],translator)
    clocks = [e for e in world.events if e.entity_id == "scene" and e.attribute == "time"]
    if len(clocks) != saved["turn"] or any(e.transaction_id != f"demo-clock-{i}" for i,e in enumerate(clocks,1)):
        raise ValueError("ROUND_MISMATCH")
    session.turn = saved["turn"]
    return session
