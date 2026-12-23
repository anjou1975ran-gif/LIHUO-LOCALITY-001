"""Append-only transactional World Runtime prototype.

A successful transaction is the only way this module changes world state.
Events are immutable, hash-chained and replayable. This in-memory reference
implementation is NOT a durable database or a deployed multiplayer runtime.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import json
from typing import Any, Iterable, Mapping
from threading import RLock
from contextlib import contextmanager


class CommitStatus(str, Enum):
    COMMITTED = "COMMITTED"
    HOLD = "HOLD"
    REJECTED = "REJECTED"
    IDEMPOTENT_REPLAY = "IDEMPOTENT_REPLAY"


@dataclass(frozen=True)
class WorldEvent:
    event_id: str
    transaction_id: str
    sequence: int
    world_id: str
    actor_id: str
    event_type: str
    entity_id: str
    attribute: str
    value: Any
    previous_hash: str
    event_hash: str


@dataclass(frozen=True)
class WorldTransaction:
    transaction_id: str
    idempotency_key: str
    world_id: str
    actor_id: str
    expected_version: int
    operations: tuple[Mapping[str, Any], ...]
    authority_verified: bool
    preconditions_met: bool


@dataclass(frozen=True)
class CommitResult:
    status: CommitStatus
    world_version: int
    committed_event_ids: tuple[str, ...]
    reasons: tuple[str, ...]
    state_hash: str


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


class WorldRuntime:
    """Deterministic state projection over an append-only event ledger."""

    def __init__(
        self, world_id: str,
        initial_state: Mapping[str, Mapping[str, Any]] | None = None,
        *, invariants: Iterable[Any] = (),
    ):
        if not world_id.strip():
            raise ValueError("world_id is required")
        self._lock = RLock()
        self.world_id = world_id
        self._initial_state = {
            entity: dict(attrs) for entity, attrs in (initial_state or {}).items()
        }
        self._events: list[WorldEvent] = []
        self._idempotency: dict[str, str] = {}
        self._transactions: dict[str, tuple[str, ...]] = {}
        self._invariants = tuple(invariants)

    @property
    def version(self) -> int:
        with self._lock:
            return len(self._events)

    @property
    def events(self) -> tuple[WorldEvent, ...]:
        with self._lock:
            return tuple(self._events)

    @property
    def state(self) -> dict[str, dict[str, Any]]:
        with self._lock:
            return self.replay()

    @property
    def state_hash(self) -> str:
        with self._lock:
            return _digest(self.replay())

    def replay(self, through_version: int | None = None) -> dict[str, dict[str, Any]]:
        with self._lock:
            limit = self.version if through_version is None else through_version
            if limit < 0 or limit > self.version:
                raise ValueError("invalid replay version")
            projection = {entity: dict(attrs) for entity, attrs in self._initial_state.items()}
            for event in self._events[:limit]:
                projection.setdefault(event.entity_id, {})[event.attribute] = event.value
            return projection

    def commit(self, tx: WorldTransaction) -> CommitResult:
        with self._lock:
            return self._commit_unlocked(tx)

    def _commit_unlocked(self, tx: WorldTransaction) -> CommitResult:
        if tx.world_id != self.world_id:
            return self._result(CommitStatus.REJECTED, ("WORLD_ID_MISMATCH",))
        if not tx.transaction_id.strip() or not tx.idempotency_key.strip():
            return self._result(CommitStatus.REJECTED, ("TRANSACTION_ID_REQUIRED",))
        if tx.idempotency_key in self._idempotency:
            prior_tx = self._idempotency[tx.idempotency_key]
            if prior_tx == tx.transaction_id:
                return self._result(
                    CommitStatus.IDEMPOTENT_REPLAY,
                    ("ALREADY_COMMITTED_NO_DUPLICATE",),
                    self._transactions.get(tx.transaction_id, ()),
                )
            return self._result(CommitStatus.REJECTED, ("IDEMPOTENCY_KEY_COLLISION",))
        if tx.transaction_id in self._transactions:
            return self._result(CommitStatus.REJECTED, ("TRANSACTION_ID_COLLISION",))
        if tx.expected_version != self.version:
            return self._result(CommitStatus.HOLD, ("WORLD_VERSION_CONFLICT",))
        if not tx.actor_id.strip():
            return self._result(CommitStatus.REJECTED, ("ACTOR_ID_REQUIRED",))
        if not tx.authority_verified:
            return self._result(CommitStatus.HOLD, ("AUTHORITY_NOT_VERIFIED",))
        if not tx.preconditions_met:
            return self._result(CommitStatus.HOLD, ("PRECONDITIONS_NOT_MET",))
        if not tx.operations:
            return self._result(CommitStatus.REJECTED, ("EMPTY_TRANSACTION",))

        # Validate the whole batch before appending any event.
        seen: set[tuple[str, str]] = set()
        for op in tx.operations:
            entity = op.get("entity_id")
            attribute = op.get("attribute")
            if not isinstance(entity, str) or not entity.strip():
                return self._result(CommitStatus.REJECTED, ("ENTITY_ID_REQUIRED",))
            if not isinstance(attribute, str) or not attribute.strip():
                return self._result(CommitStatus.REJECTED, ("ATTRIBUTE_REQUIRED",))
            key = (entity, attribute)
            if key in seen:
                return self._result(CommitStatus.REJECTED, ("DUPLICATE_ATTRIBUTE_IN_TRANSACTION",))
            seen.add(key)
            try:
                _canonical(op.get("value"))
            except (TypeError, ValueError):
                return self._result(CommitStatus.REJECTED, ("VALUE_NOT_JSON_SERIALIZABLE",))

        if self._invariants:
            current_state = self.replay()
            proposed_state = {
                entity: dict(attrs) for entity, attrs in current_state.items()
            }
            for op in tx.operations:
                proposed_state.setdefault(op["entity_id"], {})[op["attribute"]] = op.get("value")
            for invariant in self._invariants:
                try:
                    valid, reasons = invariant.validate(current_state, proposed_state, tx)
                except Exception as exc:
                    return self._result(
                        CommitStatus.REJECTED,
                        ("INVARIANT_EVALUATION_ERROR", type(exc).__name__),
                    )
                if not isinstance(valid, bool) or not isinstance(reasons, tuple):
                    return self._result(
                        CommitStatus.REJECTED, ("INVARIANT_RESULT_INVALID",)
                    )
                if not valid:
                    return self._result(
                        CommitStatus.REJECTED,
                        reasons or ("WORLD_INVARIANT_VIOLATION",),
                    )

        previous_hash = self._events[-1].event_hash if self._events else _digest({
            "world_id": self.world_id, "initial_state": self._initial_state
        })
        pending: list[WorldEvent] = []
        for offset, op in enumerate(tx.operations, start=1):
            sequence = self.version + offset
            body = {
                "event_id": f"{tx.transaction_id}:{offset}",
                "transaction_id": tx.transaction_id,
                "sequence": sequence,
                "world_id": self.world_id,
                "actor_id": tx.actor_id,
                "event_type": str(op.get("event_type", "STATE_CHANGED")),
                "entity_id": op["entity_id"],
                "attribute": op["attribute"],
                "value": op.get("value"),
                "previous_hash": previous_hash,
            }
            event_hash = _digest(body)
            event = WorldEvent(**body, event_hash=event_hash)
            pending.append(event)
            previous_hash = event_hash

        # Atomic visibility: publish only after every event has been constructed.
        self._events.extend(pending)
        event_ids = tuple(e.event_id for e in pending)
        self._idempotency[tx.idempotency_key] = tx.transaction_id
        self._transactions[tx.transaction_id] = event_ids
        return self._result(CommitStatus.COMMITTED, (), event_ids)

    @contextmanager
    def emission_guard(self, expected_version: int, expected_state_hash: str):
        """Hold the world commit lock while a prepared dialogue is finally emitted."""
        with self._lock:
            valid = (
                self.version == expected_version
                and self.state_hash == expected_state_hash
            )
            yield valid

    def verify_ledger(self) -> tuple[bool, tuple[str, ...]]:
        errors: list[str] = []
        previous_hash = _digest({
            "world_id": self.world_id, "initial_state": self._initial_state
        })
        for expected_sequence, event in enumerate(self._events, start=1):
            body = asdict(event)
            recorded_hash = body.pop("event_hash")
            if event.sequence != expected_sequence:
                errors.append(f"SEQUENCE_GAP:{event.event_id}")
            if event.previous_hash != previous_hash:
                errors.append(f"PREVIOUS_HASH_MISMATCH:{event.event_id}")
            if _digest(body) != recorded_hash:
                errors.append(f"EVENT_HASH_MISMATCH:{event.event_id}")
            previous_hash = recorded_hash
        return not errors, tuple(errors)

    def _result(
        self,
        status: CommitStatus,
        reasons: tuple[str, ...],
        event_ids: tuple[str, ...] = (),
    ) -> CommitResult:
        return CommitResult(status, self.version, event_ids, reasons, self.state_hash)
