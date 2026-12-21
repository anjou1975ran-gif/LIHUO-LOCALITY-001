"""Attention switching with explicit suspended-focus recovery.

A context switch preserves the prior task and records the cost of resuming it.
"""
from __future__ import annotations

from dataclasses import dataclass


class FocusError(ValueError):
    """Invalid focus transition."""


@dataclass(frozen=True)
class FocusTask:
    task_id: str
    actor_id: str
    description: str
    priority: float
    context: tuple[str, ...]
    started_tick: int


@dataclass(frozen=True)
class SuspendedFocus:
    task: FocusTask
    interruption_task_id: str
    interruption_cause: str
    suspended_tick: int
    recovery_cost: int


@dataclass(frozen=True)
class FocusTransition:
    actor_id: str
    action: str
    active_task_id: str | None
    suspended_task_ids: tuple[str, ...]
    recovery_cost_paid: int
    tick: int


class AttentionSwitchLedger:
    """Per-actor focus stack; interruption never silently discards task context."""

    def __init__(self):
        self._active: dict[str, FocusTask] = {}
        self._suspended: dict[str, list[SuspendedFocus]] = {}
        self._completed: dict[str, list[str]] = {}
        self._ticks: dict[str, int] = {}
        self._transitions: dict[str, list[FocusTransition]] = {}

    def advance_time(self, actor_id: str, tick: int) -> None:
        if not actor_id.strip():
            raise FocusError("ACTOR_ID_REQUIRED")
        current = self._ticks.get(actor_id, 0)
        if not isinstance(tick, int) or tick < current:
            raise FocusError("FOCUS_TIME_INVALID_OR_BACKWARD")
        self._ticks[actor_id] = tick

    def start(self, task: FocusTask) -> FocusTransition:
        if not task.actor_id.strip() or not task.task_id.strip() or not task.description.strip():
            raise FocusError("TASK_FIELDS_REQUIRED")
        if not (0.0 <= task.priority <= 1.0):
            raise FocusError("TASK_PRIORITY_OUT_OF_RANGE")
        if task.actor_id in self._active:
            raise FocusError("ACTIVE_TASK_ALREADY_EXISTS")
        if task.task_id in self._completed.get(task.actor_id, ()):
            raise FocusError("TASK_ALREADY_COMPLETED")
        if any(
            item.task.task_id == task.task_id
            for item in self._suspended.get(task.actor_id, ())
        ):
            raise FocusError("TASK_ALREADY_SUSPENDED")
        if task.started_tick > self._ticks.get(task.actor_id, 0):
            raise FocusError("TASK_STARTS_IN_FUTURE")
        self._active[task.actor_id] = task
        return self._record(task.actor_id, "START", 0)

    def interrupt(
        self,
        actor_id: str,
        interruption_task: FocusTask,
        *,
        cause: str,
        recovery_cost: int,
    ) -> FocusTransition:
        current = self._active.get(actor_id)
        if current is None:
            raise FocusError("NO_ACTIVE_TASK_TO_INTERRUPT")
        if interruption_task.actor_id != actor_id:
            raise FocusError("CROSS_ACTOR_INTERRUPTION")
        if interruption_task.task_id == current.task_id:
            raise FocusError("INTERRUPTION_TASK_MUST_DIFFER")
        if not cause.strip():
            raise FocusError("INTERRUPTION_CAUSE_REQUIRED")
        if not isinstance(recovery_cost, int) or recovery_cost < 0:
            raise FocusError("RECOVERY_COST_INVALID")
        if interruption_task.task_id in self._completed.get(actor_id, ()):
            raise FocusError("TASK_ALREADY_COMPLETED")
        if any(item.task.task_id == interruption_task.task_id
               for item in self._suspended.get(actor_id, ())):
            raise FocusError("TASK_ALREADY_SUSPENDED")
        self._suspended.setdefault(actor_id, []).append(SuspendedFocus(
            task=current,
            interruption_task_id=interruption_task.task_id,
            interruption_cause=cause,
            suspended_tick=self._ticks.get(actor_id, 0),
            recovery_cost=recovery_cost,
        ))
        self._active[actor_id] = interruption_task
        return self._record(actor_id, "INTERRUPT", 0)

    def complete(self, actor_id: str) -> FocusTransition:
        current = self._active.pop(actor_id, None)
        if current is None:
            raise FocusError("NO_ACTIVE_TASK_TO_COMPLETE")
        self._completed.setdefault(actor_id, []).append(current.task_id)
        return self._record(actor_id, "COMPLETE", 0)

    def resume(self, actor_id: str) -> FocusTransition:
        if actor_id in self._active:
            raise FocusError("ACTIVE_TASK_MUST_FINISH_BEFORE_RESUME")
        stack = self._suspended.get(actor_id, [])
        if not stack:
            raise FocusError("NO_SUSPENDED_TASK")
        suspended = stack.pop()
        self._active[actor_id] = suspended.task
        return self._record(actor_id, "RESUME", suspended.recovery_cost)

    def active_for(self, actor_id: str) -> FocusTask | None:
        return self._active.get(actor_id)

    def suspended_for(self, actor_id: str) -> tuple[SuspendedFocus, ...]:
        return tuple(self._suspended.get(actor_id, ()))

    def completed_for(self, actor_id: str) -> tuple[str, ...]:
        return tuple(self._completed.get(actor_id, ()))

    def transitions_for(self, actor_id: str) -> tuple[FocusTransition, ...]:
        return tuple(self._transitions.get(actor_id, ()))

    def _record(self, actor_id: str, action: str, cost: int) -> FocusTransition:
        transition = FocusTransition(
            actor_id=actor_id,
            action=action,
            active_task_id=(
                self._active[actor_id].task_id if actor_id in self._active else None
            ),
            suspended_task_ids=tuple(
                item.task.task_id for item in self._suspended.get(actor_id, ())
            ),
            recovery_cost_paid=cost,
            tick=self._ticks.get(actor_id, 0),
        )
        self._transitions.setdefault(actor_id, []).append(transition)
        return transition
