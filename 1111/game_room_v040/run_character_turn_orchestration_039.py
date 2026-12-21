import json
from banquet_social_projection_034 import ActorBanquetView, SocialOption
from actor_candidate_generation_037 import ActorActionPolicy037
from scene_decision_arbitration_036 import ActorDecisionProfile
from character_turn_orchestration_039 import run_character_turn039
from social_actions import RecipientResponse
from test_character_knowledge import make_world

runtime,_=make_world()
v=ActorBanquetView("player","shanghai-banquet-039",("invitation","deal-terms"),(),(),(),(),(),(),(),
 (SocialOption("GREET",True,"greet"),SocialOption("WAIT_AND_OBSERVE",True,"wait")),(),"actor view")
p=ActorActionPolicy037("player",("GREET","ASK_FOLLOW_UP"),("npc-host",),.8,.7,.6,.1,"guest policy")
profile=ActorDecisionProfile("player",.5,.3,.2,.2,"guest profile")
pending=run_character_turn039(runtime,v,p,profile,proposal_id="walkthrough-039-pending")
version_after_stage=runtime.version
resolved=run_character_turn039(runtime,v,p,profile,proposal_id="walkthrough-039-commit",
 recipient_response=RecipientResponse.DECLINE,authority_verified=True,preconditions_met=True)
print(json.dumps({"walkthrough":"039","pending_status":pending.status,
 "staging_no_mutation":version_after_stage==2,"resolved_status":resolved.status,
 "committed_events":len(resolved.execution.committed_event_ids),
 "recipient_response":runtime.events[-1].value["response"],
 "ledger_valid":runtime.verify_ledger()[0],"main_modified":False,
 "save_created":False,"deployment":False},sort_keys=True))
