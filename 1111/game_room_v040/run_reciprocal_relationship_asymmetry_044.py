import json
from test_reciprocal_relationship_asymmetry_044 import setup_reciprocal
from reciprocal_relationship_asymmetry_044 import ReciprocalRelationshipFixture044
runtime,aftermath,guest_obs,host_obs=setup_reciprocal()
fixture=ReciprocalRelationshipFixture044(runtime,aftermath)
guest=fixture.assess(actor_id="player",counterpart_id="npc-host",revision_id="guest-rel",
 observation_id=guest_obs.observation_id,trust_delta=-.08,respect_delta=.04,
 confidence=.7,uncertainty="polite refusal; intent unclear",interpretation="Guest cautious, respectful.")
host=fixture.assess(actor_id="npc-host",counterpart_id="player",revision_id="host-rel",
 observation_id=host_obs.observation_id,trust_delta=.12,respect_delta=.1,
 confidence=.9,uncertainty="limited first impression",interpretation="Host appreciates guest.")
print(json.dumps({"walkthrough":"044","same_action_id":guest_obs.action_id==host_obs.action_id,
 "guest_trust":guest.trust,"host_trust":host.trust,
 "distinct_assessments":guest.interpretation!=host.interpretation,
 "actor_histories_isolated":len(fixture.own_history("player","npc-host"))==1 and
 len(fixture.own_history("npc-host","player"))==1,
 "runtime_ledger_valid":runtime.verify_ledger()[0],"save_created":False,
 "main_modified":False,"deployment":False},sort_keys=True))
