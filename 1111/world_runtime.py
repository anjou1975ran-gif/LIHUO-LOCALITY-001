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
        self,
        world_id: str,
        initial_state: Mapping[str, Mapping[str, Any]] | None = None,
        *,
        ledger_store: Any | None = None,
    ):
        if not world_id.strip():
            raise ValueError("world_id is required")
        self.world_id = world_id
        self._initial_state = {
            entity: dict(attrs) for entity, attrs in (initial_state or {}).items()
        }
        self._events: list[WorldEvent] = []
        self._idempotency: dict[str, str] = {}
        self._transactions: dict[str, tuple[str, ...]] = {}
        self._ledger_store = ledger_store
        if self._ledger_store is not None:
            initialized = self._ledger_store.initialize_world(
                self.world_id, self._initial_state
            )
            if initialized.status.value not in ("APPENDED", "IDEMPOTENT_REPLAY"):
                raise RuntimeError(
                    "DURABLE_WORLD_INITIALIZATION_FAILED:"
                    + ",".join(initialized.reasons)
                )
            self._restore_from_durable_store()

    @property
    def version(self) -> int:
        return len(self._events)

    @property
    def events(self) -> tuple[WorldEvent, ...]:
        return tuple(self._events)

    @property
    def state(self) -> dict[str, dict[str, Any]]:
        return self.replay()

    @property
    def state_hash(self) -> str:
        return _digest(self.replay())

    def replay(self, through_version: int | None = None) -> dict[str, dict[str, Any]]:
        limit = self.version if through_version is None else through_version
        if limit < 0 or limit > self.version:
            raise ValueError("invalid replay version")
        projection = {entity: dict(attrs) for entity, attrs in self._initial_state.items()}
        for event in self._events[:limit]:
            projection.setdefault(event.entity_id, {})[event.attribute] = event.value
        return projection

    def _restore_from_durable_store(self) -> None:
        """Verify and restore event, projection and idempotency indexes on startup."""
        ok, _projection, errors = self._ledger_store.verify_and_replay(self.world_id)
        if not ok:
            raise RuntimeError("DURABLE_LEDGER_VERIFICATION_FAILED:" + ",".join(errors))
        ledger = self._ledger_store.load_ledger(self.world_id)
        if ledger is None:
            raise RuntimeError("DURABLE_LEDGER_NOT_FOUND")
        self._events = [WorldEvent(**event) for event in ledger["events"]]
        event_ids_by_transaction: dict[str, list[str]] = {}
        for event in self._events:
            event_ids_by_transaction.setdefault(event.transaction_id, []).append(event.event_id)
        for item in ledger["idempotency"]:
            transaction_id = item["transaction_id"]
            event_ids = tuple(item["event_ids"])
            actual_ids = tuple(event_ids_by_transaction.get(transaction_id, ()))
            if actual_ids != event_ids:
                raise RuntimeError(
                    "DURABLE_IDEMPOTENCY_INDEX_MISMATCH:" + transaction_id
                )
            self._idempotency[item["key"]] = transaction_id
            self._transactions[transaction_id] = event_ids
        if set(event_ids_by_transaction) != set(self._transactions):
            raise RuntimeError("DURABLE_TRANSACTION_INDEX_INCOMPLETE")

    def commit(self, tx: WorldTransaction) -> CommitResult:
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

        # Durable append is the commit point. Never publish memory state first.
        if self._ledger_store is not None:
            try:
                durable = self._ledger_store.append_batch(
                    self.world_id, tx.expected_version, tx.transaction_id,
                    tx.idempotency_key, tuple(pending),
                )
            except Exception as exc:
                return self._result(
                    CommitStatus.HOLD,
                    ("DURABLE_APPEND_FAILED:" + type(exc).__name__,),
                )
            if durable.status.value == "IDEMPOTENT_REPLAY":
                try:
                    self._restore_from_durable_store()
                except Exception as exc:
                    return self._result(
                        CommitStatus.HOLD,
                        ("DURABLE_REPLAY_RECOVERY_FAILED:" + type(exc).__name__,),
                    )
                if self._idempotency.get(tx.idempotency_key) == tx.transaction_id:
                    return self._result(
                        CommitStatus.IDEMPOTENT_REPLAY,
                        ("ALREADY_COMMITTED_DURABLY",),
                        self._transactions.get(tx.transaction_id, ()),
                    )
                return self._result(
                    CommitStatus.REJECTED, ("DURABLE_IDEMPOTENCY_CONFLICT",)
                )
            if durable.status.value != "APPENDED":
                mapped = (
                    CommitStatus.HOLD if durable.status.value == "HOLD"
                    else CommitStatus.REJECTED
                )
                return self._result(
                    mapped, durable.reasons or ("DURABLE_APPEND_NOT_CONFIRMED",)
                )

        # Publish only after durable append has succeeded.
        self._events.extend(pending)
        event_ids = tuple(e.event_id for e in pending)
        self._idempotency[tx.idempotency_key] = tx.transaction_id
        self._transactions[tx.transaction_id] = event_ids
        return self._result(CommitStatus.COMMITTED, (), event_ids)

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
