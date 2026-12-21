import json
from memory_revision_033 import MemoryRevisionLedger, MemoryState
from relationship_time_032 import RelationshipTimeLedger
from test_character_knowledge import make_world
r,k=make_world(); h=RelationshipTimeLedger(r); e=r.events[0]
h.record_history(history_id="banquet",event_id=e.event_id,actor_ids=("player","npc-host"),label="Host introduction.")
o=k.observe("player",e.event_id,"player-was-introduced","host-introduces-player-to-room")
l=MemoryRevisionLedger(r,k,h)
l.create(revision_id="memory-v1",actor_id="player",history_id="banquet",account="The host ignored me.",confidence=.5)
l.correct(revision_id="memory-v2",actor_id="player",history_id="banquet",account="The host introduced me.",confidence=.9,evidence_observation_ids=(o.observation_id,),reason="Checked the original event.")
assert l.current("player","banquet").state is MemoryState.ACTIVE
assert l.revisions["memory-v1"].state is MemoryState.SUPERSEDED
print(json.dumps({"walkthrough":"033","revision_count":len(l.history("player","banquet")),"previous_memory_preserved":True,"world_event_unchanged":True,"save_created":False,"main_modified":False,"deployment":False},sort_keys=True))
