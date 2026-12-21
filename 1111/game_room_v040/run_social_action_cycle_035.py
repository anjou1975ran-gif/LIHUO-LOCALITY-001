import json
from social_action_cycle_035 import ObservationInput, execute_social_cycle
from social_actions import RecipientResponse, SocialActionKind, SocialActionProposal
from test_character_knowledge import make_world

r,_=make_world()
p=SocialActionProposal("banquet-toast-035","player","npc-host",SocialActionKind.TOAST,
                       "Offer a respectful toast to the host.",True,"Formal banquet opening.")
t,_=make_world()
from social_actions import resolve_and_commit
preview=resolve_and_commit(t,p,RecipientResponse.DECLINE,expected_world_version=t.version,authority_verified=True)
ids=preview.committed_event_ids
observers={eid:("player","npc-host","npc-senior-guest") for eid in ids}
inputs=(
 ObservationInput("player",ids[1],"player-sees-decline","The host may have declined politely.",.65,"distance and tone may be misread"),
 ObservationInput("npc-host",ids[1],"host-knows-response","I declined because I was receiving another guest.",.95,"self-report; motive context-specific"),
 ObservationInput("npc-senior-guest",ids[1],"senior-sees-decline","The host's refusal may signal a boundary.",.55,"observer inference"),
)
result=execute_social_cycle(r,p,RecipientResponse.DECLINE,expected_world_version=r.version,
 authority_verified=True,authorized_observers_by_event=observers,observations=inputs)
assert result.outcome.status=="COMMITTED" and len(result.outcome.committed_event_ids)==2
assert len(result.observations)==3 and r.verify_ledger()[0]
print(json.dumps({"walkthrough":"035","status":result.outcome.status,"response":"DECLINE",
 "events":list(result.outcome.committed_event_ids),"actor_owned_observations":3,
 "runtime_version":r.version,"ledger_valid":r.verify_ledger()[0],
 "save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
