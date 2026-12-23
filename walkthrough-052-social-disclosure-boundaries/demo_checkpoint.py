"""Isolated DEMO checkpoint, not canonical SAVE or authenticated storage.
Transactions are reconstructed atomically by contiguous transaction ID;
transaction ID must equal idempotency key. Initial world comes from trusted caller.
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
    from itertools import groupby
    for key, group in groupby(saved["events"],key=lambda e:e["transaction_id"]):
        events=list(group)
        first=events[0]
        if any(e["world_id"]!=first["world_id"] or e["actor_id"]!=first["actor_id"] for e in events):
            raise ValueError("TRANSACTION_GROUP_MISMATCH")
        tx=WorldTransaction(key,key,first["world_id"],first["actor_id"],world.version,
            tuple({"entity_id":e["entity_id"],"attribute":e["attribute"],
                   "event_type":e["event_type"],"value":e["value"]} for e in events),True,True)
        if world.commit(tx).status is not CommitStatus.COMMITTED or [asdict(e) for e in world.events[-len(events):]]!=events:
            raise ValueError("REPLAY_MISMATCH")
    if world.state_hash != saved["state_hash"] or world.verify_ledger() != (True,()):
        raise ValueError("CHECKPOINT_MISMATCH")
    session = DemoSession(world,saved["actor"],translator)
    clocks = [e for e in world.events if e.entity_id == "scene" and e.attribute == "time"]
    if len(clocks) != saved["turn"] or any(e.transaction_id != f"demo-clock-{i}" for i,e in enumerate(clocks,1)):
        raise ValueError("ROUND_MISMATCH")
    session.turn = saved["turn"]
    return session
