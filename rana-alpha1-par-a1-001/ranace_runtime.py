"""RANACE ALPHA-1 minimal bounded local runtime.

This build is intentionally TEST_FIXTURE_ONLY. It has no live Host identity,
no production grant issuer, no network adapters, no shell, and no dynamic tools.
Python standard library only.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import MappingProxyType
from typing import Any, Iterator, Mapping, Protocol

VERSION = "0.1.2-alpha1-candidate"
MODE = "TEST_FIXTURE_ONLY"


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


@contextmanager
def dbconnect(path: Path) -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(path)
    try:
        yield db
        db.commit()
    finally:
        db.close()


class GateError(Exception):
    pass


class Decision(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class ActorProfile:
    profile_id: str
    actor_id: str
    profile_version: str
    host_binding_id: str
    mode: str = MODE
    enabled_capabilities: tuple[str, ...] = (
        "sqlite.inventory/1.0.0/select",
        "sqlite.inventory/1.0.0/update",
        "file.workspace/1.0.0/read",
        "file.workspace/1.0.0/create",
        "file.workspace/1.0.0/search",
        "python.fixed/1.0.0/statistics",
        "python.fixed/1.0.0/scale",
    )

    def __post_init__(self) -> None:
        if self.mode != MODE:
            raise GateError("THIS_BUILD_ACCEPTS_TEST_FIXTURE_ONLY")
        if not re.fullmatch(r"LH-N-\d{3}", self.actor_id):
            raise GateError("ACTOR_ID_INVALID")
        if not self.profile_id or not self.host_binding_id:
            raise GateError("PROFILE_BINDING_MISSING")


@dataclass(frozen=True)
class TaskEnvelope:
    task_id: str
    requester_actor: str
    owner_actor: str
    goal: str
    allowed_capabilities: tuple[str, ...]
    constraints: tuple[str, ...] = ()
    unknowns: tuple[str, ...] = ()
    proposed_steps: tuple[dict[str, Any], ...] = ()
    created_at: int = 0

    def validate(self, profile: ActorProfile, registry: Mapping[str, CapabilityContract]) -> dict[str, Any]:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", self.task_id):
            raise GateError("TASK_ID")
        if self.requester_actor != profile.actor_id or self.owner_actor != profile.actor_id:
            raise GateError("TASK_ACTOR_MISMATCH")
        if not isinstance(self.goal, str) or not self.goal.strip() or len(self.goal) > 1000:
            raise GateError("TASK_GOAL_INVALID")
        if len(self.proposed_steps) > 16:
            raise GateError("TASK_PLAN_TOO_LONG")
        for field_name, values in (("constraints", self.constraints), ("unknowns", self.unknowns)):
            if len(values) > 32 or any(not isinstance(v, str) or len(v) > 256 for v in values):
                raise GateError("TASK_" + field_name.upper() + "_INVALID")
        if type(self.created_at) is not int or self.created_at < 0:
            raise GateError("TASK_CREATED_AT_INVALID")
        if not self.allowed_capabilities or any(not isinstance(c, str) for c in self.allowed_capabilities):
            raise GateError("TASK_CAPABILITY_OUTSIDE_PROFILE")
        if not self.allowed_capabilities or any(not isinstance(c, str) for c in self.allowed_capabilities):
            raise GateError("TASK_CAPABILITY_OUTSIDE_PROFILE")
        allowed = set(self.allowed_capabilities)
        if not allowed or not allowed.issubset(set(profile.enabled_capabilities)):
            raise GateError("TASK_CAPABILITY_OUTSIDE_PROFILE")
        seen_step_ids = set()
        for step in self.proposed_steps:
            if not isinstance(step, dict) or set(step) != {"step_id", "capability", "grant_id", "args"}:
                raise GateError("TASK_STEP_SCHEMA")
            if not isinstance(step["grant_id"], str) or not step["grant_id"]:
                raise GateError("TASK_STEP_GRANT_REQUIRED")
            if step["capability"] not in allowed or step["capability"] not in registry:
                raise GateError("TASK_STEP_CAPABILITY_DENIED")
            if not isinstance(step["step_id"], str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", step["step_id"]):
                raise GateError("TASK_STEP_ID")
            if step["step_id"] in seen_step_ids:
                raise GateError("TASK_STEP_ID_DUPLICATE")
            seen_step_ids.add(step["step_id"])
            contract = registry[step["capability"]]
            if not isinstance(step["args"], dict) or set(step["args"]) != set(contract.input_keys):
                raise GateError("TASK_STEP_ARGUMENT_SCHEMA")
        return {
            "task_id": self.task_id, "requester_actor": self.requester_actor,
            "owner_actor": self.owner_actor, "goal": self.goal.strip(),
            "allowed_capabilities": sorted(allowed), "constraints": list(self.constraints),
            "unknowns": list(self.unknowns), "proposed_steps": list(self.proposed_steps),
            "created_at": self.created_at, "proposal_only": True,
        }


@dataclass(frozen=True)
class Grant:
    grant_id: str
    actor_id: str
    scope: str
    capabilities: frozenset[str]
    issued_at: int
    expires_at: int
    revoked: bool = False


class GrantProvider(Protocol):
    def check_current(self, grant_id: str, actor_id: str, scope: str,
                      capability: str, now: int) -> Decision: ...


class FixtureGrantProvider:
    """Synthetic grant provider for tests only; never a production issuer."""
    def __init__(self, grants: list[Grant] | None = None):
        self._grants = {g.grant_id: g for g in (grants or [])}

    def add(self, grant: Grant) -> None:
        self._grants[grant.grant_id] = grant

    def revoke(self, grant_id: str) -> None:
        g = self._grants.get(grant_id)
        if g:
            self._grants[grant_id] = Grant(g.grant_id, g.actor_id, g.scope,
                g.capabilities, g.issued_at, g.expires_at, True)

    def check_current(self, grant_id: str, actor_id: str, scope: str,
                      capability: str, now: int) -> Decision:
        g = self._grants.get(grant_id)
        if g is None:
            return Decision.UNKNOWN
        if g.revoked or now < g.issued_at or now >= g.expires_at:
            return Decision.DENY
        if (g.actor_id, g.scope) != (actor_id, scope) or capability not in g.capabilities:
            return Decision.DENY
        return Decision.ALLOW


@dataclass(frozen=True)
class CapabilityContract:
    tool: str
    version: str
    capability: str
    scope: str
    effect_class: str
    input_keys: tuple[str, ...]
    retry_policy: str = "NEVER_AFTER_ADMISSION"
    uncertain_outcome: str = "UNKNOWN"

    @property
    def key(self) -> str:
        return f"{self.tool}/{self.version}/{self.capability}"

    @property
    def contract_digest(self) -> str:
        return digest({
            "tool": self.tool, "version": self.version,
            "capability": self.capability, "scope": self.scope,
            "effect_class": self.effect_class, "input_keys": self.input_keys,
            "retry_policy": self.retry_policy,
            "uncertain_outcome": self.uncertain_outcome,
        })


CONTRACTS = (
    CapabilityContract("sqlite.inventory", "1.0.0", "select", "local:inventory", "READ_ONLY", ()),
    CapabilityContract("sqlite.inventory", "1.0.0", "update", "local:inventory", "LOCAL_MUTATION", ("expected", "target")),
    CapabilityContract("file.workspace", "1.0.0", "read", "local:workspace", "READ_ONLY", ("name",)),
    CapabilityContract("file.workspace", "1.0.0", "create", "local:workspace", "LOCAL_MUTATION", ("name", "content")),
    CapabilityContract("file.workspace", "1.0.0", "search", "local:workspace", "READ_ONLY", ("prefix",)),
    CapabilityContract("python.fixed", "1.0.0", "statistics", "local:compute", "READ_ONLY", ("values",)),
    CapabilityContract("python.fixed", "1.0.0", "scale", "local:compute", "READ_ONLY", ("values", "factor")),
)
REGISTRY: Mapping[str, CapabilityContract] = MappingProxyType({c.key: c for c in CONTRACTS})


class Adapter(Protocol):
    def execute(self, contract: CapabilityContract, args: dict[str, Any]) -> dict[str, Any]: ...
    def verify(self, contract: CapabilityContract, args: dict[str, Any], output: dict[str, Any]) -> bool: ...


class SQLiteInventoryAdapter:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with dbconnect(self.db_path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS inventory (item TEXT PRIMARY KEY, quantity INTEGER NOT NULL)")
            db.execute("INSERT OR IGNORE INTO inventory(item, quantity) VALUES ('tea', 10)")

    def execute(self, contract: CapabilityContract, args: dict[str, Any]) -> dict[str, Any]:
        with dbconnect(self.db_path) as db:
            if contract.capability == "select":
                row = db.execute("SELECT quantity FROM inventory WHERE item='tea'").fetchone()
                return {"quantity": int(row[0])}
            if contract.capability == "update":
                expected, target = args["expected"], args["target"]
                if type(expected) is not int or type(target) is not int or expected < 0 or target < 0:
                    raise GateError("INTEGER_RANGE")
                cur = db.execute("UPDATE inventory SET quantity=? WHERE item='tea' AND quantity=?", (target, expected))
                if cur.rowcount != 1:
                    raise GateError("PRECONDITION_CONFLICT")
                return {"quantity": target}
        raise GateError("CAPABILITY_UNSUPPORTED")

    def verify(self, contract: CapabilityContract, args: dict[str, Any], output: dict[str, Any]) -> bool:
        if contract.capability == "select":
            return self.execute(contract, {}) == output
        if contract.capability == "update":
            with dbconnect(self.db_path) as db:
                row = db.execute("SELECT quantity FROM inventory WHERE item='tea'").fetchone()
            return row is not None and int(row[0]) == args["target"] == output.get("quantity")
        return False


class FileWorkspaceAdapter:
    SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        if not isinstance(name, str) or not self.SAFE_NAME.fullmatch(name) or name in {".", ".."}:
            raise GateError("FILE_NAME_DENIED")
        p = (self.root / name).resolve()
        if p.parent != self.root:
            raise GateError("PATH_ESCAPE")
        return p

    def execute(self, contract: CapabilityContract, args: dict[str, Any]) -> dict[str, Any]:
        if contract.capability == "create":
            p = self._path(args["name"])
            if not isinstance(args["content"], str) or len(args["content"].encode("utf-8")) > 65536:
                raise GateError("CONTENT_LIMIT")
            data = args["content"].encode("utf-8")
            fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            return {"content_digest": hashlib.sha256(data).hexdigest()}
        if contract.capability == "read":
            data = self._path(args["name"]).read_bytes()
            if len(data) > 65536:
                raise GateError("FILE_TOO_LARGE")
            return {"content": data.decode("utf-8")}
        if contract.capability == "search":
            prefix = args["prefix"]
            if not isinstance(prefix, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", prefix):
                raise GateError("PREFIX_DENIED")
            return {"names": sorted(p.name for p in self.root.iterdir() if p.is_file() and p.name.startswith(prefix))}
        raise GateError("CAPABILITY_UNSUPPORTED")

    def verify(self, contract: CapabilityContract, args: dict[str, Any], output: dict[str, Any]) -> bool:
        if contract.capability == "create":
            p = self._path(args["name"])
            return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == output.get("content_digest")
        if contract.capability == "read":
            return self.execute(contract, args) == output
        if contract.capability == "search":
            return self.execute(contract, args) == output
        return False


class FixedPythonAdapter:
    def execute(self, contract: CapabilityContract, args: dict[str, Any]) -> dict[str, Any]:
        values = args["values"]
        if not isinstance(values, list) or not values or len(values) > 1000 or any(type(v) is not int for v in values):
            raise GateError("INTEGER_VECTOR_DENIED")
        if contract.capability == "statistics":
            return {"count": len(values), "sum": sum(values), "min": min(values), "max": max(values)}
        if contract.capability == "scale":
            factor = args["factor"]
            if type(factor) is not int or not -1000 <= factor <= 1000:
                raise GateError("FACTOR_DENIED")
            return {"values": [v * factor for v in values]}
        raise GateError("CAPABILITY_UNSUPPORTED")

    def verify(self, contract: CapabilityContract, args: dict[str, Any], output: dict[str, Any]) -> bool:
        return self.execute(contract, args) == output


class EvidenceLedger:
    def __init__(self, path: Path):
        self.path = path
        self.gate_path = self.path.with_name(self.path.name + ".gate.sqlite3")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with dbconnect(self.path) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("""CREATE TABLE IF NOT EXISTS events (
                seq INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT NOT NULL,
                previous_hash TEXT NOT NULL,
                event_hash TEXT NOT NULL,
                created_at INTEGER NOT NULL,
                UNIQUE(request_id, event_type)
            )""")

    @contextmanager
    def process_gate(self) -> Iterator[None]:
        """Cross-process STOP/dispatch gate for one shared local runtime root.

        The SQLite write reservation is held until the caller completes its
        synchronous critical section. A process crash releases the lock.
        """
        gate_db = sqlite3.connect(self.gate_path, timeout=30.0, isolation_level=None)
        try:
            try:
                gate_db.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as exc:
                raise GateError("PROCESS_GATE_UNAVAILABLE") from exc
            yield
            gate_db.commit()
        except Exception:
            if gate_db.in_transaction:
                gate_db.rollback()
            raise
        finally:
            gate_db.close()

    def _append(self, request_id: str, event_type: str, payload: dict[str, Any]) -> None:
        with dbconnect(self.path) as db:
            # Lock before reading the previous hash. Otherwise concurrent
            # processes can both derive from the same tail and fork the chain.
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            prev = row[0] if row else "0" * 64
            body = {"request_id": request_id, "event_type": event_type, "payload": payload,
                    "previous_hash": prev, "created_at": int(time.time())}
            h = digest(body)
            db.execute("INSERT INTO events(request_id,event_type,payload,previous_hash,event_hash,created_at) VALUES(?,?,?,?,?,?)",
                       (request_id, event_type, canonical(payload).decode(), prev, h, body["created_at"]))

    def admit(self, request_id: str, request_digest: str, contract_digest: str) -> None:
        self._append(request_id, "ADMITTED", {"request_digest": request_digest, "contract_digest": contract_digest})

    def finish(self, request_id: str, payload: dict[str, Any]) -> None:
        self._append(request_id, "FINISHED", payload)

    def create_task(self, task_id: str, payload: dict[str, Any]) -> None:
        self._append("task-" + task_id, "TASK_CREATED", payload)

    def task_record(self, task_id: str) -> dict[str, Any] | None:
        events = self.events_for("task-" + task_id)
        for event in events:
            if event["event_type"] == "TASK_CREATED":
                return event["payload"]
        return None

    def stop_task(self, task_id: str, actor_id: str, reason: str) -> None:
        self._append("task-" + task_id, "STOPPED", {
            "task_id": task_id, "actor_id": actor_id, "reason": reason[:256],
        })

    def task_stopped(self, task_id: str) -> bool:
        return any(e["event_type"] == "STOPPED" for e in self.events_for("task-" + task_id))

    def events_for(self, request_id: str) -> list[dict[str, Any]]:
        with dbconnect(self.path) as db:
            rows = db.execute("SELECT event_type,payload,previous_hash,event_hash,created_at FROM events WHERE request_id=? ORDER BY seq", (request_id,)).fetchall()
        return [{"event_type": r[0], "payload": json.loads(r[1]), "previous_hash": r[2], "event_hash": r[3], "created_at": r[4]} for r in rows]

    def verify_chain(self) -> bool:
        with dbconnect(self.path) as db:
            rows = db.execute("SELECT request_id,event_type,payload,previous_hash,event_hash,created_at FROM events ORDER BY seq").fetchall()
        prev = "0" * 64
        for request_id, event_type, payload_s, prev_hash, event_hash, created_at in rows:
            if prev_hash != prev:
                return False
            body = {"request_id": request_id, "event_type": event_type, "payload": json.loads(payload_s),
                    "previous_hash": prev_hash, "created_at": created_at}
            if digest(body) != event_hash:
                return False
            prev = event_hash
        return True


class TaskCoordinator:
    def __init__(self, profile: ActorProfile, grants: GrantProvider,
                 ledger: EvidenceLedger, adapters: Mapping[str, Adapter],
                 registry: Mapping[str, CapabilityContract] = REGISTRY,
                 clock=time.time, *, allow_fixture_direct_steps: bool = False):
        if profile.mode != MODE:
            raise GateError("TEST_FIXTURE_ONLY_REQUIRED")
        self.profile = profile
        self.grants = grants
        self.ledger = ledger
        self.adapters = MappingProxyType(dict(adapters))
        self.registry = MappingProxyType(dict(registry))
        self.clock = clock
        self._allow_fixture_direct_steps = allow_fixture_direct_steps
        # Serializes STOP against dispatch within this local coordinator process.
        self._task_lock = threading.RLock()

    def _current_grant(self, grant_id: str, contract: CapabilityContract) -> Decision:
        decision = self.grants.check_current(grant_id, self.profile.actor_id,
            contract.scope, contract.key, int(self.clock()))
        if decision is not Decision.ALLOW:
            return decision
        return decision

    def create_task(self, envelope: TaskEnvelope) -> dict[str, Any]:
        with self._task_lock:
            with self.ledger.process_gate():
                return self._create_task_locked(envelope)

    def _create_task_locked(self, envelope: TaskEnvelope) -> dict[str, Any]:
        if not self.ledger.verify_chain():
            raise GateError("LEDGER_INTEGRITY_FAILURE")
        payload = envelope.validate(self.profile, self.registry)
        if self.ledger.task_record(envelope.task_id) is not None or self.ledger.task_stopped(envelope.task_id):
            raise GateError("TASK_ALREADY_EXISTS")
        payload["task_digest"] = digest(payload)
        self.ledger.create_task(envelope.task_id, payload)
        return {"state": "CREATED", "task_id": envelope.task_id,
                "task_digest": payload["task_digest"], "proposal_only": True}

    def stop_task(self, task_id: str, reason: str) -> dict[str, Any]:
        with self._task_lock:
            with self.ledger.process_gate():
                return self._stop_task_locked(task_id, reason)

    def _stop_task_locked(self, task_id: str, reason: str) -> dict[str, Any]:
        if not self.ledger.verify_chain():
            raise GateError("LEDGER_INTEGRITY_FAILURE")
        if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", task_id):
            raise GateError("TASK_ID")
        if not isinstance(reason, str) or not reason.strip():
            raise GateError("STOP_REASON_REQUIRED")
        if self.ledger.task_stopped(task_id):
            return {"state": "STOPPED", "task_id": task_id, "idempotent": True}
        self.ledger.stop_task(task_id, self.profile.actor_id, reason.strip())
        return {"state": "STOPPED", "task_id": task_id, "idempotent": False}

    def run_step(self, request: dict[str, Any]) -> dict[str, Any]:
        with self._task_lock:
            # The shared SQLite gate spans STOP check, admission, grant recheck,
            # synchronous adapter effect and FINISHED receipt. STOP in another
            # process waits; after STOP returns no later dispatch can pass.
            with self.ledger.process_gate():
                return self._run_step_locked(request)

    def _run_step_locked(self, request: dict[str, Any]) -> dict[str, Any]:
        required = {"request_id", "task_id", "actor_id", "grant_id", "tool", "version", "capability", "args", "execution_mode"}
        if type(request) is not dict or set(request) != required:
            raise GateError("REQUEST_SCHEMA")
        rid = request["request_id"]
        task_id = request["task_id"]
        if not isinstance(rid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", rid):
            raise GateError("REQUEST_ID")
        if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", task_id):
            raise GateError("TASK_ID")
        if request["actor_id"] != self.profile.actor_id:
            raise GateError("ACTOR_MISMATCH")
        if self.ledger.task_stopped(task_id):
            return {"state": "STOPPED", "reason": "TASK_STOPPED", "task_id": task_id}
        task_record = self.ledger.task_record(task_id)
        key = f"{request['tool']}/{request['version']}/{request['capability']}"
        mode = request["execution_mode"]
        if mode == "TASK_BOUND":
            if task_record is None:
                raise GateError("TASK_NOT_FOUND")
            if task_record["owner_actor"] != self.profile.actor_id:
                raise GateError("TASK_OWNER_MISMATCH")
            if key not in task_record["allowed_capabilities"]:
                raise GateError("TASK_CAPABILITY_NOT_ALLOWED")
            matched = None
            for index, step in enumerate(task_record["proposed_steps"]):
                step_rid = "step-" + digest({"task_id": task_id, "step_id": step["step_id"]})[:32]
                if (step_rid == rid and step["capability"] == key
                        and step["grant_id"] == request["grant_id"] and step["args"] == request["args"]):
                    matched = index
                    break
            if matched is None:
                raise GateError("TASK_STEP_NOT_PROPOSED")
            for prior in task_record["proposed_steps"][:matched]:
                prior_id = "step-" + digest({"task_id": task_id, "step_id": prior["step_id"]})[:32]
                earlier = self.ledger.events_for(prior_id)
                if (len(earlier) != 2 or [e["event_type"] for e in earlier] != ["ADMITTED", "FINISHED"]
                        or earlier[-1]["payload"].get("state") != "CONFIRMED"):
                    raise GateError("TASK_STEP_ORDER_REQUIRED")
        elif mode == "FIXTURE_DIRECT":
            # Synthetic primitive mode is explicit, not inferred from a missing task.
            if task_record is not None:
                raise GateError("FIXTURE_DIRECT_COLLIDES_WITH_TASK")
            if not self._allow_fixture_direct_steps or self.profile.mode != MODE:
                raise GateError("FIXTURE_DIRECT_DISABLED")
        else:
            raise GateError("EXECUTION_MODE_INVALID")
        contract = self.registry.get(key)
        if contract is None or key not in self.profile.enabled_capabilities:
            raise GateError("CAPABILITY_NOT_ENABLED")
        if not isinstance(request["args"], dict) or set(request["args"]) != set(contract.input_keys):
            raise GateError("ARGUMENT_SCHEMA")
        adapter = self.adapters.get(contract.tool)
        if adapter is None:
            raise GateError("ADAPTER_UNBOUND")
        if not self.ledger.verify_chain():
            raise GateError("LEDGER_INTEGRITY_FAILURE")
        req_digest = digest(request)
        events = self.ledger.events_for(rid)
        if events:
            if events[0]["payload"] != {"request_digest": req_digest, "contract_digest": contract.contract_digest}:
                raise GateError("REQUEST_ID_CONFLICT")
            if [e["event_type"] for e in events] == ["ADMITTED"]:
                return {"state": "UNKNOWN", "reason": "ADMITTED_WITHOUT_FINISHED_NO_REDISPATCH", "request_id": rid}
            if [e["event_type"] for e in events] == ["ADMITTED", "FINISHED"]:
                recorded = events[1]["payload"]
                return {"state": "RECORDED", "recorded_state": recorded.get("state"),
                        "receipt": recorded}
            raise GateError("LEDGER_HISTORY_INVALID")
        decision = self._current_grant(request["grant_id"], contract)
        if decision is not Decision.ALLOW:
            return {"state": "HOLD" if decision is Decision.UNKNOWN else "DENIED", "reason": f"GRANT_{decision.value}"}
        self.ledger.admit(rid, req_digest, contract.contract_digest)
        try:
            # Re-check at the effect boundary; a revoke between admission and effect blocks dispatch.
            if self.ledger.task_stopped(task_id):
                result = {"state": "DENIED", "reason": "TASK_STOPPED_AT_EFFECT_BOUNDARY"}
            elif self._current_grant(request["grant_id"], contract) is not Decision.ALLOW:
                result = {"state": "DENIED", "reason": "GRANT_CHANGED_AT_EFFECT_BOUNDARY"}
            else:
                output = adapter.execute(contract, request["args"])
                if adapter.verify(contract, request["args"], output) is not True:
                    result = {"state": "UNKNOWN", "reason": "INDEPENDENT_VERIFICATION_FAILED"}
                else:
                    result = {"state": "CONFIRMED", "output": output, "reason": "ADAPTER_VERIFIED"}
        except Exception as exc:
            # Once admitted, any adapter-side exception is outcome-uncertain.
            # Do not label it a harmless HOLD and do not redispatch it.
            result = {"state": "UNKNOWN", "reason": "ADAPTER_OUTCOME_UNCONFIRMED",
                      "error_type": type(exc).__name__}
        receipt = digest({"request_digest": req_digest, "contract_digest": contract.contract_digest, "result": result})
        finished = {**result, "request_digest": req_digest,
                    "contract_digest": contract.contract_digest, "receipt_digest": receipt}
        self.ledger.finish(rid, finished)
        return {"request_id": rid, **finished}

    def run_next_step(self, task_id: str) -> dict[str, Any]:
        if not isinstance(task_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", task_id):
            raise GateError("TASK_ID")
        with self._task_lock:
            if not self.ledger.verify_chain():
                raise GateError("LEDGER_INTEGRITY_FAILURE")
            if self.ledger.task_stopped(task_id):
                return {"state": "STOPPED", "task_id": task_id}
            task = self.ledger.task_record(task_id)
            if task is None:
                raise GateError("TASK_NOT_FOUND")
            if task["owner_actor"] != self.profile.actor_id:
                raise GateError("TASK_OWNER_MISMATCH")
            for step in task["proposed_steps"]:
                key = step["capability"]
                contract = self.registry.get(key)
                if contract is None:
                    raise GateError("TASK_STEP_CAPABILITY_DENIED")
                request_id = "step-" + digest({"task_id": task_id, "step_id": step["step_id"]})[:32]
                events = self.ledger.events_for(request_id)
                if events:
                    if [e["event_type"] for e in events] == ["ADMITTED"]:
                        return {"state": "UNKNOWN", "task_id": task_id,
                                "step_id": step["step_id"], "reason": "ADMITTED_WITHOUT_FINISHED_NO_REDISPATCH"}
                    payload = events[-1]["payload"]
                    if payload.get("state") != "CONFIRMED":
                        return {"state": payload.get("state", "UNKNOWN"), "task_id": task_id,
                                "step_id": step["step_id"], "reason": payload.get("reason", "PRIOR_STEP_NOT_CONFIRMED")}
                    continue
                request = {
                    "request_id": request_id, "task_id": task_id,
                    "execution_mode": "TASK_BOUND", "actor_id": self.profile.actor_id, "grant_id": step["grant_id"],
                    "tool": contract.tool, "version": contract.version,
                    "capability": contract.capability, "args": step["args"],
                }
                result = self.run_step(request)
                return {"state": result.get("state", "UNKNOWN"), "task_id": task_id,
                        "step_id": step["step_id"], "result": result}
            return {"state": "COMPLETE", "task_id": task_id,
                    "confirmed_steps": len(task["proposed_steps"]),
                    "proposal_digest": task["task_digest"]}

    def report(self, request_id: str) -> dict[str, Any]:
        return {"runtime_version": VERSION, "mode": MODE,
                "actor_id": self.profile.actor_id,
                "profile_id": self.profile.profile_id,
                "profile_version": self.profile.profile_version,
                "host_binding_id": self.profile.host_binding_id,
                "ledger_chain_valid": self.ledger.verify_chain(),
                "events": self.ledger.events_for(request_id)}


def build_fixture_runtime(root: Path, actor_id: str = "LH-N-140", now: int | None = None):
    now = int(time.time()) if now is None else now
    root = Path(root)
    profile = ActorProfile("fixture-profile-" + actor_id, actor_id, "0.1.0", "fixture-host-binding")
    capabilities = frozenset(profile.enabled_capabilities)
    grants = FixtureGrantProvider([
        Grant("fixture-grant", actor_id, "local:workspace", capabilities, now - 10, now + 3600),
        Grant("fixture-inventory", actor_id, "local:inventory", capabilities, now - 10, now + 3600),
        Grant("fixture-compute", actor_id, "local:compute", capabilities, now - 10, now + 3600),
    ])
    adapters = {
        "sqlite.inventory": SQLiteInventoryAdapter(root / "inventory.sqlite3"),
        "file.workspace": FileWorkspaceAdapter(root / "workspace"),
        "python.fixed": FixedPythonAdapter(),
    }
    ledger = EvidenceLedger(root / "ledger.sqlite3")
    coordinator = TaskCoordinator(profile, grants, ledger, adapters, clock=lambda: now,
                                  allow_fixture_direct_steps=True)
    return coordinator, grants


def fixture_request(request_id: str, actor_id: str, grant_id: str,
                    tool: str, capability: str, args: dict[str, Any],
                    task_id: str | None = None,
                    execution_mode: str | None = None) -> dict[str, Any]:
    mode = execution_mode or ("TASK_BOUND" if task_id is not None else "FIXTURE_DIRECT")
    return {"request_id": request_id, "task_id": task_id or ("fixture-direct-" + request_id),
            "execution_mode": mode, "actor_id": actor_id, "grant_id": grant_id,
            "tool": tool, "version": "1.0.0", "capability": capability, "args": args}
