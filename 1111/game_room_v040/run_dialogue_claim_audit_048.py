import json
from test_dialogue_claim_audit_048 import DialogueClaimAuditor048Tests
from dialogue_claim_audit_048 import ProposedDialogueClaim048
case=DialogueClaimAuditor048Tests()
runtime,packet,auditor,positions,obs=case.setup_audit()
report=auditor.audit(packet=packet,proposed_claims=(
 ProposedDialogueClaim048("supported","主人談過商業介紹。","business_introduction","discussed"),
 ProposedDialogueClaim048("unsupported","主人答應安排婚事。","marriage_arrangement","promised"),
),evidence_positions=positions)
print(json.dumps({"walkthrough":"048","statuses":[x.status for x in report.results],
 "accepted_source_ids":[list(x.accepted_source_ids) for x in report.results],
 "unsupported_has_clarification":bool(report.results[1].clarification_prompt),
 "world_ledger_valid":runtime.verify_ledger()[0],"read_only":report.read_only,
 "save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
