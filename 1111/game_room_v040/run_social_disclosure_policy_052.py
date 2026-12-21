import json
from test_social_disclosure_policy_052 import SocialDisclosurePolicy052Tests
case=SocialDisclosurePolicy052Tests()
runtime,policy,context,items=case.setup_policy()
report=policy.evaluate(speaker_id="npc-host",recipient_id="player",context=context,
 items=items,grants=())
print(json.dumps({"walkthrough":"052","decisions":[{"item_id":x.item_id,"status":x.status,"reason":x.reason} for x in report.decisions],
 "permitted_text":list(report.permitted_text),"held_item_ids":list(report.held_item_ids),
 "denied_item_ids":list(report.denied_item_ids),"write_performed":report.write_performed,
 "world_ledger_valid":runtime.verify_ledger()[0],"save_created":False,
 "main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
