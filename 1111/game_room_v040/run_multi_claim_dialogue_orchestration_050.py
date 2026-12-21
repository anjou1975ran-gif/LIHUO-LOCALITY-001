import json
from test_multi_claim_dialogue_orchestration_050 import MultiClaimDialogueOrchestration050Tests
from proposition_extraction_boundary_049 import ExtractionCandidate049
case=MultiClaimDialogueOrchestration050Tests()
runtime,packet,auditor,positions,obs,orch=case.setup_orchestrator()
u="你婉拒敬酒，可能答應介紹朋友。"; a="你婉拒敬酒"; b="可能答應介紹朋友"
result=orch.process(actor_id="player",counterpart_id="npc-host",utterance=u,
 candidates=(
  ExtractionCandidate049("a",a,0,len(a),"host_response_to_toast","declined",.95),
  ExtractionCandidate049("b",b,u.index(b),u.index(b)+len(b),"business_introduction","promised",.99,True,"MODALITY_AMBIGUOUS"),
 ),packet=packet,evidence_positions=positions)
print(json.dumps({"walkthrough":"050","statuses":[x.status for x in result.clauses],
 "accepted_response":result.accepted_response,"held_clauses":list(result.held_clauses),
 "accepted_source_ids":[list(x.accepted_source_ids) for x in result.clauses],
 "original_utterance_preserved":result.original_utterance==u,
 "write_performed":result.write_performed,"world_ledger_valid":runtime.verify_ledger()[0],
 "save_created":False,"main_modified":False,"deployment":False},ensure_ascii=False,sort_keys=True))
