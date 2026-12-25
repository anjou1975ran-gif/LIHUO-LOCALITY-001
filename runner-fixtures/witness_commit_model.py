"""Abstract commit protocol model for RANACE External Witness.
TEST_FIXTURE_ONLY: models proposed transaction semantics; not production code.
"""
from __future__ import annotations
import hashlib, json, sqlite3, threading, time
from pathlib import Path

class ProtocolConflict(RuntimeError): pass
class ProtocolHold(RuntimeError): pass

def canon(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()

class MemoryIndependentAnchor:
    """Deterministic test double. Not an independently operated trust domain."""
    def __init__(self):
        self.lock=threading.RLock(); self.records={}; self.instances={}; self.migration_authorizations={}; self.available=True
    def append_once(self, subject, sequence, leaf_digest):
        with self.lock:
            if not self.available: raise ProtocolHold("ANCHOR_UNAVAILABLE")
            key=(subject,sequence)
            old=self.records.get(key)
            if old is not None and old != leaf_digest:
                raise ProtocolConflict("ANCHOR_FORK_CONFLICT")
            self.records[key]=leaf_digest
            return hashlib.sha256(canon({"subject":subject,"sequence":sequence,"leaf":leaf_digest})).hexdigest()
    def subject_head(self,subject):
        with self.lock:
            rows=[(seq,digest) for (sub,seq),digest in self.records.items() if sub==subject]
            return max(rows,key=lambda item:item[0]) if rows else (0,None)
    def authorize_instance_migration(self,subject,predecessor,successor,next_epoch,checkpoint,authorization_id):
        """Fixture representation of a separately issued, one-use migration authorization."""
        with self.lock:
            current=self.instances.get(subject)
            head=self.subject_head(subject)
            expected={"sequence":head[0],"leaf_digest":head[1]}
            if (not current or predecessor!=current["instance_id"] or
                next_epoch!=current["epoch"]+1 or checkpoint!=expected or not authorization_id):
                raise ProtocolHold("INSTANCE_MIGRATION_AUTHORIZATION_INVALID")
            self.migration_authorizations[authorization_id]={
                "subject":subject,"predecessor":predecessor,"successor":successor,
                "epoch":next_epoch,"checkpoint":checkpoint}
            return authorization_id
    def register_instance(self,subject,instance_id,epoch=0,*,predecessor=None,checkpoint=None,authorization_id=None):
        with self.lock:
            current=self.instances.get(subject)
            if current is None:
                if epoch!=0 or predecessor is not None or checkpoint is not None:
                    raise ProtocolConflict("INSTANCE_BOOTSTRAP_INVALID")
                self.instances[subject]={"instance_id":instance_id,"epoch":0,"checkpoint":None}
                return dict(self.instances[subject])
            grant=self.migration_authorizations.get(authorization_id)
            expected={"subject":subject,"predecessor":predecessor,"successor":instance_id,
                      "epoch":epoch,"checkpoint":checkpoint}
            if not grant or grant!=expected or predecessor!=current["instance_id"] or epoch!=current["epoch"]+1:
                raise ProtocolHold("INSTANCE_MIGRATION_UNAUTHORIZED")
            head=self.subject_head(subject)
            if checkpoint!={"sequence":head[0],"leaf_digest":head[1]}:
                raise ProtocolHold("INSTANCE_MIGRATION_CHECKPOINT_MISMATCH")
            del self.migration_authorizations[authorization_id]
            self.instances[subject]={"instance_id":instance_id,"epoch":epoch,"checkpoint":checkpoint}
            return dict(self.instances[subject])
    def current_instance(self,subject):
        with self.lock:
            current=self.instances.get(subject)
            return dict(current) if current else None
    def validate_instance(self,subject,instance_id,epoch):
        with self.lock:
            current=self.instances.get(subject)
            if not current or (current["instance_id"],current["epoch"])!=(instance_id,epoch):
                raise ProtocolHold("WITNESS_INSTANCE_IDENTITY_MISMATCH")
            return True

class WitnessCommitModel:
    def __init__(self,path,anchor,registrations=None):
        self.path=Path(path); self.anchor=anchor; self.registrations=registrations or {}
        self.lock=threading.RLock()
        with self.db() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS subject_state(subject TEXT PRIMARY KEY, next_seq INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS challenge(id TEXT PRIMARY KEY, nonce TEXT NOT NULL, submitter TEXT NOT NULL,
              subject TEXT NOT NULL, scope TEXT NOT NULL, expires INTEGER NOT NULL, consumed INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS event(subject TEXT NOT NULL, seq INTEGER NOT NULL, submitter TEXT NOT NULL,
              scope TEXT NOT NULL, envelope_id TEXT NOT NULL, request_digest TEXT NOT NULL, leaf_digest TEXT NOT NULL,
              payload BLOB NOT NULL, anchor_receipt TEXT, status TEXT NOT NULL,
              PRIMARY KEY(subject,seq));
            CREATE TABLE IF NOT EXISTS idem(submitter TEXT NOT NULL, subject TEXT NOT NULL, envelope_id TEXT NOT NULL,
              request_digest TEXT NOT NULL, event_subject TEXT, event_seq INTEGER,
              witness_instance_id TEXT NOT NULL, witness_epoch INTEGER NOT NULL,
              PRIMARY KEY(submitter,subject,envelope_id));
            CREATE TABLE IF NOT EXISTS recovery_state(subject TEXT PRIMARY KEY, status TEXT NOT NULL, reason TEXT);
            CREATE TABLE IF NOT EXISTS witness_identity(subject TEXT PRIMARY KEY, instance_id TEXT NOT NULL,
              epoch INTEGER NOT NULL, predecessor TEXT, checkpoint_sequence INTEGER, checkpoint_leaf TEXT);
            """)
    def db(self):
        c=sqlite3.connect(self.path,timeout=10,isolation_level=None,check_same_thread=False)
        c.execute("PRAGMA journal_mode=DELETE"); c.execute("PRAGMA synchronous=FULL")
        return c
    def startup_reconcile(self,subject):
        """Compare local identity and event head with Anchor before accepting work."""
        with self.db() as c:
            identity=c.execute("SELECT instance_id,epoch FROM witness_identity WHERE subject=?",(subject,)).fetchone()
            state=c.execute("SELECT next_seq FROM subject_state WHERE subject=?",(subject,)).fetchone()
        if not identity:
            raise ProtocolHold("RECOVERY_HOLD:LOCAL_WITNESS_IDENTITY_MISSING")
        try:
            self.anchor.validate_instance(subject,identity[0],identity[1])
        except ProtocolHold:
            with self.db() as c:
                c.execute("INSERT INTO recovery_state VALUES(?,?,?) ON CONFLICT(subject) DO UPDATE SET status=excluded.status,reason=excluded.reason",
                          (subject,"RECOVERY_HOLD","WITNESS_INSTANCE_IDENTITY_MISMATCH"))
            raise ProtocolHold("RECOVERY_HOLD:WITNESS_INSTANCE_IDENTITY_MISMATCH")
        with self.db() as c:
            state=c.execute("SELECT next_seq FROM subject_state WHERE subject=?",(subject,)).fetchone()
            if not state: raise ProtocolHold("LOCAL_SUBJECT_STATE_MISSING")
            local_seq=state[0]-1
            local=c.execute("SELECT leaf_digest,status FROM event WHERE subject=? AND seq=?",
                            (subject,local_seq)).fetchone() if local_seq else None
        anchor_seq,anchor_digest=self.anchor.subject_head(subject)
        reason=None
        if anchor_seq>local_seq:
            reason="ANCHOR_AHEAD_OF_LOCAL"
        elif anchor_seq==local_seq and anchor_seq>0 and (not local or local[0]!=anchor_digest):
            reason="LOCAL_ANCHOR_HEAD_MISMATCH"
        elif local_seq>anchor_seq:
            reason="LOCAL_AHEAD_PENDING_ANCHOR"
        with self.db() as c:
            if reason:
                c.execute("INSERT INTO recovery_state VALUES(?,?,?) ON CONFLICT(subject) DO UPDATE SET status=excluded.status,reason=excluded.reason",
                          (subject,"RECOVERY_HOLD",reason))
                raise ProtocolHold("RECOVERY_HOLD:"+reason)
            c.execute("INSERT INTO recovery_state VALUES(?,?,NULL) ON CONFLICT(subject) DO UPDATE SET status=excluded.status,reason=NULL",
                      (subject,"ACTIVE"))
        return {"subject":subject,"status":"ACTIVE","sequence":local_seq,"anchor_sequence":anchor_seq}
    def recovery_status(self,subject):
        with self.db() as c:
            row=c.execute("SELECT status,reason FROM recovery_state WHERE subject=?",(subject,)).fetchone()
        return {"status":row[0],"reason":row[1]} if row else {"status":"UNRECONCILED","reason":None}
    def register_subject(self,subject,submitter,scopes,instance_id="witness-instance-default",epoch=0):
        self.registrations[(submitter,subject)]=set(scopes)
        current=self.anchor.current_instance(subject)
        if current is None:
            self.anchor.register_instance(subject,instance_id,epoch)
        elif (current["instance_id"],current["epoch"])!=(instance_id,epoch):
            raise ProtocolHold("WITNESS_INSTANCE_IDENTITY_MISMATCH")
        with self.db() as c:
            c.execute("INSERT OR IGNORE INTO subject_state VALUES(?,1)",(subject,))
            c.execute("INSERT OR IGNORE INTO witness_identity(subject,instance_id,epoch) VALUES(?,?,?)",
                      (subject,instance_id,epoch))
    def migrate_instance(self,subject,new_instance_id,authorization_id):
        with self.db() as c:
            row=c.execute("SELECT instance_id,epoch FROM witness_identity WHERE subject=?",(subject,)).fetchone()
            state=c.execute("SELECT next_seq FROM subject_state WHERE subject=?",(subject,)).fetchone()
            seq=state[0]-1 if state else 0
            event=c.execute("SELECT leaf_digest FROM event WHERE subject=? AND seq=?",(subject,seq)).fetchone() if seq else None
        if not row or not state:
            raise ProtocolHold("LOCAL_WITNESS_IDENTITY_MISSING")
        checkpoint={"sequence":seq,"leaf_digest":event[0] if event else None}
        self.anchor.authorize_instance_migration(subject,row[0],new_instance_id,row[1]+1,
                                                 checkpoint,authorization_id)
        migrated=self.anchor.register_instance(subject,new_instance_id,row[1]+1,
            predecessor=row[0],checkpoint=checkpoint,authorization_id=authorization_id)
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            c.execute("UPDATE witness_identity SET instance_id=?,epoch=?,predecessor=?,checkpoint_sequence=?,checkpoint_leaf=? WHERE subject=?",
                      (migrated["instance_id"],migrated["epoch"],row[0],seq,checkpoint["leaf_digest"],subject))
            c.execute("COMMIT")
        return migrated
    def issue_challenge(self,cid,nonce,submitter,subject,scope,ttl=60):
        if scope not in self.registrations.get((submitter,subject),set()):
            raise ProtocolConflict("SUBMITTER_SCOPE_NOT_REGISTERED")
        with self.db() as c:
            c.execute("INSERT INTO challenge VALUES(?,?,?,?,?,?,0)",(cid,nonce,submitter,subject,scope,time.time_ns()+ttl*10**9))
    def submit(self,*,cid,nonce,submitter,subject,scope,envelope_id,payload,
               event_type="EVIDENCE",schema_id="ranace.evidence",schema_version="1",
               failpoint=None):
        payload=bytes(payload)
        with self.db() as identity_db:
            identity=identity_db.execute("SELECT instance_id,epoch FROM witness_identity WHERE subject=?",(subject,)).fetchone()
        if not identity:
            raise ProtocolHold("LOCAL_WITNESS_IDENTITY_MISSING")
        instance_id,instance_epoch=identity
        self.anchor.validate_instance(subject,instance_id,instance_epoch)
        payload_digest=hashlib.sha256(payload).hexdigest()
        immutable_request={
            "protocol":"RANACE-EWA-INGEST-REQUEST-V0.1",
            "submitter":submitter,"subject":subject,"scope":scope,
            "witness_instance_id":instance_id,"witness_epoch":instance_epoch,
            "envelope_id":envelope_id,"challenge_id":cid,
            "challenge_nonce_digest":hashlib.sha256(nonce.encode()).hexdigest(),
            "event_type":event_type,
            "schema_id":schema_id,"schema_version":schema_version,
            "digest_algorithm":"sha-256","payload_digest":payload_digest,
            "payload_length":len(payload),
        }
        def digest_for(instance,epoch):
            request=dict(immutable_request)
            request["witness_instance_id"]=instance
            request["witness_epoch"]=epoch
            return hashlib.sha256(
                b"RANACE-EWA-REQUEST-DIGEST-V0.1\x00"+canon(request)
            ).hexdigest()
        request_digest=digest_for(instance_id,instance_epoch)
        idem_key=(submitter,subject,envelope_id)
        with self.lock, self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            old=c.execute("SELECT request_digest,event_subject,event_seq,witness_instance_id,witness_epoch FROM idem WHERE submitter=? AND subject=? AND envelope_id=?",idem_key).fetchone()
            if old:
                # A retry after an authorized epoch migration is checked against the original
                # identity bound to this idempotency record, never reinterpreted as a new-epoch event.
                original_request_digest=digest_for(old[3],old[4])
                if old[0] != original_request_digest: raise ProtocolConflict("IDEMPOTENCY_KEY_REBOUND")
                row=c.execute("SELECT leaf_digest,anchor_receipt,status FROM event WHERE subject=? AND seq=?",(old[1],old[2])).fetchone()
                leaf,anchor_receipt,status=row
                c.execute("COMMIT")
                if status != "ANCHORED":
                    anchor_receipt=self._anchor_and_mark(subject,old[2],leaf)
                return self._receipt(subject,old[2],leaf,anchor_receipt,old[3],old[4])
            ch=c.execute("SELECT nonce,submitter,subject,scope,expires,consumed FROM challenge WHERE id=?",(cid,)).fetchone()
            if not ch or ch[0]!=nonce or ch[1:4]!=(submitter,subject,scope) or ch[4] < time.time_ns() or ch[5]:
                raise ProtocolConflict("CHALLENGE_INVALID_OR_CONSUMED")
            if scope not in self.registrations.get((submitter,subject),set()):
                raise ProtocolConflict("SUBMITTER_SCOPE_NOT_REGISTERED")
            seq=c.execute("SELECT next_seq FROM subject_state WHERE subject=?",(subject,)).fetchone()[0]
            # Revalidate immediately before local event commit; identity is part of the leaf commitment.
            self.anchor.validate_instance(subject,instance_id,instance_epoch)
            leaf=hashlib.sha256(canon({"subject":subject,"sequence":seq,"submitter":submitter,
                "scope":scope,"envelope_id":envelope_id,"request_digest":request_digest,
                "witness_instance_id":instance_id,"witness_epoch":instance_epoch})).hexdigest()
            c.execute("INSERT INTO idem VALUES(?,?,?,?,?,?,?,?)",
                      (submitter,subject,envelope_id,request_digest,subject,seq,instance_id,instance_epoch))
            c.execute("INSERT INTO event VALUES(?,?,?,?,?,?,?,?,NULL,'PENDING_ANCHOR')",
                (subject,seq,submitter,scope,envelope_id,request_digest,leaf,payload))
            c.execute("UPDATE subject_state SET next_seq=? WHERE subject=?",(seq+1,subject))
            c.execute("UPDATE challenge SET consumed=1 WHERE id=? AND consumed=0",(cid,))
            if failpoint=="before_commit": raise RuntimeError("INJECTED_PRECOMMIT_CRASH")
            c.execute("COMMIT")
        # Anchor is deliberately outside the local DB transaction; until it succeeds no success receipt is returned.
        if failpoint=="after_local_commit": raise RuntimeError("INJECTED_RESPONSE_LOSS_AFTER_LOCAL_COMMIT")
        anchor_receipt=self._anchor_and_mark(subject,seq,leaf)
        return self._receipt(subject,seq,leaf,anchor_receipt)
    def _anchor_and_mark(self,subject,seq,leaf):
        anchor_receipt=self.anchor.append_once(subject,seq,leaf)
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            row=c.execute("SELECT leaf_digest,anchor_receipt FROM event WHERE subject=? AND seq=?",(subject,seq)).fetchone()
            if not row or row[0]!=leaf: raise ProtocolHold("LOCAL_EVENT_MISMATCH")
            if row[1] is not None and row[1]!=anchor_receipt: raise ProtocolConflict("ANCHOR_RECEIPT_CONFLICT")
            c.execute("UPDATE event SET anchor_receipt=?,status='ANCHORED' WHERE subject=? AND seq=?",
                      (anchor_receipt,subject,seq))
            c.execute("COMMIT")
        return anchor_receipt
    def _receipt(self,subject,seq,leaf,anchor_receipt,instance_id=None,epoch=None):
        if instance_id is None or epoch is None:
            with self.db() as c:
                identity=c.execute("SELECT instance_id,epoch FROM witness_identity WHERE subject=?",(subject,)).fetchone()
            instance_id,epoch=identity
        return {"subject":subject,"sequence":seq,"leaf_digest":leaf,
                "witness_instance_id":instance_id,"witness_epoch":epoch,
                "anchor_receipt":anchor_receipt,"status":"EXTERNALLY_ANCHORED"}
