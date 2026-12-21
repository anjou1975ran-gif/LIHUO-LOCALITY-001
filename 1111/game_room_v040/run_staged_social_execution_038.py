import json
from scene_decision_arbitration_036 import ActorDecision
from social_actions import RecipientResponse
from staged_social_execution_038 import stage_selected_decision038,resolve_staged_proposal038
from test_character_knowledge import make_world

runtime,_=make_world()
d=ActorDecision("player","banquet-01","greet:npc-host","GREET","npc-host",(),
 "Actor selected greeting.","profile",("invitation",),False,"proposal only")
before=runtime.version
pending=stage_selected_decision038(d,proposal_id="walkthrough-038",expected_world_version=before)
staged_version=runtime.version
declined=resolve_staged_proposal038(runtime,pending,RecipientResponse.DECLINE,
 authority_verified=True,preconditions_met=True)
decline_version=runtime.version
# A second independent world demonstrates HOLD path leaves seed state untouched.
held_runtime,_=make_world()
held_pending=stage_selected_decision038(d,proposal_id="walkthrough-038-hold",
 expected_world_version=held_runtime.version)
held=resolve_staged_proposal038(held_runtime,held_pending,RecipientResponse.ACCEPT,
 authority_verified=False,preconditions_met=True)
print(json.dumps({"walkthrough":"038","staging_mutated_runtime":staged_version!=before,
 "recipient_decline_committed":declined.status=="COMMITTED",
 "decline_events":len(declined.committed_event_ids),
 "decline_world_version":decline_version,
 "unauthorized_status":held.status,"unauthorized_world_version":held_runtime.version,
 "unauthorized_events":len(held.committed_event_ids),
 "ledger_valid":runtime.verify_ledger()[0],"save_created":False,
 "main_modified":False,"deployment":False},sort_keys=True))
