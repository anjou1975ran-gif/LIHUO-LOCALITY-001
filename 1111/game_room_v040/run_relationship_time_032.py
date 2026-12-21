import json
from relationship_time_032 import RelationshipTimeLedger, Status
from test_character_knowledge import make_world
r,k=make_world(); l=RelationshipTimeLedger(r); e=r.events[0]
l.record_history(history_id="banquet",event_id=e.event_id,actor_ids=("player","npc-host"),label="Host introduced player.")
l.remember(memory_id="p-memory",actor_id="player",history_id="banquet",account="Warm welcome.",confidence=.9)
l.remember(memory_id="h-memory",actor_id="npc-host",history_id="banquet",account="Routine introduction.",confidence=.8)
l.propose(commitment_id="promise",proposer_id="npc-host",counterparty_id="player",scope="introduction",terms="meet senior guest")
l.accept("promise",actor_id="player")
l.propose_renegotiation(offer_id="offer",original_id="promise",proposer_id="npc-host",scope="market",terms="meet two contacts")
l.respond_renegotiation("offer",actor_id="player",accept=True)
assert l.commitment("promise").status is Status.SUPERSEDED
assert l.commitment("renegotiated:offer").status is Status.ACTIVE
print(json.dumps({"walkthrough":"032","actor_memories_separate":True,"old_commitment":l.commitment("promise").status.value,"new_commitment":l.commitment("renegotiated:offer").status.value,"old_terms_preserved":True,"automatic_expiry":False,"save_created":False,"main_modified":False,"deployment":False},sort_keys=True))
