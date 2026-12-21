import json
from test_memory_grounded_dialogue_047 import MemoryGroundedDialogue047Tests
case=MemoryGroundedDialogue047Tests()
runtime,aftermath,memory,obs,dialogue=case.setup_dialogue()
packet=dialogue.build_packet(actor_id="player",counterpart_id="npc-host",
 context_keywords=("business","introduction"))
print(json.dumps({"walkthrough":"047","grounding_mode":packet.grounding_mode,
 "claim_count":len(packet.claims),"all_claims_have_source":all(bool(x.source_id) for x in packet.claims),
 "all_claims_actor_owned":all(x.source_id in
  {o.observation_id for o in aftermath.observations_for("player")} |
  {r.revision_id for r in memory.own_history("player","npc-host")} for x in packet.claims),
 "reply_seed":packet.reply_seed,"world_ledger_valid":runtime.verify_ledger()[0],
 "save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
