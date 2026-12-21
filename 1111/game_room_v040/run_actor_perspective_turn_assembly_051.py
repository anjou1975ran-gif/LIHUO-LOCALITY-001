import json
from test_actor_perspective_turn_assembly_051 import ActorPerspectiveTurnAssembly051Tests
from actor_perspective_turn_assembly_051 import ActorVoice051
case=ActorPerspectiveTurnAssembly051Tests()
runtime,disposition,assembler,relationship,obs=case.setup_turn()
turn=assembler.assemble(disposition=disposition,voice=ActorVoice051(),relationship=relationship)
print(json.dumps({"walkthrough":"051","speaker":turn.speaker_id,"addressee":turn.addressee_id,
 "text":turn.text,"accepted_clause_ids":list(turn.accepted_clause_ids),
 "held_clause_ids":list(turn.held_clause_ids),"accepted_source_ids":list(turn.accepted_source_ids),
 "relationship_register":turn.relationship_register,"private_memory_disclosed":turn.private_memory_disclosed,
 "write_performed":turn.write_performed,"world_ledger_valid":runtime.verify_ledger()[0],
 "save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
