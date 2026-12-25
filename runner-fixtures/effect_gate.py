"""Durable single-claim effect gate. Fixture only; never dispatches external effects."""
import sqlite3
from pathlib import Path

class EffectGateError(RuntimeError):
    def __init__(self,code):
        super().__init__(code);self.code=code;self.state="UNKNOWN";self.dispatch=False

class EffectGate:
    def __init__(self,path):
        self.path=Path(path)
    def connect(self):
        if not self.path.is_file() or self.path.is_symlink():
            raise EffectGateError("EFFECT_GATE_UNAVAILABLE")
        return sqlite3.connect(self.path.resolve().as_uri()+"?mode=rw",uri=True,timeout=10)
    @classmethod
    def provision(cls,path):
        p=Path(path)
        if p.exists() or p.is_symlink():raise EffectGateError("EFFECT_GATE_ALREADY_EXISTS")
        with sqlite3.connect(p) as db:
            db.execute("CREATE TABLE effects(operation_id TEXT PRIMARY KEY,idempotency_key TEXT NOT NULL UNIQUE,record_digest TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('CLAIMED','OUTCOME_UNKNOWN','CONFIRMED_APPLIED','CONFIRMED_NOT_APPLIED')))")
        return cls(p)
    def claim(self,*,operation_id,idempotency_key,record_digest):
        if not all(isinstance(x,str) and x.strip() for x in (operation_id,idempotency_key,record_digest)):
            raise EffectGateError("EFFECT_BINDING_INVALID")
        try:
            with self.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("INSERT INTO effects VALUES(?,?,?,'CLAIMED')",(operation_id,idempotency_key,record_digest))
        except sqlite3.IntegrityError as e:
            raise EffectGateError("EFFECT_ALREADY_CLAIMED") from e
        except sqlite3.Error as e:
            raise EffectGateError("EFFECT_GATE_UNAVAILABLE") from e
        return {"state":"CLAIMED","dispatch":False,"grant":None}
    def record_outcome(self,operation_id,expected_state,next_state):
        if next_state not in ("OUTCOME_UNKNOWN","CONFIRMED_APPLIED","CONFIRMED_NOT_APPLIED"):
            raise EffectGateError("EFFECT_OUTCOME_INVALID")
        try:
            with self.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                cur=db.execute("UPDATE effects SET state=? WHERE operation_id=? AND state=?",(next_state,operation_id,expected_state))
                if cur.rowcount!=1:raise EffectGateError("EFFECT_STATE_CONFLICT")
        except sqlite3.Error as e:
            raise EffectGateError("EFFECT_GATE_UNAVAILABLE") from e
        return {"state":next_state,"dispatch":False,"grant":None}
