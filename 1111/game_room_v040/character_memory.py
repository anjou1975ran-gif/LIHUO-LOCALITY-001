"""Actor-owned memory lifecycle with deterministic decay and contextual retrieval.

This is an in-memory prototype. World Runtime events remain the immutable
source history; memory decay/forgetting changes only character recall state.
Contextual retrieval ranks actor-owned memories without exposing unrelated views.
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
    tags: tuple[str, ...] = ()
    importance: float = 0.5
    uncertainty_label: str = "unspecified"


@dataclass(frozen=True)
class MemoryRetrievalQuery:
    actor_id: str
    scene_id: str
    context_tags: tuple[str, ...]
    goal_tags: tuple[str, ...]
    max_results: int = 5
    minimum_score: float = 0.25


@dataclass(frozen=True)
class MemoryRetrievalResult:
    memory: MemoryEntry
    relevance_score: float
    context_match: float
    goal_match: float
    recall_strength: float
    matched_context_tags: tuple[str, ...]
    matched_goal_tags: tuple[str, ...]
    evidence_status: str
    uncertainty_label: str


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
        tags: tuple[str, ...] = (),
        importance: float = 0.5,
        uncertainty_label: str = "unspecified",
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
        if not (0.0 <= importance <= 1.0):
            raise MemoryError("IMPORTANCE_OUT_OF_RANGE")
        if any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            raise MemoryError("MEMORY_TAG_INVALID")
        if len(set(tag.strip().lower() for tag in tags)) != len(tags):
            raise MemoryError("DUPLICATE_MEMORY_TAG")
        if not uncertainty_label.strip():
            raise MemoryError("MEMORY_UNCERTAINTY_REQUIRED")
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
            tags=tuple(tag.strip().lower() for tag in tags),
            importance=importance,
            uncertainty_label=uncertainty_label,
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

    def retrieve(self, query: MemoryRetrievalQuery) -> tuple[MemoryRetrievalResult, ...]:
        """Rank only this actor's currently recallable memories for a scene/goal.

        Relevance is deterministic and transparent:
        40% context-tag coverage, 30% goal-tag coverage, 20% recall strength,
        and 10% scenario-supplied importance. A memory with no context or goal
        overlap is never returned, regardless of strength or importance.
        """
        actor_id = query.actor_id
        if actor_id not in self._runtime.state:
            raise MemoryError("CHARACTER_NOT_IN_WORLD")
        if not query.scene_id.strip():
            raise MemoryError("SCENE_ID_REQUIRED")
        if not query.context_tags and not query.goal_tags:
            raise MemoryError("RETRIEVAL_REQUIRES_CONTEXT_OR_GOAL")
        if query.max_results < 1 or query.max_results > 50:
            raise MemoryError("MAX_RESULTS_OUT_OF_RANGE")
        if not (0.0 <= query.minimum_score <= 1.0):
            raise MemoryError("MINIMUM_SCORE_OUT_OF_RANGE")

        context = {tag.strip().lower() for tag in query.context_tags if tag.strip()}
        goals = {tag.strip().lower() for tag in query.goal_tags if tag.strip()}
        if not context and not goals:
            raise MemoryError("RETRIEVAL_REQUIRES_CONTEXT_OR_GOAL")

        ranked: list[MemoryRetrievalResult] = []
        for (owner, memory_id), memory in self._entries.items():
            if owner != actor_id:
                continue
            recall = self.recall(actor_id, memory_id)
            if not recall.available:
                continue
            memory_tags = set(memory.tags)
            matched_context = tuple(sorted(context & memory_tags))
            matched_goals = tuple(sorted(goals & memory_tags))
            if not matched_context and not matched_goals:
                continue
            context_score = len(matched_context) / len(context) if context else 0.0
            goal_score = len(matched_goals) / len(goals) if goals else 0.0
            score = (
                0.40 * context_score
                + 0.30 * goal_score
                + 0.20 * recall.strength
                + 0.10 * memory.importance
            )
            if score < query.minimum_score:
                continue
            evidence_status = {
                MemoryKind.FACT: "KNOWN_FACT",
                MemoryKind.PERCEPTION: "SUBJECTIVE_PERCEPTION",
                MemoryKind.RUMOR: "UNVERIFIED_RUMOR",
            }[memory.kind]
            ranked.append(MemoryRetrievalResult(
                memory=memory,
                relevance_score=round(score, 6),
                context_match=round(context_score, 6),
                goal_match=round(goal_score, 6),
                recall_strength=round(recall.strength, 6),
                matched_context_tags=matched_context,
                matched_goal_tags=matched_goals,
                evidence_status=evidence_status,
                uncertainty_label=memory.uncertainty_label,
            ))
        ranked.sort(
            key=lambda item: (
                -item.relevance_score,
                -item.memory.importance,
                item.memory.encoded_tick,
                item.memory.memory_id,
            )
        )
        return tuple(ranked[:query.max_results])

    def history_for(self, actor_id: str, root_memory_id: str) -> tuple[MemoryEntry, ...]:
        ids = self._history.get((actor_id, root_memory_id), ())
        return tuple(self._entries[(actor_id, item)] for item in ids)

    def forget_history_for(self, actor_id: str) -> tuple[ForgetEvent, ...]:
        return tuple(
            event for (owner, _), event in self._forget_events.items()
            if owner == actor_id
        )
