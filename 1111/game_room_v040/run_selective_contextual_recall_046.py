import json
from test_selective_contextual_recall_046 import setup_recall
from selective_contextual_recall_046 import SelectiveContextualRecall046
runtime,aftermath,memory,obs=setup_recall()
recall=SelectiveContextualRecall046(runtime,aftermath,memory)
items=recall.recall(actor_id="player",counterpart_id="npc-host",
 context_keywords=("business","introduction"),max_items=5)
print(json.dumps({"walkthrough":"046","recall_count":len(items),
 "source_ids":[x.source_id for x in items],
 "all_actor_owned":all(x.actor_id=="player" for x in items),
 "all_counterpart_scoped":all(x.counterpart_id=="npc-host" for x in items),
 "confidence_uncertainty_preserved":all(x.confidence is not None and bool(x.uncertainty_label) for x in items),
 "chronological": [x.recorded_at_world_version for x in items]==sorted(x.recorded_at_world_version for x in items),
 "runtime_ledger_valid":runtime.verify_ledger()[0],"save_created":False,
 "main_modified":False,"deployment":False},sort_keys=True))
