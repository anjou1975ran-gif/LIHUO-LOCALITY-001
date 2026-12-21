import json
from banquet_rumor_chain_041 import BanquetRumorChain041,RumorSource041
from test_character_knowledge import make_world

runtime,_=make_world()
chain=BanquetRumorChain041(runtime,RumorSource041(
 runtime.events[1].event_id,"private-dispute",
 "Senior guest disclosed a business dispute to the host.",
 ("npc-host","npc-senior-guest"),(("npc-host","player"),("player","npc-companion"))))
chain.observe_source("npc-host")
first=chain.start_rumor("npc-host","player","There may be a commercial disagreement.","unverified paraphrase")
child=chain.forward_rumor("player","npc-companion",first.rumor_id)
notice=chain.correct_rumor("npc-host","player",first.rumor_id,
 "No active dispute exists.","The original remark was misunderstood.")
forwarded=chain.forward_notice("player","npc-companion",notice.notice_id,child.rumor_id)
print(json.dumps({"walkthrough":"041","rumor_hops":child.hop_count,
 "uncertainty_preserved":child.uncertainty_label==first.uncertainty_label,
 "rumor_not_fact":"private-dispute" not in {x.fact_id for x in chain.ledger.view_for("npc-companion")[0]},
 "correction_forwarded":forwarded.parent_notice_id==notice.notice_id,
 "original_rumor_retained":len(chain.ledger.rumors_for("player"))==1,
 "runtime_unchanged":runtime.version==2 and chain.ledger.world_ledger_unchanged(),
 "save_created":False,"main_modified":False,"deployment":False},sort_keys=True))
