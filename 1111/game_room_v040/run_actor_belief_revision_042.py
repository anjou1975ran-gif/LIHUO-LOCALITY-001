import json
from banquet_rumor_chain_041 import BanquetRumorChain041,RumorSource041
from actor_belief_revision_042 import ActorBeliefRevisionLedger042,NoticeAssessment042
from test_character_knowledge import make_world

runtime,_=make_world()
chain=BanquetRumorChain041(runtime,RumorSource041(runtime.events[1].event_id,
 "dispute","Senior guest disclosed a dispute to host.",("npc-host","npc-senior-guest"),
 (("npc-host","player"),)))
chain.observe_source("npc-host")
rumor=chain.start_rumor("npc-host","player","Maybe a dispute exists.","unverified paraphrase")
notice=chain.correct_rumor("npc-host","player",rumor.rumor_id,
 "No active dispute exists.","Source holder corrected the paraphrase.")
ledger=ActorBeliefRevisionLedger042(runtime,chain.ledger)
pending=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,notice_id=notice.notice_id,
 revision_id="r1",assessment=NoticeAssessment042.SUSPEND_JUDGMENT,
 uncertainty_label="awaiting verification")
accepted=ledger.revise(actor_id="player",rumor_id=rumor.rumor_id,notice_id=notice.notice_id,
 revision_id="r2",assessment=NoticeAssessment042.ACCEPT_CORRECTION,
 uncertainty_label="source correction accepted",supersedes_revision_id=pending.revision_id)
print(json.dumps({"walkthrough":"042","revision_count":len(ledger.history("player",rumor.rumor_id)),
 "latest_assessment":accepted.assessment.value,
 "rumor_retained":len(chain.ledger.rumors_for("player"))==1,
 "verified_observations_unchanged":chain.ledger.view_for("player")[0]==(),
 "runtime_unchanged":runtime.version==2 and chain.ledger.world_ledger_unchanged(),
 "save_created":False,"main_modified":False,"deployment":False},sort_keys=True))
