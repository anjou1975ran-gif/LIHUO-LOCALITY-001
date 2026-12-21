"""Clean-process no-SAVE Walkthrough 028: contradiction and intent are independent."""
import json

from deception_intent import (
    ContradictionStatus, IntentSignal, StatementIntentLedger,
)
from test_character_knowledge import make_world

runtime, knowledge = make_world()
source = runtime.events[0].event_id
player_obs = knowledge.observe(
    "player", source, "player-was-introduced", "host-introduces-player-to-room"
)
speaker_obs = knowledge.observe(
    "npc-host", source, "player-was-introduced", "host-introduces-player-to-room"
)
ledger = StatementIntentLedger(runtime, knowledge)
statement = ledger.record_statement(
    speaker_id="npc-host", statement_id="host-denies-introduction",
    proposition_id="player-was-introduced", asserted_value=False,
    wording="I did not introduce the guest.",
)
result = ledger.assess(
    assessor_id="player", assessment_id="host-denial-assessment",
    statement_id=statement.statement_id,
    contradiction_observation_ids=(player_obs.observation_id,),
    speaker_knowledge_observation_ids=(speaker_obs.observation_id,),
    intent_signal=IntentSignal.UNKNOWN,
    rationale="The speaker had prior knowledge, but intent is not established.",
    uncertainty_label="could be error, memory failure, misunderstanding, or deception",
)
assert result.contradiction_status is ContradictionStatus.CONTRADICTION_WITH_PRIOR_KNOWLEDGE
assert result.intent_verdict == "UNRESOLVED"
assert knowledge.world_ledger_unchanged()

print(json.dumps({
    "walkthrough": "028",
    "statement": statement.wording,
    "contradiction_status": result.contradiction_status.value,
    "speaker_had_prior_knowledge": True,
    "intent_signal": result.intent_signal.value,
    "intent_verdict": result.intent_verdict,
    "runtime_ledger_unchanged": knowledge.world_ledger_unchanged(),
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
