"""Clean-process no-SAVE Walkthrough 030: scoped confidence and disclosed conflict."""
import json

from relationship_obligations import (
    ConflictStatus, DisclosureStatus, RelationshipObligationLedger,
)
from test_character_knowledge import make_world

runtime, knowledge = make_world()
source = runtime.events[0].event_id
observation = knowledge.observe(
    "npc-host", source, "player-was-introduced",
    "host-introduces-player-to-room",
)
ledger = RelationshipObligationLedger(runtime, knowledge)
ledger.add_confidentiality_obligation(
    obligation_id="private-confidence", obligor_id="npc-host",
    beneficiary_id="npc-senior-guest",
    covered_information_ids=("player-was-introduced",),
    permitted_recipient_ids=("npc-companion",),
    basis="explicit confidence",
)
ledger.add_loyalty_commitment(
    commitment_id="limited-alliance", obligor_id="npc-host",
    beneficiary_id="npc-senior-guest",
    scope_labels=("business-negotiation",),
    basis="limited business alliance",
)
ledger.record_disclosure(
    disclosure_id="unauthorized-share", actor_id="npc-host",
    recipient_id="player", information_ids=("player-was-introduced",),
    knowledge_observation_ids=(observation.observation_id,),
)
disclosure = ledger.review_disclosure("unauthorized-share")
assert disclosure.status is DisclosureStatus.UNAUTHORIZED
ledger.declare_conflict(
    declaration_id="commission-conflict", actor_id="npc-host",
    decision_id="deal-001", interest_id="commission-001",
    affected_party_ids=("npc-senior-guest",), disclosed=True,
    description="Commission disclosed before decision.",
)
conflict = ledger.review_conflict("commission-conflict")
assert conflict.status is ConflictStatus.DISCLOSED_CONFLICT_REQUIRES_INDEPENDENT_REVIEW

print(json.dumps({
    "walkthrough": "030",
    "disclosure_status": disclosure.status.value,
    "breached_obligations": list(disclosure.breached_obligation_ids),
    "disclosure_intent": disclosure.intent_verdict,
    "conflict_status": conflict.status.value,
    "misconduct_verdict": conflict.misconduct_verdict,
    "independent_review_recommended": conflict.independent_review_recommended,
    "runtime_ledger_unchanged": knowledge.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
