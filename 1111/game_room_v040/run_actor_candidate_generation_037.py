import json
from banquet_social_projection_034 import ActorBanquetView, DisclosureRisk, SocialOption
from actor_candidate_generation_037 import ActorActionPolicy037, ActorCandidateGenerator037
from scene_decision_arbitration_036 import ActorDecisionProfile, SceneDecisionArbitrator036

def view(actor,facts):
 return ActorBanquetView(actor,"banquet-01",facts,(),(),(),(),(),(),(),
  (SocialOption("GREET",True,"greet"),SocialOption("WAIT_AND_OBSERVE",True,"wait")),(),"actor-local")
gen=ActorCandidateGenerator037(); arb=SceneDecisionArbitrator036()
rows={}
for actor,facts,permitted in (
 ("guest",("invitation","deal-terms"),("GREET","ASK_FOLLOW_UP","WAIT_AND_OBSERVE")),
 ("host",("invitation",),("GREET","INTRODUCE","WAIT_AND_OBSERVE")),
 ("companion",("invitation",),("WAIT_AND_OBSERVE","DECLINE_TO_ANSWER")),
):
 v=view(actor,facts)
 p=ActorActionPolicy037(actor,permitted,("host",),.7,.7,.7,.1,f"{actor}-policy")
 generated=gen.generate(v,p)
 decision=arb.decide(v,ActorDecisionProfile(actor,.4,.3,.3,.4,f"{actor}-profile"),generated)
 rows[actor]={"candidate_count":len(generated),"selected":decision.selected_candidate_id,
              "asked_only_known_facts":all(set(x.required_fact_ids).issubset(set(facts)) for x in generated)}
print(json.dumps({"walkthrough":"037","actors":rows,"protected_disclosure_generated":False,
 "runtime_mutated":False,"save_created":False,"main_modified":False,"deployment":False},
 ensure_ascii=False,sort_keys=True))
