import json
from test_proposition_extraction_boundary_049 import PropositionExtractionBoundary049Tests
from proposition_extraction_boundary_049 import ExtractionCandidate049
case=PropositionExtractionBoundary049Tests()
runtime,packet,auditor,positions,obs,boundary=case.setup_boundary()
utterance="你當時婉拒了敬酒。"
item=ExtractionCandidate049("demo",utterance,0,len(utterance),
 "host_response_to_toast","declined",.95)
batch=boundary.review(actor_id="player",counterpart_id="npc-host",
 utterance=utterance,candidates=(item,))
report=boundary.audit_ready(batch=batch,packet=packet,evidence_positions=positions)
print(json.dumps({"walkthrough":"049","extraction_status":batch.reviews[0].status,
 "audit_status":report.results[0].status,
 "source_span_verified":batch.reviews[0].source_span==(0,len(utterance)),
 "write_performed":batch.write_performed,"world_ledger_valid":runtime.verify_ledger()[0],
 "save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
