"""Clean-process no-SAVE Walkthrough 025: three relays from one root are one lineage."""
import json

from character_knowledge import CharacterKnowledgeLedger, FactSourcePolicy, Visibility
from evidence_lineage import EvidenceLineageLedger
from test_character_knowledge import make_world

runtime, _ = make_world()
source = runtime.events[0].event_id
knowledge = CharacterKnowledgeLedger(runtime, (
    FactSourcePolicy(
        source, "player-was-introduced", "host-introduces-player-to-room",
        Visibility.PUBLIC,
        authorized_relays=(
            ("npc-host", "player"),
            ("npc-host", "npc-companion"),
            ("npc-host", "npc-senior-guest"),
            ("npc-companion", "player"),
            ("npc-senior-guest", "player"),
        ),
    ),
))
root = knowledge.observe(
    "npc-host", source, "player-was-introduced",
    "host-introduces-player-to-room",
)
direct = knowledge.relay(
    "npc-host", "player", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase", uncertainty_label="host interpretation",
)
companion = knowledge.relay(
    "npc-host", "npc-companion", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase", uncertainty_label="host interpretation",
)
senior = knowledge.relay(
    "npc-host", "npc-senior-guest", "player-was-introduced",
    "The host seems especially interested in the new guest.",
    transformation="paraphrase", uncertainty_label="host interpretation",
)
from_companion = knowledge.relay_rumor(
    "npc-companion", "player", companion.rumor_id, companion.transmitted_claim,
)
from_senior = knowledge.relay_rumor(
    "npc-senior-guest", "player", senior.rumor_id, senior.transmitted_claim,
)
lineage = EvidenceLineageLedger(runtime, knowledge)
rumors = (direct, from_companion, from_senior)
items = tuple(
    lineage.add_rumor(
        holder_id="player", rumor_id=rumor.rumor_id,
        claim_id="host-interest-claim",
        shared_interest_group_id="host-inner-circle",
    )
    for rumor in rumors
)
report = lineage.assess(
    actor_id="player", claim_id="host-interest-claim",
    evidence_ids=tuple(item.evidence_id for item in items),
)
assert report.evidence_count == 3
assert report.unique_root_observation_count == 1
assert report.independence_status.value == "DEPENDENT_ECHO"
assert report.truth_status == "UNRESOLVED"
assert knowledge.world_ledger_unchanged()

print(json.dumps({
    "walkthrough": "025",
    "reported_messages": report.evidence_count,
    "unique_root_observations": report.unique_root_observation_count,
    "unique_origin_sources": report.unique_origin_source_count,
    "independence_status": report.independence_status.value,
    "truth_status": report.truth_status,
    "root_observation_id": root.observation_id,
    "relay_paths": [list(path) for path in report.relay_paths],
    "runtime_ledger_unchanged": knowledge.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
