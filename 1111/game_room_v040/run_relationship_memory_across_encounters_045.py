import json
from test_relationship_memory_across_encounters_045 import setup_two_encounters
from relationship_memory_across_encounters_045 import RelationshipMemoryAcrossEncounters045
runtime,aftermath,first,second=setup_two_encounters()
memory=RelationshipMemoryAcrossEncounters045(runtime,aftermath)
one=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",revision_id="guest-r1",
 observation_id=first[0].observation_id,trust_delta=-.08,respect_delta=.04,
 uncertainty_label="first encounter, cautious",interpretation="Guest cautious after refusal.")
two=memory.assess_encounter(actor_id="player",counterpart_id="npc-host",revision_id="guest-r2",
 observation_id=second[0].observation_id,trust_delta=.12,respect_delta=.02,
 uncertainty_label="second encounter, improved response",interpretation="Guest becomes more trusting.")
host=memory.assess_encounter(actor_id="npc-host",counterpart_id="player",revision_id="host-r1",
 observation_id=first[1].observation_id,trust_delta=.15,
 uncertainty_label="host's own view",interpretation="Host appreciates guest.")
print(json.dumps({"walkthrough":"045","guest_trust_first":one.trust,
 "guest_trust_second":two.trust,"guest_history_versions":len(memory.own_history("player","npc-host")),
 "host_trust":host.trust,"actor_histories_separate":memory.own_history("player","npc-host")[0].actor_id=="player" and memory.own_history("npc-host","player")[0].actor_id=="npc-host",
 "runtime_ledger_valid":runtime.verify_ledger()[0],"save_created":False,
 "main_modified":False,"deployment":False},sort_keys=True))
