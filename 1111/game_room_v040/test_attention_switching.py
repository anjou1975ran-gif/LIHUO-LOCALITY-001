"""Walkthrough 012 tests: interruption, suspended focus, and recovery cost."""
import unittest

from attention_switching import (
    AttentionSwitchLedger, FocusError, FocusTask,
)


def task(task_id, description, tick=0, priority=0.5):
    return FocusTask(task_id, "player", description, priority, ("banquet",), tick)


class AttentionSwitchTests(unittest.TestCase):
    def test_interrupt_preserves_original_task_and_cause(self):
        ledger = AttentionSwitchLedger()
        original = task("negotiate", "Discuss the business proposal.")
        urgent = task("answer-phone", "Answer an urgent phone call.")
        ledger.start(original)
        transition = ledger.interrupt(
            "player", urgent, cause="urgent call from business partner",
            recovery_cost=3,
        )
        suspended = ledger.suspended_for("player")[0]
        self.assertEqual(suspended.task, original)
        self.assertEqual(suspended.interruption_task_id, "answer-phone")
        self.assertEqual(suspended.interruption_cause, "urgent call from business partner")
        self.assertEqual(transition.active_task_id, "answer-phone")

    def test_resume_requires_interruption_task_to_finish(self):
        ledger = AttentionSwitchLedger()
        ledger.start(task("main", "Main discussion"))
        ledger.interrupt("player", task("interrupt", "Urgent interruption"),
                         cause="urgent", recovery_cost=2)
        with self.assertRaisesRegex(FocusError, "ACTIVE_TASK_MUST_FINISH_BEFORE_RESUME"):
            ledger.resume("player")

    def test_resume_pays_recovery_cost_and_restores_context(self):
        ledger = AttentionSwitchLedger()
        original = task("main", "Main discussion")
        ledger.start(original)
        ledger.interrupt("player", task("interrupt", "Urgent interruption"),
                         cause="urgent", recovery_cost=4)
        ledger.complete("player")
        resumed = ledger.resume("player")
        self.assertEqual(ledger.active_for("player"), original)
        self.assertEqual(resumed.recovery_cost_paid, 4)
        self.assertEqual(resumed.action, "RESUME")

    def test_nested_interruptions_resume_in_lifo_order(self):
        ledger = AttentionSwitchLedger()
        ledger.start(task("main", "Main discussion"))
        ledger.interrupt("player", task("interrupt-a", "First interruption"),
                         cause="phone", recovery_cost=2)
        ledger.interrupt("player", task("interrupt-b", "Second interruption"),
                         cause="urgent guest", recovery_cost=3)
        ledger.complete("player")
        self.assertEqual(ledger.resume("player").active_task_id, "interrupt-a")
        ledger.complete("player")
        self.assertEqual(ledger.resume("player").active_task_id, "main")

    def test_no_active_task_cannot_be_interrupted(self):
        ledger = AttentionSwitchLedger()
        with self.assertRaisesRegex(FocusError, "NO_ACTIVE_TASK_TO_INTERRUPT"):
            ledger.interrupt("player", task("new", "New task"),
                             cause="event", recovery_cost=1)

    def test_cross_actor_interruption_is_rejected(self):
        ledger = AttentionSwitchLedger()
        ledger.start(task("main", "Main discussion"))
        foreign = FocusTask("foreign", "npc-host", "Host's interruption",
                            0.9, ("banquet",), 0)
        with self.assertRaisesRegex(FocusError, "CROSS_ACTOR_INTERRUPTION"):
            ledger.interrupt("player", foreign, cause="host", recovery_cost=1)

    def test_transition_history_records_context_switches(self):
        ledger = AttentionSwitchLedger()
        ledger.start(task("main", "Main discussion"))
        ledger.interrupt("player", task("interrupt", "Phone call"),
                         cause="urgent call", recovery_cost=2)
        ledger.complete("player")
        ledger.resume("player")
        actions = [item.action for item in ledger.transitions_for("player")]
        self.assertEqual(actions, ["START", "INTERRUPT", "COMPLETE", "RESUME"])

    def test_time_cannot_move_backward_and_resume_does_not_erase_history(self):
        ledger = AttentionSwitchLedger()
        ledger.start(task("main", "Main discussion"))
        ledger.advance_time("player", 5)
        ledger.interrupt("player", task("interrupt", "Phone call", tick=5),
                         cause="urgent call", recovery_cost=2)
        ledger.complete("player")
        ledger.resume("player")
        with self.assertRaisesRegex(FocusError, "FOCUS_TIME_INVALID_OR_BACKWARD"):
            ledger.advance_time("player", 4)
        self.assertEqual(ledger.suspended_for("player"), ())


if __name__ == "__main__":
    unittest.main()
