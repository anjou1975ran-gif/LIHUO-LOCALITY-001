"""Clean-process no-SAVE Walkthrough 012: attention switching and recovery."""
import json

from attention_switching import AttentionSwitchLedger, FocusTask

ledger = AttentionSwitchLedger()
main = FocusTask("main-negotiation", "player", "Discuss the business proposal.",
                 0.9, ("banquet", "business"), 0)
call = FocusTask("urgent-call", "player", "Answer urgent business call.",
                 1.0, ("phone", "business"), 0)
ledger.start(main)
interrupted = ledger.interrupt(
    "player", call, cause="business partner calls with urgent update",
    recovery_cost=3,
)
ledger.complete("player")
resumed = ledger.resume("player")

assert interrupted.active_task_id == "urgent-call"
assert resumed.active_task_id == "main-negotiation"
assert resumed.recovery_cost_paid == 3
assert ledger.suspended_for("player") == ()
assert ledger.transitions_for("player")[-1].action == "RESUME"

print(json.dumps({
    "walkthrough": "012",
    "active_after_recovery": ledger.active_for("player").task_id,
    "recovery_cost_paid": resumed.recovery_cost_paid,
    "transition_history": [item.action for item in ledger.transitions_for("player")],
    "suspended_stack_empty": len(ledger.suspended_for("player")) == 0,
    "save_created": False,
    "main_modified": False,
    "deployment": False,
}, ensure_ascii=False, sort_keys=True))
