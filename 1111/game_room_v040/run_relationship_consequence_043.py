import json
from world_runtime import WorldRuntime
from social_action_aftermath import SocialActionAftermathLedger,ActionObservationPolicy
from social_actions import RecipientResponse,SocialActionKind,SocialActionProposal,resolve_and_commit
from relationship_consequence_043 import RelationshipConsequenceLedger043
from test_character_knowledge import make_world
runtime,_=make_world()
p=SocialActionProposal("toast-043-run","player","npc-host",SocialActionKind.TOAST,"A respectful toast.",True)
out=resolve_and_commit(runtime,p,RecipientResponse.DECLINE,expected_world_version=runtime.version,authority_verified=True)
aftermath=SocialActionAftermathLedger(runtime,tuple(ActionObservationPolicy(e,("player",)) for e in out.committed_event_ids))
obs=aftermath.observe(observer_id="player",event_id=out.committed_event_ids[1],
 observation_id="player-host-043",interpretation="Host declined politely.",confidence=.8,
 uncertainty_label="intent uncertain")
ledger=RelationshipConsequenceLedger043(runtime,aftermath)
row=ledger.revise(actor_id="player",counterpart_id="npc-host",revision_id="rel-1",
 basis_observation_id=obs.observation_id,familiarity_delta=.02,trust_delta=-.03,
 respect_delta=.01,confidence=.7,uncertainty_label="limited scene view",
 interpretation="Respect remains; trust slightly cautious.")
print(json.dumps({"walkthrough":"043","relationship_version":row.version_number,
 "actor_owned":row.actor_id=="player","trust":row.trust,"runtime_events":runtime.version,
 "runtime_ledger_valid":runtime.verify_ledger()[0],"save_created":False,
 "main_modified":False,"deployment":False},sort_keys=True))
