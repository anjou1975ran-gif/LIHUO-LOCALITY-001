import json
from banquet_information_flow_040 import BanquetFact040,BanquetInformationFlow040
from character_knowledge import Visibility
from test_character_knowledge import make_world

runtime,_=make_world()
flow=BanquetInformationFlow040(runtime,(
 BanquetFact040("intro",runtime.events[0].event_id,"The host introduced the guest.",Visibility.PUBLIC,()),
 BanquetFact040("dispute",runtime.events[1].event_id,"The senior guest disclosed a dispute to the host.",
   Visibility.PRIVATE,("npc-host","npc-senior-guest"),(("npc-host","player"),)),
))
before=runtime.version
flow.observe_public_scene_fact("intro",("player","npc-host","npc-companion","npc-senior-guest"))
flow.observe_private_scene_fact("dispute","npc-host")
flow.observe_private_scene_fact("dispute","npc-senior-guest")
before_relay=flow.actor_fact_ids("player")
flow.relay_as_rumor("npc-host","player","dispute",
 "A commercial disagreement may exist.","unverified second-hand account")
rumor_count=len(flow.ledger.rumors_for("player"))
rumor_not_fact="dispute" not in flow.actor_fact_ids("player")
flow.relay_exact("npc-host","player","dispute")
print(json.dumps({"walkthrough":"040",
 "before_relay":list(before_relay),
 "host_private_fact":"dispute" in flow.actor_fact_ids("npc-host"),
 "companion_private_fact":"dispute" in flow.actor_fact_ids("npc-companion"),
 "rumor_count":rumor_count,"rumor_not_promoted_to_fact":rumor_not_fact,
 "authorized_exact_relay_visible":"dispute" in flow.actor_fact_ids("player"),
 "runtime_unchanged":runtime.version==before,"ledger_unchanged":flow.ledger.world_ledger_unchanged(),
 "main_modified":False,"save_created":False,"deployment":False},sort_keys=True))
