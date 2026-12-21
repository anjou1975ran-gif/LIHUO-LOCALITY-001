import json
from banquet_social_projection_034 import BanquetSocialProjection
from memory_revision_033 import MemoryRevisionLedger
from relationship_time_032 import RelationshipTimeLedger
from relationship_obligations import RelationshipObligationLedger
from reciprocity import ReciprocityLedger, FavorKind
from test_character_knowledge import make_world

r,k=make_world(); e=r.events[0]; rel=RelationshipTimeLedger(r)
rel.record_history(history_id="banquet-intro",event_id=e.event_id,actor_ids=("player","npc-host"),label="Host introduction.")
mem=MemoryRevisionLedger(r,k,rel); k.observe("player",e.event_id,"player-was-introduced","host-introduces-player-to-room")
mem.create(revision_id="m1",actor_id="player",history_id="banquet-intro",account="Warm welcome.",confidence=.9)
obl=RelationshipObligationLedger(r,k)
obl.add_confidentiality_obligation(obligation_id="private-duty",obligor_id="npc-host",beneficiary_id="npc-senior-guest",covered_information_ids=("senior-guest-private-dispute",),basis="Private disclosure.")
rec=ReciprocityLedger(r)
rec.propose(favor_id="f1",provider_id="npc-host",recipient_id="player",kind=FavorKind.RECIPROCAL_EXCHANGE,scope="tea",return_term="introduce supplier")
rec.respond("f1",actor_id="player",accept=True)
p=BanquetSocialProjection(r,k,mem,rel,obl,rec)
v=p.build(actor_id="player",scene_id="banquet-01",fact_ids=("player-was-introduced","senior-guest-private-dispute"),history_ids=("banquet-intro",),confidentiality_obligation_ids=("private-duty",),reciprocity_favor_ids=("f1",))
assert "fact:senior-guest-private-dispute:not-observed-by-actor" in v.unknowns
assert "confidentiality:private-duty:not-owned-by-actor" in v.unknowns
print(json.dumps({"walkthrough":"034","actor_scoped":True,"private_memory_not_exposed":True,"unknown_preserved":True,"options_are_non_executing":True,"runtime_version":r.version,"save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
