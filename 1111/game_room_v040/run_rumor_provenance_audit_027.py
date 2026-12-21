"""Clean-process no-SAVE Walkthrough 027: audit valid and incomplete rumor ancestry."""
import json

from rumor_provenance_audit import RumorProvenanceAuditor, ProvenanceStatus
from test_information_relay import relay_fixture, PUBLIC

runtime, knowledge = relay_fixture()
source = runtime.events[0].event_id
root = knowledge.observe("npc-host", source, "player-was-introduced", PUBLIC)
first = knowledge.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase",
    uncertainty_label="host interpretation; unverified",
)
second = knowledge.relay_rumor(
    "npc-companion", "player", first.rumor_id, first.transmitted_claim,
)
auditor = RumorProvenanceAuditor(runtime, knowledge)
valid = auditor.audit("player", second.rumor_id)
assert valid.status is ProvenanceStatus.VERIFIED
assert valid.root_observation_id == root.observation_id

# A second record with missing ancestry is retained as UNKNOWN, not repaired.
from dataclasses import replace
held = knowledge._rumors["player"]
idx = next(i for i, item in enumerate(held) if item.rumor_id == second.rumor_id)
held[idx] = replace(second, parent_observation_id="missing-root")
unknown = auditor.audit("player", second.rumor_id)
assert unknown.status is ProvenanceStatus.UNKNOWN

print(json.dumps({
    "walkthrough": "027",
    "valid_chain_status": valid.status.value,
    "valid_chain": list(valid.relay_chain),
    "missing_root_status": unknown.status.value,
    "missing_root_reason": list(unknown.reasons),
    "no_automatic_repair": True,
    "runtime_ledger_unchanged": knowledge.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
