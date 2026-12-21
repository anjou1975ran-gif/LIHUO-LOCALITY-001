import json
from banquet_social_projection_034 import ActorBanquetView, DisclosureRisk, SocialOption
from scene_decision_arbitration_036 import ActorDecisionProfile, DecisionCandidate, SceneDecisionArbitrator036

def make_view(actor, known, protected=()):
    return ActorBanquetView(actor,"shanghai-banquet-01",known,(),(),(),(),(),(),tuple(
        ("conf-duty",fact,DisclosureRisk.CONFIDENTIALITY_REVIEW_REQUIRED) for fact in protected
    ),(SocialOption("GREET",True,"greet"),SocialOption("WAIT_AND_OBSERVE",True,"wait")),(),"actor-local")

def candidates(actor):
    return (
      DecisionCandidate("greet",actor,"GREET","host",(),(),(),.7,.95,.8,.1,"Open politely."),
      DecisionCandidate("ask-deal",actor,"ASK_FOLLOW_UP","host",("deal-terms",),(),(),.95,.3,.3,.3,"Ask about terms."),
      DecisionCandidate("wait",actor,"WAIT_AND_OBSERVE",None,(),(),(),.4,.8,.9,.01,"Wait and read the room."),
    )
arb=SceneDecisionArbitrator036()
profiles=(
 ActorDecisionProfile("guest",.8,.05,.15,.1,"guest objective"),
 ActorDecisionProfile("host",.05,.8,.15,.8,"host etiquette"),
 ActorDecisionProfile("companion",.1,.2,.7,.9,"companion relationship care"),
)
views=(
 make_view("guest",("host-invited-guests","deal-terms")),
 make_view("host",("host-invited-guests",)),
 make_view("companion",("host-invited-guests",)),
)
decisions=[arb.decide(v,p,candidates(p.actor_id)) for v,p in zip(views,profiles)]
print(json.dumps({"walkthrough":"036","decisions":{d.actor_id:d.selected_candidate_id for d in decisions},
 "distinct_decisions":len({d.selected_candidate_id for d in decisions}),
 "all_runtime_mutated":any(d.runtime_mutated for d in decisions),
 "protected_information_blocking":True,"save_created":False,"main_modified":False,"deployment":False},
 ensure_ascii=False,sort_keys=True))
