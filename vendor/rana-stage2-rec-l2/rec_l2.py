"""REC-L2 isolated Stage-2 SQLite component; grant/delegation rows are test fixtures only."""
import hashlib, json, os, sqlite3
from contextlib import contextmanager
MAX_I64=(1<<63)-1
class RECError(Exception):
    def __init__(self,code): self.code=code; super().__init__(code)
def ident(v):
    if type(v) is not str or not v or len(v)>256: raise RECError("INVALID_INPUT")
    return v
def integer(v):
    if type(v) is not int or not 0<=v<=MAX_I64: raise RECError("INVALID_INPUT")
    return v
def canon(v):
    try: return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
    except (TypeError,ValueError): raise RECError("INVALID_INPUT")
def digest(v): return hashlib.sha256(canon(v).encode()).hexdigest()
class RECL2:
    def __init__(self,path,max_l1_snapshot_age_ms):
        self.path=str(path); self.max_l1_snapshot_age_ms=integer(max_l1_snapshot_age_ms)
        if self.max_l1_snapshot_age_ms<1: raise RECError('INVALID_INPUT')
    def connect(self):
        c=sqlite3.connect(self.path,timeout=5,isolation_level=None); c.row_factory=sqlite3.Row
        try:
            c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=FULL")
            c.execute("PRAGMA foreign_keys=ON"); c.execute("PRAGMA busy_timeout=5000")
            got={"journal_mode":c.execute("PRAGMA journal_mode").fetchone()[0],
                 "synchronous":c.execute("PRAGMA synchronous").fetchone()[0],
                 "foreign_keys":c.execute("PRAGMA foreign_keys").fetchone()[0],
                 "busy_timeout":c.execute("PRAGMA busy_timeout").fetchone()[0]}
            if got!={"journal_mode":"wal","synchronous":2,"foreign_keys":1,"busy_timeout":5000}:
                raise RECError("SQLITE_PROFILE_MISMATCH")
            return c
        except:
            c.close()
            raise
    @contextmanager
    def session(self):
        c=self.connect()
        try:
            yield c
        finally:
            c.close()
    def init(self):
        with self.session() as c: c.executescript("""
        CREATE TABLE IF NOT EXISTS task_snapshot(task_id TEXT PRIMARY KEY,state TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS segment_snapshot(segment_id TEXT PRIMARY KEY,task_id TEXT NOT NULL REFERENCES task_snapshot,state TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS grant_fixture(actor_id TEXT PRIMARY KEY,active INTEGER NOT NULL,version INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS delegation_fixture(actor_id TEXT,owner_id TEXT,active INTEGER NOT NULL,PRIMARY KEY(actor_id,owner_id));
        CREATE TABLE IF NOT EXISTS task_fence(task_id TEXT PRIMARY KEY REFERENCES task_snapshot,current_fence INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS claim(claim_id TEXT PRIMARY KEY,task_id TEXT NOT NULL,segment_id TEXT NOT NULL,actor_id TEXT NOT NULL,owner_id TEXT NOT NULL,task_fence INTEGER NOT NULL,grant_version INTEGER NOT NULL,lease_until_ms INTEGER NOT NULL,lease_revision INTEGER NOT NULL,status TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS claim_by_task ON claim(task_id,status);
        CREATE TABLE IF NOT EXISTS run_attempt(attempt_id TEXT PRIMARY KEY,claim_id TEXT NOT NULL,task_id TEXT NOT NULL,segment_id TEXT NOT NULL,actor_id TEXT NOT NULL,owner_id TEXT NOT NULL,status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS idempotency(id INTEGER PRIMARY KEY,scope TEXT NOT NULL,task_id TEXT NOT NULL,segment_id TEXT NOT NULL,actor_id TEXT NOT NULL,operation TEXT NOT NULL,idem_key TEXT NOT NULL,request_digest TEXT NOT NULL,state TEXT NOT NULL,receipt TEXT,UNIQUE(scope,task_id,segment_id,actor_id,operation,idem_key));
        CREATE TABLE IF NOT EXISTS local_effect(id INTEGER PRIMARY KEY,idem_id INTEGER NOT NULL UNIQUE REFERENCES idempotency(id),task_id TEXT NOT NULL,segment_id TEXT NOT NULL,actor_id TEXT NOT NULL,operation TEXT NOT NULL,request_digest TEXT NOT NULL,payload_json TEXT NOT NULL,applied_at_ms INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS l1_snapshot_fixture(singleton INTEGER PRIMARY KEY CHECK(singleton=1),stream_id TEXT NOT NULL,sequence INTEGER NOT NULL,event_id TEXT NOT NULL,event_hash TEXT NOT NULL,task_id TEXT NOT NULL,segment_id TEXT NOT NULL,snapshot_digest TEXT NOT NULL,snapshot_json TEXT NOT NULL,observed_at_ms INTEGER NOT NULL,task_state TEXT NOT NULL,segment_state TEXT NOT NULL,run_status TEXT NOT NULL,attempt_id TEXT NOT NULL,scope TEXT NOT NULL,operation TEXT NOT NULL,idem_key TEXT NOT NULL,semantic_valid INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS l1_stream_checkpoint(stream_id TEXT PRIMARY KEY,sequence INTEGER NOT NULL,event_id TEXT NOT NULL,event_hash TEXT NOT NULL,snapshot_digest TEXT NOT NULL);
        """)
    def seed_fixtures(self,task,task_state,segment,segment_state,actor,grant_active,grant_version,owner):
        task,segment,actor,owner=map(ident,(task,segment,actor,owner)); grant_version=integer(grant_version)
        if task_state not in ("READY","ACTIVE") or segment_state not in ("PENDING","CLAIMED","IN_PROGRESS","OUTCOME_RECORDED") or type(grant_active) is not bool: raise RECError("INVALID_INPUT")
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                c.execute("INSERT INTO task_snapshot VALUES(?,?)",(task,task_state))
                c.execute("INSERT INTO segment_snapshot VALUES(?,?,?)",(segment,task,segment_state))
                c.execute("INSERT INTO grant_fixture VALUES(?,?,?)",(actor,int(grant_active),grant_version))
                c.execute("INSERT INTO delegation_fixture VALUES(?,?,1)",(actor,owner))
                c.execute("INSERT INTO task_fence VALUES(?,0)",(task,)); c.execute("COMMIT")
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
    def fixture_segment_state(self,segment,state):
        if state not in ("PENDING","CLAIMED","IN_PROGRESS","OUTCOME_RECORDED"): raise RECError("INVALID_INPUT")
        with self.session() as c:
            cur=c.execute("UPDATE segment_snapshot SET state=? WHERE segment_id=?",(state,ident(segment)))
            if cur.rowcount!=1: raise RECError("INVALID_REFERENCE")
    def fixture_task_state(self,task,state):
        if state not in ("DRAFT","READY","ACTIVE","BLOCKED","PAUSED","COMPLETED","FAILED","CANCELLED","QUARANTINED"): raise RECError("INVALID_INPUT")
        with self.session() as c:
            cur=c.execute("UPDATE task_snapshot SET state=? WHERE task_id=?",(state,ident(task)))
            if cur.rowcount!=1: raise RECError("INVALID_REFERENCE")
    def fixture_l1_snapshot(self,stream_id,sequence,event_id,event_hash,task,segment,observed_at_ms,task_state,segment_state,run_status,attempt_id,scope,operation,idem_key,semantic_valid=True):
        stream_id,event_id,event_hash,task,segment,attempt_id,scope,operation,idem_key=map(ident,(stream_id,event_id,event_hash,task,segment,attempt_id,scope,operation,idem_key))
        sequence,observed_at_ms=map(integer,(sequence,observed_at_ms))
        if len(event_hash)!=64 or any(ch not in "0123456789abcdef" for ch in event_hash): raise RECError("INVALID_INPUT")
        if type(semantic_valid) is not bool: raise RECError("INVALID_INPUT")
        snapshot={"stream_id":stream_id,"sequence":sequence,"event_id":event_id,"event_hash":event_hash,"task_id":task,"segment_id":segment,"task_state":task_state,"segment_state":segment_state,"run_status":run_status,"attempt_id":attempt_id,"scope":scope,"operation":operation,"idem_key":idem_key,"observed_at_ms":observed_at_ms,"semantic_valid":semantic_valid}
        snapshot_json=canon(snapshot); snapshot_digest=hashlib.sha256(snapshot_json.encode()).hexdigest()
        with self.session() as c:
            c.execute("INSERT OR REPLACE INTO l1_snapshot_fixture VALUES(1,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",(stream_id,sequence,event_id,event_hash,task,segment,snapshot_digest,snapshot_json,observed_at_ms,task_state,segment_state,run_status,attempt_id,scope,operation,idem_key,int(semantic_valid)))

    def fixture_l1_checkpoint(self,stream_id,sequence,event_id,event_hash,snapshot_digest):
        stream_id,event_id,event_hash,snapshot_digest=map(ident,(stream_id,event_id,event_hash,snapshot_digest)); sequence=integer(sequence)
        with self.session() as c:
            c.execute("INSERT OR REPLACE INTO l1_stream_checkpoint VALUES(?,?,?,?,?)",(stream_id,sequence,event_id,event_hash,snapshot_digest))

    def _delegated(self,c,actor,owner):
        r=c.execute("SELECT active FROM delegation_fixture WHERE actor_id=? AND owner_id=?",(actor,owner)).fetchone()
        return bool(r and r["active"])
    def set_delegation(self,actor,owner,active):
        if type(active) is not bool: raise RECError("INVALID_INPUT")
        with self.session() as c:
            cur=c.execute("UPDATE delegation_fixture SET active=? WHERE actor_id=? AND owner_id=?",(int(active),ident(actor),ident(owner)))
            if cur.rowcount!=1: raise RECError("DENIED_OWNER")
    def change_grant(self,actor,expected,active):
        actor,expected=ident(actor),integer(expected)
        if type(active) is not bool: raise RECError("INVALID_INPUT")
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                r=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id=?",(actor,)).fetchone()
                if not r: raise RECError("DENIED_REVOKED")
                if r["version"]!=expected: raise RECError("STALE_GRANT_VERSION")
                if r["version"]>=MAX_I64: raise RECError("EPOCH_OVERFLOW")
                if bool(r["active"])==active: raise RECError("INVALID_EPOCH_TRANSITION")
                v=r["version"]+1; c.execute("UPDATE grant_fixture SET active=?,version=? WHERE actor_id=?",(int(active),v,actor)); c.execute("COMMIT"); return v
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
    def acquire_claim(self,claim,task,segment,actor,owner,now,lease_until):
        claim,task,segment,actor,owner=map(ident,(claim,task,segment,actor,owner)); now,lease_until=map(integer,(now,lease_until))
        if lease_until<=now: raise RECError("INVALID_INPUT")
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                t=c.execute("SELECT state FROM task_snapshot WHERE task_id=?",(task,)).fetchone()
                s=c.execute("SELECT task_id,state FROM segment_snapshot WHERE segment_id=?",(segment,)).fetchone()
                g=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id=?",(actor,)).fetchone()
                f=c.execute("SELECT current_fence FROM task_fence WHERE task_id=?",(task,)).fetchone()
                if not t or not s or not g or not f or s["task_id"]!=task: raise RECError("INVALID_REFERENCE")
                if t["state"] not in ("READY","ACTIVE") or s["state"]!="PENDING": raise RECError("DENIED_TASK")
                if not g["active"]: raise RECError("DENIED_REVOKED")
                if not self._delegated(c,actor,owner): raise RECError("DENIED_OWNER")
                current=f["current_fence"]
                old_rows=c.execute("SELECT claim_id,task_fence,lease_until_ms,lease_revision FROM claim WHERE task_id=? AND status='ACTIVE' ORDER BY task_fence,claim_id",(task,)).fetchall()
                if sum(1 for row in old_rows if row["task_fence"]==current)>1: raise RECError("STORE_CORRUPT")
                current_live=0
                for old in old_rows:
                    old_fence=old["task_fence"]
                    if old_fence>current:
                        raise RECError("STORE_CORRUPT")
                    if old_fence==current and now<old["lease_until_ms"]:
                        current_live+=1
                    elif old_fence==current:
                        cur=c.execute("UPDATE claim SET status='EXPIRED' WHERE claim_id=? AND status='ACTIVE' AND task_fence=? AND lease_revision=?",(old["claim_id"],old_fence,old["lease_revision"]))
                        if cur.rowcount!=1: raise RECError("STORE_CORRUPT")
                    else:
                        cur=c.execute("UPDATE claim SET status='SUPERSEDED' WHERE claim_id=? AND status='ACTIVE' AND task_fence=? AND lease_revision=?",(old["claim_id"],old_fence,old["lease_revision"]))
                        if cur.rowcount!=1: raise RECError("STORE_CORRUPT")
                if current_live>1: raise RECError("STORE_CORRUPT")
                if current_live==1: raise RECError("LEASE_ACTIVE")
                if current>=MAX_I64: raise RECError("EPOCH_OVERFLOW")
                token=current+1
                cur=c.execute("UPDATE task_fence SET current_fence=? WHERE task_id=? AND current_fence=?",(token,task,current))
                if cur.rowcount!=1: raise RECError("STORE_CORRUPT")
                c.execute("INSERT INTO claim VALUES(?,?,?,?,?,?,?,?,0,'ACTIVE')",(claim,task,segment,actor,owner,token,g["version"],lease_until))
                invariant=c.execute("SELECT count(*) FROM claim WHERE task_id=? AND status='ACTIVE' AND task_fence=?",(task,token)).fetchone()[0]
                stale=c.execute("SELECT count(*) FROM claim WHERE task_id=? AND status='ACTIVE' AND task_fence<?",(task,token)).fetchone()[0]
                future=c.execute("SELECT count(*) FROM claim WHERE task_id=? AND status='ACTIVE' AND task_fence>?",(task,token)).fetchone()[0]
                if (invariant,stale,future)!=(1,0,0): raise RECError("STORE_CORRUPT")
                c.execute("COMMIT")
                return {"claim_id":claim,"task_fence":token,"grant_version":g["version"],"lease_until_ms":lease_until}
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
    def _claim_transition(self,claim,owner,actor,fence,revision,now,new_lease=None,release=False):
        claim,owner,actor=map(ident,(claim,owner,actor)); fence,revision,now=map(integer,(fence,revision,now))
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                r=c.execute("SELECT * FROM claim WHERE claim_id=?",(claim,)).fetchone()
                if not r or r["status"]!="ACTIVE": raise RECError("TERMINAL_CLAIM")
                if r["owner_id"]!=owner or r["actor_id"]!=actor or not self._delegated(c,actor,owner): raise RECError("DENIED_OWNER")
                if r["task_fence"]!=fence: raise RECError("STALE_FENCE")
                if r["lease_revision"]!=revision: raise RECError("STALE_REVISION")
                g=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id=?",(actor,)).fetchone()
                if not g or not g["active"] or g["version"]!=r["grant_version"]: raise RECError("DENIED_REVOKED")
                if now>=r["lease_until_ms"]:
                    c.execute("UPDATE claim SET status='EXPIRED' WHERE claim_id=?",(claim,)); c.execute("COMMIT"); raise RECError("EXPIRED")
                if release: c.execute("UPDATE claim SET status='RELEASED' WHERE claim_id=?",(claim,)); c.execute("COMMIT"); return None
                new_lease=integer(new_lease)
                if new_lease<=r["lease_until_ms"] or new_lease<=now: raise RECError("INVALID_EXTENSION")
                if revision>=MAX_I64: raise RECError("EPOCH_OVERFLOW")
                v=revision+1; c.execute("UPDATE claim SET lease_until_ms=?,lease_revision=? WHERE claim_id=? AND lease_revision=?",(new_lease,v,claim,revision)); c.execute("COMMIT"); return v
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
    def renew_claim(self,*args): return self._claim_transition(*args)
    def release_claim(self,*args): return self._claim_transition(*args,release=True)
    def create_attempt(self,attempt,claim,now):
        attempt,claim=ident(attempt),ident(claim); now=integer(now)
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                q=c.execute("SELECT * FROM claim WHERE claim_id=?",(claim,)).fetchone()
                if not q or q["status"]!="ACTIVE" or now>=q["lease_until_ms"]: raise RECError("CLAIM_INELIGIBLE")
                if not self._delegated(c,q["actor_id"],q["owner_id"]): raise RECError("DENIED_OWNER")
                g=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id=?",(q["actor_id"],)).fetchone()
                f=c.execute("SELECT current_fence FROM task_fence WHERE task_id=?",(q["task_id"],)).fetchone()
                t=c.execute("SELECT state FROM task_snapshot WHERE task_id=?",(q["task_id"],)).fetchone()
                s=c.execute("SELECT state FROM segment_snapshot WHERE segment_id=?",(q["segment_id"],)).fetchone()
                if not g or not g["active"] or g["version"]!=q["grant_version"]: raise RECError("DENIED_REVOKED")
                if f["current_fence"]!=q["task_fence"]: raise RECError("STALE_FENCE")
                if t["state"]!="ACTIVE" or s["state"] not in ("CLAIMED","IN_PROGRESS"): raise RECError("DENIED_TASK")
                c.execute("INSERT INTO run_attempt VALUES(?,?,?,?,?,?,'CLAIMED')",(attempt,claim,q["task_id"],q["segment_id"],q["actor_id"],q["owner_id"])); c.execute("COMMIT")
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
    def start_attempt(self,attempt,now):
        attempt,now=ident(attempt),integer(now)
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                a=c.execute("SELECT * FROM run_attempt WHERE attempt_id=?",(attempt,)).fetchone()
                if not a or a["status"]!="CLAIMED": raise RECError("INVALID_TRANSITION")
                q=c.execute("SELECT * FROM claim WHERE claim_id=?",(a["claim_id"],)).fetchone()
                g=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id=?",(a["actor_id"],)).fetchone()
                f=c.execute("SELECT current_fence FROM task_fence WHERE task_id=?",(a["task_id"],)).fetchone()
                t=c.execute("SELECT state FROM task_snapshot WHERE task_id=?",(a["task_id"],)).fetchone()
                s=c.execute("SELECT state FROM segment_snapshot WHERE segment_id=?",(a["segment_id"],)).fetchone()
                if not q or q["status"]!="ACTIVE" or now>=q["lease_until_ms"]: raise RECError("EXPIRED")
                if not self._delegated(c,a["actor_id"],a["owner_id"]): raise RECError("DENIED_OWNER")
                if not g or not g["active"] or g["version"]!=q["grant_version"]: raise RECError("DENIED_REVOKED")
                if f["current_fence"]!=q["task_fence"]: raise RECError("STALE_FENCE")
                if t["state"]!="ACTIVE" or s["state"] not in ("CLAIMED","IN_PROGRESS"): raise RECError("DENIED_TASK")
                c.execute("UPDATE run_attempt SET status='RUNNING' WHERE attempt_id=?",(attempt,)); c.execute("COMMIT")
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
    def _replay_gate(self,c,a):
        g=c.execute("SELECT active FROM grant_fixture WHERE actor_id=?",(a["actor_id"],)).fetchone()
        if not g or not g["active"]: raise RECError("DENIED_REVOKED")
        if not self._delegated(c,a["actor_id"],a["owner_id"]): raise RECError("DENIED_OWNER")
    def _effect_gate(self,c,a,now,scope,operation,idem_key):
        q=c.execute("SELECT * FROM claim WHERE claim_id=?",(a["claim_id"],)).fetchone()
        g=c.execute("SELECT active,version FROM grant_fixture WHERE actor_id=?",(a["actor_id"],)).fetchone()
        f=c.execute("SELECT current_fence FROM task_fence WHERE task_id=?",(a["task_id"],)).fetchone()
        t=c.execute("SELECT state FROM task_snapshot WHERE task_id=?",(a["task_id"],)).fetchone()
        s=c.execute("SELECT task_id,state FROM segment_snapshot WHERE segment_id=?",(a["segment_id"],)).fetchone()
        if not q or q["status"]!="ACTIVE": raise RECError("CLAIM_INELIGIBLE")
        if (q["task_id"]!=a["task_id"] or q["segment_id"]!=a["segment_id"] or
            q["owner_id"]!=a["owner_id"] or q["actor_id"]!=a["actor_id"]):
            raise RECError("INVALID_REFERENCE")
        if not self._delegated(c,a["actor_id"],a["owner_id"]): raise RECError("DENIED_OWNER")
        if not g or not g["active"] or g["version"]!=q["grant_version"]: raise RECError("DENIED_REVOKED")
        if f["current_fence"]!=q["task_fence"]: raise RECError("STALE_FENCE")
        if now>=q["lease_until_ms"]: raise RECError("EXPIRED")
        if t["state"]!="ACTIVE" or s["task_id"]!=a["task_id"] or s["state"] not in ("CLAIMED","IN_PROGRESS"): raise RECError("DENIED_TASK")
        snap=c.execute("SELECT * FROM l1_snapshot_fixture WHERE singleton=1").fetchone()
        if not snap: raise RECError("L1_STATE_UNAVAILABLE")
        age=now-snap["observed_at_ms"]
        if age<0 or age>self.max_l1_snapshot_age_ms: raise RECError("L1_SNAPSHOT_STALE")
        expected={"stream_id":snap["stream_id"],"sequence":snap["sequence"],"event_id":snap["event_id"],"event_hash":snap["event_hash"],"task_id":snap["task_id"],"segment_id":snap["segment_id"],"task_state":snap["task_state"],"segment_state":snap["segment_state"],"run_status":snap["run_status"],"attempt_id":snap["attempt_id"],"scope":snap["scope"],"operation":snap["operation"],"idem_key":snap["idem_key"],"observed_at_ms":snap["observed_at_ms"],"semantic_valid":bool(snap["semantic_valid"])}
        try:
            parsed=json.loads(snap["snapshot_json"])
            if canon(parsed)!=snap["snapshot_json"] or hashlib.sha256(snap["snapshot_json"].encode()).hexdigest()!=snap["snapshot_digest"] or parsed!=expected:
                raise RECError("L1_STATE_INVALID")
        except (TypeError,ValueError,json.JSONDecodeError):
            raise RECError("L1_STATE_INVALID")
        if (not snap["semantic_valid"] or snap["task_state"]!="ACTIVE" or snap["segment_state"]!="IN_PROGRESS" or snap["run_status"]!="RUNNING" or
            snap["task_id"]!=a["task_id"] or snap["segment_id"]!=a["segment_id"] or snap["attempt_id"]!=a["attempt_id"] or
            snap["scope"]!=scope or snap["operation"]!=operation or snap["idem_key"]!=idem_key):
            raise RECError("L1_STATE_INVALID")
        checkpoint=c.execute("SELECT * FROM l1_stream_checkpoint WHERE stream_id=?",(snap["stream_id"],)).fetchone()
        if checkpoint:
            if snap["sequence"]<checkpoint["sequence"]: raise RECError("L1_REVISION_REGRESSION")
            if snap["sequence"]==checkpoint["sequence"] and (snap["event_id"]!=checkpoint["event_id"] or snap["event_hash"]!=checkpoint["event_hash"] or snap["snapshot_digest"]!=checkpoint["snapshot_digest"]):
                raise RECError("L1_STATE_INVALID")
            if snap["sequence"]>checkpoint["sequence"]:
                c.execute("UPDATE l1_stream_checkpoint SET sequence=?,event_id=?,event_hash=?,snapshot_digest=? WHERE stream_id=?",(snap["sequence"],snap["event_id"],snap["event_hash"],snap["snapshot_digest"],snap["stream_id"]))
        else:
            c.execute("INSERT INTO l1_stream_checkpoint VALUES(?,?,?,?,?)",(snap["stream_id"],snap["sequence"],snap["event_id"],snap["event_hash"],snap["snapshot_digest"]))
    def apply_effect(self,attempt,scope,operation,idem_key,payload,now):
        attempt,scope,operation,idem_key=map(ident,(attempt,scope,operation,idem_key)); now=integer(now)
        body=canon(payload); dg=hashlib.sha256(body.encode()).hexdigest()
        rejected=None
        with self.session() as c:
            c.execute("BEGIN IMMEDIATE")
            try:
                a=c.execute("SELECT * FROM run_attempt WHERE attempt_id=?",(attempt,)).fetchone()
                if not a or a["status"]!="RUNNING": raise RECError("INVALID_TRANSITION")
                key=(scope,a["task_id"],a["segment_id"],a["actor_id"],operation,idem_key)
                old=c.execute("SELECT * FROM idempotency WHERE scope=? AND task_id=? AND segment_id=? AND actor_id=? AND operation=? AND idem_key=?",key).fetchone()
                if old:
                    if old["request_digest"]!=dg: raise RECError("CONFLICT")
                    if old["state"]=="UNKNOWN": raise RECError("RECONCILIATION_REQUIRED")
                    if old["state"]=="RESERVED": raise RECError("STORE_CORRUPT")
                    if old["state"]=="REJECTED": raise RECError("REJECTED")
                    if old["state"]=="APPLIED":
                        effect=c.execute("SELECT * FROM local_effect WHERE idem_id=?",(old["id"],)).fetchone()
                        if not effect or effect["request_digest"]!=dg or not old["receipt"]:
                            raise RECError("STORE_CORRUPT")
                        self._replay_gate(c,a); receipt=json.loads(old["receipt"])
                        c.execute("COMMIT")
                        return {"code":"REPLAY_EXISTING_RECEIPT","receipt":receipt,"effect_created":False}
                    raise RECError("STORE_CORRUPT")
                try:
                    self._effect_gate(c,a,now,scope,operation,idem_key)
                except RECError as e:
                    c.execute("INSERT INTO idempotency(scope,task_id,segment_id,actor_id,operation,idem_key,request_digest,state) VALUES(?,?,?,?,?,?,?,'REJECTED')",(*key,dg))
                    try:
                        c.execute("COMMIT")
                    except sqlite3.Error as commit_error:
                        if c.in_transaction: c.execute("ROLLBACK")
                        raise RECError("RECONCILIATION_REQUIRED") from commit_error
                    rejected=e
                else:
                    idem=c.execute("INSERT INTO idempotency(scope,task_id,segment_id,actor_id,operation,idem_key,request_digest,state) VALUES(?,?,?,?,?,?,?,'RESERVED')",(*key,dg)).lastrowid
                    receipt={"receipt_id":f"local:{idem}","request_digest":dg,"task_id":a["task_id"],"segment_id":a["segment_id"],"actor_id":a["actor_id"],"operation":operation}
                    c.execute("INSERT INTO local_effect(idem_id,task_id,segment_id,actor_id,operation,request_digest,payload_json,applied_at_ms) VALUES(?,?,?,?,?,?,?,?)",(idem,a["task_id"],a["segment_id"],a["actor_id"],operation,dg,body,now))
                    c.execute("UPDATE idempotency SET state='APPLIED',receipt=? WHERE id=? AND state='RESERVED'",(canon(receipt),idem))
                    if c.execute("SELECT changes()").fetchone()[0]!=1: raise RECError("STORE_CORRUPT")
                    try:
                        c.execute("COMMIT")
                    except sqlite3.Error as commit_error:
                        if c.in_transaction: c.execute("ROLLBACK")
                        raise RECError("RECONCILIATION_REQUIRED") from commit_error
                    return {"code":"EFFECT_APPLIED","receipt":receipt,"effect_created":True}
            except:
                if c.in_transaction: c.execute("ROLLBACK")
                raise
        if rejected is not None:
            raise rejected
        raise RECError("RECONCILIATION_REQUIRED")

    def reconcile(self,scope,task,segment,actor,operation,key,payload):
        """Reconcile only from a freshly opened, verified authoritative SQLite store.

        Absence is retry-authorizing only after integrity, FK, database-identity,
        and same-transaction stable-key/effect checks all succeed.
        """
        vals=tuple(map(ident,(scope,task,segment,actor,operation,key))); dg=digest(payload)
        c=None
        try:
            c=self.connect()
            c.execute("BEGIN IMMEDIATE")
            dbs=c.execute("PRAGMA database_list").fetchall()
            main=next((r["file"] for r in dbs if r["name"]=="main"),None)
            if not main or os.path.realpath(main)!=os.path.realpath(self.path):
                raise RECError("RECONCILIATION_REQUIRED")
            integrity=[r[0] for r in c.execute("PRAGMA integrity_check").fetchall()]
            if integrity!=["ok"]:
                raise RECError("RECONCILIATION_REQUIRED")
            fk_violations=c.execute("PRAGMA foreign_key_check").fetchall()
            if fk_violations:
                raise RECError("RECONCILIATION_REQUIRED")
            r=c.execute("SELECT * FROM idempotency WHERE scope=? AND task_id=? AND segment_id=? AND actor_id=? AND operation=? AND idem_key=?",vals).fetchone()
            if r:
                if r["request_digest"]!=dg:
                    raise RECError("CONFLICT")
                effects=c.execute("SELECT * FROM local_effect WHERE idem_id=?",(r["id"],)).fetchall()
                if r["state"]=="RESERVED":
                    raise RECError("STORE_CORRUPT")
                if r["state"]=="UNKNOWN":
                    raise RECError("RECONCILIATION_REQUIRED")
                if r["state"]=="APPLIED":
                    if len(effects)!=1 or effects[0]["request_digest"]!=dg:
                        raise RECError("STORE_CORRUPT")
                    e=effects[0]
                    if (e["task_id"],e["segment_id"],e["actor_id"],e["operation"])!=(task,segment,actor,operation):
                        raise RECError("STORE_CORRUPT")
                    try:
                        stored_payload=json.loads(e["payload_json"])
                        receipt=json.loads(r["receipt"]) if r["receipt"] else None
                        if (canon(stored_payload)!=e["payload_json"] or digest(stored_payload)!=dg or
                            not receipt or canon(receipt)!=r["receipt"] or receipt.get("request_digest")!=dg or
                            receipt.get("task_id")!=task or receipt.get("segment_id")!=segment or
                            receipt.get("actor_id")!=actor or receipt.get("operation")!=operation):
                            raise RECError("STORE_CORRUPT")
                    except (TypeError,ValueError,json.JSONDecodeError,AttributeError):
                        raise RECError("STORE_CORRUPT")
                    c.execute("COMMIT")
                    return {"state":"APPLIED","receipt":receipt,"evidence":{"integrity_check":"ok","foreign_key_check":"clean","authoritative_db":"verified"}}
                if r["state"]=="REJECTED":
                    if effects or r["receipt"] is not None:
                        raise RECError("STORE_CORRUPT")
                    c.execute("COMMIT")
                    return {"state":"REJECTED","resolution":"KEY_CONSUMED"}
                raise RECError("STORE_CORRUPT")
            # Absence alone is not proof. Check for a matching orphan/mismatched
            # local effect in the same authoritative, integrity-verified snapshot.
            orphan=c.execute("SELECT count(*) FROM local_effect WHERE task_id=? AND segment_id=? AND actor_id=? AND operation=?",(task,segment,actor,operation)).fetchone()[0]
            if orphan:
                raise RECError("STORE_CORRUPT")
            c.execute("COMMIT")
            return {"state":"NOT_COMMITTED_VERIFIED","resolution":"RETRY_ALLOWED_AFTER_FRESH_GATE_REVALIDATION",
                    "evidence":{"integrity_check":"ok","foreign_key_check":"clean","authoritative_db":"verified",
                                "stable_key":"absent","matching_effect":"absent","transaction":"BEGIN IMMEDIATE snapshot"}}
        except RECError as e:
            if c is not None and c.in_transaction:
                try: c.execute("ROLLBACK")
                except sqlite3.Error: pass
            if e.code in ("CONFLICT","STORE_CORRUPT"):
                raise
            return {"state":"UNKNOWN","resolution":"RECONCILIATION_REQUIRED","reason":e.code}
        except (sqlite3.Error,OSError):
            if c is not None and c.in_transaction:
                try: c.execute("ROLLBACK")
                except sqlite3.Error: pass
            return {"state":"UNKNOWN","resolution":"RECONCILIATION_REQUIRED","reason":"AUTHORITATIVE_STORE_UNVERIFIED"}
        finally:
            if c is not None:
                try: c.close()
                except sqlite3.Error: pass
