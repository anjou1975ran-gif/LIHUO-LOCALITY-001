"""Actor-owned memory lifecycle with deterministic retrieval decay.

This is an in-memory prototype. World Runtime events remain the immutable
source history; memory decay/forgetting changes only character recall state.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from math import pow

from character_knowledge import CharacterKnowledgeLedger, KnowledgeError
from perception_ledger import PerceptionLedger


class MemoryError(ValueError):
    """Memory operation violates ownership, time, or provenance rules."""


class MemoryKind(str, Enum):
    FACT = "fact"
    PERCEPTION = "perception"
    RUMOR = "rumor"


@dataclass(frozen=True)
class MemoryEntry:
    memory_id: str
    actor_id: str
    kind: MemoryKind
    source_ref: str
    summary: str
    encoded_tick: int
    initial_strength: float
    decay_per_tick: float
    recall_threshold: float
    supersedes_memory_id: str | None = None
    correction_reason: str = ""


@dataclass(frozen=True)
class ForgetEvent:
    actor_id: str
    memory_id: str
    tick: int
    reason: str


@dataclass(frozen=True)
class RecallResult:
    memory: MemoryEntry
    current_tick: int
    strength: float
    available: bool
    status: str


class CharacterMemoryLedger:
    """Append-only memory records with computed decay and explicit forgetting."""

    def __init__(
        self,
        knowledge: CharacterKnowledgeLedger,
        perceptions: PerceptionLedger,
    ):
        self._knowledge = knowledge
        self._perceptions = perceptions
        self._runtime = knowledge._runtime
        self._entries: dict[tuple[str, str], MemoryEntry] = {}
        self._forget_events: dict[tuple[str, str], ForgetEvent] = {}
        self._superseded: set[tuple[str, str]] = set()
        self._ticks: dict[str, int] = {}
        self._history: dict[tuple[str, str], list[str]] = {}
        self._root_by_memory: dict[tuple[str, str], str] = {}

    def _validate_source(self, actor_id: str, kind: MemoryKind, source_ref: str) -> None:
        if actor_id not in self._runtime.state:
            raise MemoryError("CHARACTER_NOT_IN_WORLD")
        if kind is MemoryKind.FACT:
            known = {item.fact_id for item in self._knowledge.view_for(actor_id)[0]}
            if source_ref not in known:
                raise MemoryError("FACT_NOT_KNOWN_BY_ACTOR")
        elif kind is MemoryKind.PERCEPTION:
            known = {item.perception_id for item in self._perceptions.perceptions_for(actor_id)}
            if source_ref not in known:
                raise MemoryError("PERCEPTION_NOT_OWNED_BY_ACTOR")
        elif kind is MemoryKind.RUMOR:
            known = {item.rumor_id for item in self._knowledge.rumors_for(actor_id)}
            if source_ref not in known:
                raise MemoryError("RUMOR_NOT_RECEIVED_BY_ACTOR")

    def advance_time(self, actor_id: str, tick: int) -> None:
        if actor_id not in self._runtime.state:
            raise MemoryError("CHARACTER_NOT_IN_WORLD")
        if not isinstance(tick, int) or tick < 0:
            raise MemoryError("TICK_MUST_BE_NONNEGATIVE_INTEGER")
        current = self._ticks.get(actor_id, 0)
        if tick < current:
            raise MemoryError("MEMORY_TIME_CANNOT_MOVE_BACKWARD")
        self._ticks[actor_id] = tick

    def encode(
        self,
        actor_id: str,
        memory_id: str,
        kind: MemoryKind,
        source_ref: str,
        summary: str,
        *,
        initial_strength: float = 1.0,
        decay_per_tick: float = 0.95,
        recall_threshold: float = 0.2,
        supersedes_memory_id: str | None = None,
        correction_reason: str = "",
    ) -> MemoryEntry:
        if not memory_id.strip() or not summary.strip():
            raise MemoryError("MEMORY_ID_AND_SUMMARY_REQUIRED")
        if not isinstance(kind, MemoryKind):
            raise MemoryError("MEMORY_KIND_ENUM_REQUIRED")
        if not (0.0 < initial_strength <= 1.0):
            raise MemoryError("INITIAL_STRENGTH_OUT_OF_RANGE")
        if not (0.0 < decay_per_tick <= 1.0):
            raise MemoryError("DECAY_RATE_OUT_OF_RANGE")
        if not (0.0 <= recall_threshold <= 1.0):
            raise MemoryError("RECALL_THRESHOLD_OUT_OF_RANGE")
        key = (actor_id, memory_id)
        if key in self._entries:
            raise MemoryError("MEMORY_ID_ALREADY_EXISTS")
        self._validate_source(actor_id, kind, source_ref)
        if supersedes_memory_id is not None:
            old_key = (actor_id, supersedes_memory_id)
            if old_key not in self._entries:
                raise MemoryError("SUPERSEDED_MEMORY_NOT_FOUND")
            if old_key in self._superseded:
                raise MemoryError("CANNOT_SUPERSEDE_NONCURRENT_MEMORY")
            if not correction_reason.strip():
                raise MemoryError("CORRECTION_REASON_REQUIRED")
            self._superseded.add(old_key)
        entry = MemoryEntry(
            memory_id=memory_id, actor_id=actor_id, kind=kind,
            source_ref=source_ref, summary=summary,
            encoded_tick=self._ticks.get(actor_id, 0),
            initial_strength=initial_strength,
            decay_per_tick=decay_per_tick,
            recall_threshold=recall_threshold,
            supersedes_memory_id=supersedes_memory_id,
            correction_reason=correction_reason,
        )
        self._entries[key] = entry
        root = (
            self._root_by_memory[(actor_id, supersedes_memory_id)]
            if supersedes_memory_id is not None else memory_id
        )
        self._root_by_memory[key] = root
        self._history.setdefault((actor_id, root), []).append(memory_id)
        return entry

    def explicitly_forget(self, actor_id: str, memory_id: str, reason: str) -> ForgetEvent:
        key = (actor_id, memory_id)
        if key not in self._entries:
            raise MemoryError("MEMORY_NOT_FOUND_FOR_ACTOR")
        if not reason.strip():
            raise MemoryError("FORGET_REASON_REQUIRED")
        if key in self._forget_events:
            raise MemoryError("MEMORY_ALREADY_FORGOTTEN")
        event = ForgetEvent(actor_id, memory_id, self._ticks.get(actor_id, 0), reason)
        self._forget_events[key] = event
        return event

    def recall(self, actor_id: str, memory_id: str) -> RecallResult:
        key = (actor_id, memory_id)
        memory = self._entries.get(key)
        if memory is None:
            raise MemoryError("MEMORY_NOT_FOUND_FOR_ACTOR")
        tick = self._ticks.get(actor_id, 0)
        elapsed = max(0, tick - memory.encoded_tick)
        strength = memory.initial_strength * pow(memory.decay_per_tick, elapsed)
        if key in self._forget_events:
            return RecallResult(memory, tick, strength, False, "EXPLICITLY_FORGOTTEN")
        if key in self._superseded:
            return RecallResult(memory, tick, strength, False, "SUPERSEDED")
        available = strength >= memory.recall_threshold
        return RecallResult(
            memory, tick, strength, available,
            "AVAILABLE" if available else "DECAYED_BELOW_THRESHOLD",
        )

    def history_for(self, actor_id: str, root_memory_id: str) -> tuple[MemoryEntry, ...]:
        ids = self._history.get((actor_id, root_memory_id), ())
        return tuple(self._entries[(actor_id, item)] for item in ids)

    def forget_history_for(self, actor_id: str) -> tuple[ForgetEvent, ...]:
        return tuple(
            event for (owner, _), event in self._forget_events.items()
            if owner == actor_id
        )
