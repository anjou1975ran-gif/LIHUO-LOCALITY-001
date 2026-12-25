"""External Witness Authority HTTP prototype. TEST_FIXTURE_ONLY.
Separate-process prototype, not an independently operated trust domain.
"""
from __future__ import annotations
import argparse, base64, hashlib, json, secrets, sqlite3, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

DOMAIN = b"RANACE-EXTERNAL-WITNESS-V0.1\x00"
SUCCESSOR_DOMAIN = b"RANACE-INDEPENDENT-SUCCESSOR-AUTH-V1\x00"

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def public_fingerprint(public_key):
    raw = public_key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return hashlib.sha256(raw).hexdigest()

class AuthorityError(ValueError):
    pass



ANCHOR_DOMAIN=b"RANACE-TRUSTED-FLOOR-ANCHOR-V1\\x00"

class MonotonicFloorAnchor:
    """Separate-store signed monotonic anchor fixture; not a remote/WORM deployment."""
    def __init__(self,db_path,private_key,*,key_id="anchor-key-1",ttl_seconds=60):
        self.db_path=Path(db_path); self.private_key=private_key; self.key_id=key_id
        self.ttl_seconds=ttl_seconds
        self.db_path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=DELETE")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("""CREATE TABLE IF NOT EXISTS anchor_state(
                subject TEXT PRIMARY KEY, anchor_sequence INTEGER NOT NULL,
                floor_json TEXT NOT NULL, previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
                receipt_json TEXT NOT NULL, previous_floor_json TEXT)""")
            cols={row[1] for row in db.execute("PRAGMA table_info(anchor_state)").fetchall()}
            if "previous_floor_json" not in cols:
                db.execute("ALTER TABLE anchor_state ADD COLUMN previous_floor_json TEXT")

    def connect(self):
        return sqlite3.connect(self.db_path,timeout=10,isolation_level=None)

    @staticmethod
    def floor_hash(floor):
        return hashlib.sha256(b"RANACE-ANCHOR-FLOOR-V1\\x00"+canonical(TrustedFloorStore.validate_floor(floor))).hexdigest()

    def _receipt(self,subject,sequence,floor,previous,previous_floor,event_hash,challenge_nonce):
        if not isinstance(challenge_nonce,str) or not __import__("re").fullmatch("[0-9a-f]{64}",challenge_nonce):
            raise AuthorityError("ANCHOR_CHALLENGE_INVALID")
        now=time.time_ns()
        body={"subject":subject,"anchor_sequence":sequence,"floor":floor,
              "previous_floor":previous_floor,"previous_hash":previous,"event_hash":event_hash,
              "challenge_nonce":challenge_nonce,"issued_ns":now,
              "expires_ns":now+self.ttl_seconds*10**9,"key_id":self.key_id}
        return {"body":body,"signature":base64.b64encode(
            self.private_key.sign(ANCHOR_DOMAIN+canonical(body))).decode()}

    def commit(self,subject,floor,*,expected_previous=None,challenge_nonce=None):
        floor=TrustedFloorStore.validate_floor(floor)
        challenge_nonce=secrets.token_hex(32) if challenge_nonce is None else challenge_nonce
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row=db.execute("""SELECT anchor_sequence,floor_json,previous_hash,event_hash,previous_floor_json
                FROM anchor_state WHERE subject=?""",(subject,)).fetchone()
            if row:
                current=TrustedFloorStore.validate_floor(json.loads(row[1]))
                if expected_previous!=current:
                    raise AuthorityError("ANCHOR_CAS_CONFLICT")
                if floor["epoch"]<current["epoch"] or floor["authority_sequence"]<current["authority_sequence"]:
                    raise AuthorityError("ANCHOR_ROLLBACK_REJECTED")
                if floor["root_fingerprint"]!=current["root_fingerprint"]:
                    raise AuthorityError("ANCHOR_ROOT_SUBSTITUTION")
                if floor["epoch"]==current["epoch"] and floor!=current:
                    raise AuthorityError("ANCHOR_SAME_EPOCH_REWRITE")
                if floor==current:
                    sequence=row[0]; previous=row[2]; event_hash=row[3]
                    previous_floor=json.loads(row[4]) if row[4] else None
                    db.execute("COMMIT")
                    return self._receipt(subject,sequence,floor,previous,previous_floor,event_hash,challenge_nonce)
                sequence=row[0]+1; previous=row[3]; previous_floor=current
            else:
                if expected_previous is not None:
                    raise AuthorityError("ANCHOR_CAS_CONFLICT")
                sequence=0; previous="0"*64; previous_floor=None
            floor_json=canonical(floor).decode()
            previous_floor_json=canonical(previous_floor).decode() if previous_floor is not None else None
            event_hash=hashlib.sha256(b"RANACE-ANCHOR-EVENT-V1\\x00"+canonical({
                "subject":subject,"sequence":sequence,"floor":floor,"previous_hash":previous})).hexdigest()
            receipt=self._receipt(subject,sequence,floor,previous,previous_floor,event_hash,challenge_nonce)
            db.execute("""INSERT INTO anchor_state(subject,anchor_sequence,floor_json,previous_hash,event_hash,receipt_json,previous_floor_json)
                VALUES(?,?,?,?,?,?,?) ON CONFLICT(subject) DO UPDATE SET
                anchor_sequence=excluded.anchor_sequence,floor_json=excluded.floor_json,
                previous_hash=excluded.previous_hash,event_hash=excluded.event_hash,
                receipt_json=excluded.receipt_json,previous_floor_json=excluded.previous_floor_json""",
                (subject,sequence,floor_json,previous,event_hash,canonical(receipt).decode(),previous_floor_json))
            db.execute("COMMIT")
            return receipt

    def read_receipt(self,subject,*,challenge_nonce):
        with self.connect() as db:
            row=db.execute("""SELECT anchor_sequence,floor_json,previous_hash,event_hash,previous_floor_json
                FROM anchor_state WHERE subject=?""",(subject,)).fetchone()
        if not row: raise AuthorityError("ANCHOR_SUBJECT_UNKNOWN")
        previous_floor=TrustedFloorStore.validate_floor(json.loads(row[4])) if row[4] else None
        return self._receipt(subject,row[0],TrustedFloorStore.validate_floor(json.loads(row[1])),
                             row[2],previous_floor,row[3],challenge_nonce)


def verify_floor_anchor_receipt(receipt,*,public_key,expected_fingerprint,
                                expected_key_id,expected_subject,expected_local_floor,
                                expected_challenge_nonce,now_ns=None):
    try:
        body=receipt["body"]
        required={"subject","anchor_sequence","floor","previous_floor","previous_hash","event_hash",
                  "challenge_nonce","issued_ns","expires_ns","key_id"}
        if not isinstance(body,dict) or set(body)!=required: raise ValueError("ANCHOR_SCHEMA_INVALID")
        if public_fingerprint(public_key)!=expected_fingerprint: raise ValueError("ANCHOR_KEY_PIN_MISMATCH")
        if body["subject"]!=expected_subject or body["key_id"]!=expected_key_id: raise ValueError("ANCHOR_IDENTITY_MISMATCH")
        if body["challenge_nonce"]!=expected_challenge_nonce or not isinstance(expected_challenge_nonce,str):
            raise ValueError("ANCHOR_CHALLENGE_MISMATCH")
        now_ns=time.time_ns() if now_ns is None else now_ns
        if (type(body["issued_ns"]) is not int or type(body["expires_ns"]) is not int or
            not body["issued_ns"] <= now_ns < body["expires_ns"]):
            raise ValueError("ANCHOR_RECEIPT_STALE")
        if type(body["anchor_sequence"]) is not int or body["anchor_sequence"]<0: raise ValueError("ANCHOR_SEQUENCE_INVALID")
        floor=TrustedFloorStore.validate_floor(body["floor"])
        previous_floor=body["previous_floor"]
        if previous_floor is not None: TrustedFloorStore.validate_floor(previous_floor)
        if expected_local_floor is not None and floor!=expected_local_floor: raise ValueError("ANCHOR_LOCAL_FLOOR_MISMATCH")
        sig=base64.b64decode(receipt["signature"],validate=True)
        public_key.verify(sig,ANCHOR_DOMAIN+canonical(body))
        expected_event=hashlib.sha256(b"RANACE-ANCHOR-EVENT-V1\\x00"+canonical({
            "subject":expected_subject,"sequence":body["anchor_sequence"],"floor":floor,
            "previous_hash":body["previous_hash"]})).hexdigest()
        if expected_event!=body["event_hash"]: raise ValueError("ANCHOR_EVENT_HASH_INVALID")
        return body
    except Exception as exc:
        raise AuthorityError("ANCHOR_RECEIPT_INVALID") from exc


class TrustedFloorStore:
    """Client-side durable floor, stored separately from the Issuer database.

    This SQLite fixture protects against Issuer-only rollback, not rollback by an
    administrator who can restore or rewrite the client's floor database too.
    A remote/WORM monotonic anchor is still required for that stronger threat.
    """
    FIELDS={"epoch","authority_sequence","recovery_digest","root_fingerprint"}

    def __init__(self, db_path):
        self.db_path=Path(db_path)
        self.db_path.parent.mkdir(parents=True,exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=DELETE")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("""CREATE TABLE IF NOT EXISTS trusted_floor_state(
                subject TEXT PRIMARY KEY, floor_json TEXT NOT NULL, event_hash TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS trusted_floor_events(
                subject TEXT NOT NULL, event_index INTEGER NOT NULL, floor_json TEXT NOT NULL,
                previous_hash TEXT NOT NULL, event_hash TEXT NOT NULL,
                PRIMARY KEY(subject,event_index), UNIQUE(subject,event_hash))""")

    def connect(self):
        return sqlite3.connect(self.db_path,timeout=10,isolation_level=None)

    @classmethod
    def validate_floor(cls,floor):
        if not isinstance(floor,dict) or set(floor)!=cls.FIELDS:
            raise AuthorityError("TRUSTED_FLOOR_INVALID")
        if (type(floor["epoch"]) is not int or floor["epoch"]<0 or
            type(floor["authority_sequence"]) is not int or floor["authority_sequence"]<0 or
            not all(isinstance(floor[k],str) and __import__("re").fullmatch("[0-9a-f]{64}",floor[k])
                    for k in ("recovery_digest","root_fingerprint"))):
            raise AuthorityError("TRUSTED_FLOOR_INVALID")
        return dict(floor)

    @staticmethod
    def event_digest(subject,index,floor,previous_hash):
        payload={"subject":subject,"event_index":index,"floor":floor,"previous_hash":previous_hash}
        return hashlib.sha256(b"RANACE-TRUSTED-FLOOR-EVENT-V1\\x00"+canonical(payload)).hexdigest()

    def get(self,subject):
        with self.connect() as db:
            rows=db.execute("""SELECT event_index,floor_json,previous_hash,event_hash
                FROM trusted_floor_events WHERE subject=? ORDER BY event_index""",(subject,)).fetchall()
            state=db.execute("SELECT floor_json,event_hash FROM trusted_floor_state WHERE subject=?",(subject,)).fetchone()
        if not rows:
            if state:
                raise AuthorityError("TRUSTED_FLOOR_STATE_WITHOUT_EVENTS")
            return None
        previous="0"*64
        for index,(event_index,floor_json,prev,event_hash) in enumerate(rows):
            if event_index!=index or prev!=previous:
                raise AuthorityError("TRUSTED_FLOOR_CHAIN_INVALID")
            try: floor=self.validate_floor(json.loads(floor_json))
            except Exception as exc: raise AuthorityError("TRUSTED_FLOOR_CHAIN_INVALID") from exc
            expected=self.event_digest(subject,index,floor,previous)
            if expected!=event_hash:
                raise AuthorityError("TRUSTED_FLOOR_CHAIN_INVALID")
            previous=event_hash
        if not state or state!=(rows[-1][1],rows[-1][3]):
            raise AuthorityError("TRUSTED_FLOOR_POINTER_MISMATCH")
        return self.validate_floor(json.loads(state[0]))

    def get_event_index(self,subject):
        # get() validates the complete chain before exposing its sequence.
        if self.get(subject) is None:
            return -1
        with self.connect() as db:
            row=db.execute("SELECT MAX(event_index) FROM trusted_floor_events WHERE subject=?",(subject,)).fetchone()
        return row[0] if row and row[0] is not None else -1

    def commit_verified(self,subject,floor,*,expected_previous=None):
        """Persist a floor only after caller has verified the attestation/transition."""
        floor=self.validate_floor(floor)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            rows=db.execute("""SELECT event_index,floor_json,previous_hash,event_hash
                FROM trusted_floor_events WHERE subject=? ORDER BY event_index""",(subject,)).fetchall()
            state=db.execute("SELECT floor_json,event_hash FROM trusted_floor_state WHERE subject=?",(subject,)).fetchone()
            if rows:
                # Validate full chain before extending it.
                previous="0"*64
                for index,(event_index,floor_json,prev,event_hash) in enumerate(rows):
                    try: existing=self.validate_floor(json.loads(floor_json))
                    except Exception as exc: raise AuthorityError("TRUSTED_FLOOR_CHAIN_INVALID") from exc
                    if event_index!=index or prev!=previous or self.event_digest(subject,index,existing,previous)!=event_hash:
                        raise AuthorityError("TRUSTED_FLOOR_CHAIN_INVALID")
                    previous=event_hash
                current=self.validate_floor(json.loads(rows[-1][1]))
                if not state or state!=(rows[-1][1],rows[-1][3]):
                    raise AuthorityError("TRUSTED_FLOOR_POINTER_MISMATCH")
                if expected_previous is not None and current!=expected_previous:
                    raise AuthorityError("TRUSTED_FLOOR_CAS_CONFLICT")
                if floor["epoch"]<current["epoch"]:
                    raise AuthorityError("TRUSTED_FLOOR_ROLLBACK")
                if floor["authority_sequence"]<current["authority_sequence"]:
                    raise AuthorityError("TRUSTED_FLOOR_SEQUENCE_ROLLBACK")
                if floor["root_fingerprint"]!=current["root_fingerprint"]:
                    raise AuthorityError("TRUSTED_FLOOR_ROOT_SUBSTITUTION")
                if floor["epoch"]==current["epoch"]:
                    if floor["recovery_digest"]!=current["recovery_digest"]:
                        raise AuthorityError("TRUSTED_FLOOR_POLICY_REWRITE")
                    if floor["authority_sequence"]!=current["authority_sequence"]:
                        raise AuthorityError("TRUSTED_FLOOR_SEQUENCE_REWRITE")
                    db.execute("COMMIT")
                    return current
                index=len(rows)
            else:
                if state:
                    raise AuthorityError("TRUSTED_FLOOR_STATE_WITHOUT_EVENTS")
                if expected_previous is not None:
                    raise AuthorityError("TRUSTED_FLOOR_CAS_CONFLICT")
                index=0
            previous=rows[-1][3] if rows else "0"*64
            event_hash=self.event_digest(subject,index,floor,previous)
            floor_json=canonical(floor).decode()
            db.execute("INSERT INTO trusted_floor_events VALUES(?,?,?,?,?)",
                       (subject,index,floor_json,previous,event_hash))
            db.execute("""INSERT INTO trusted_floor_state(subject,floor_json,event_hash) VALUES(?,?,?)
                ON CONFLICT(subject) DO UPDATE SET floor_json=excluded.floor_json,event_hash=excluded.event_hash""",
                (subject,floor_json,event_hash))
            db.execute("COMMIT")
        return floor

class WitnessAuthority:
    def __init__(self, db_path, private_key, *, key_id="fixture-key-1", ttl_max=300):
        self.db_path = Path(db_path)
        self.private_key = private_key
        self.key_id = key_id
        self.ttl_max = ttl_max
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=DELETE")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("""CREATE TABLE IF NOT EXISTS authority_state(
                subject TEXT PRIMARY KEY, epoch INTEGER NOT NULL,
                recovery_digest TEXT NOT NULL, root_fingerprint TEXT NOT NULL,
                sequence INTEGER NOT NULL, status TEXT NOT NULL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS challenges(
                challenge_id TEXT PRIMARY KEY, nonce TEXT NOT NULL UNIQUE,
                subject TEXT NOT NULL, scope TEXT NOT NULL,
                issued_ns INTEGER NOT NULL, expires_ns INTEGER NOT NULL,
                response_json TEXT, issued_epoch INTEGER NOT NULL DEFAULT 0,
                issued_recovery_digest TEXT NOT NULL DEFAULT '', issued_root_fingerprint TEXT NOT NULL DEFAULT '',
                issued_authority_sequence INTEGER NOT NULL DEFAULT 0)""")
            challenge_columns={row[1] for row in db.execute("PRAGMA table_info(challenges)").fetchall()}
            for name,definition in (
                ("issued_epoch","INTEGER NOT NULL DEFAULT 0"),
                ("issued_recovery_digest","TEXT NOT NULL DEFAULT ''"),
                ("issued_root_fingerprint","TEXT NOT NULL DEFAULT ''"),
                ("issued_authority_sequence","INTEGER NOT NULL DEFAULT 0")):
                if name not in challenge_columns:
                    db.execute(f"ALTER TABLE challenges ADD COLUMN {name} {definition}")
            db.execute("""CREATE TABLE IF NOT EXISTS authority_audit(
                id INTEGER PRIMARY KEY AUTOINCREMENT, sequence INTEGER NOT NULL,
                event TEXT NOT NULL, payload TEXT NOT NULL)""")
            db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_authority_audit_sequence ON authority_audit(sequence)")

    def connect(self):
        return sqlite3.connect(self.db_path, timeout=10, isolation_level=None)

    @classmethod
    def bootstrap(cls, db_path, private_key, *, subject, epoch, recovery_digest,
                  root_fingerprint, key_id="fixture-key-1"):
        authority = cls(db_path, private_key, key_id=key_id)
        with authority.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            exists = db.execute("SELECT 1 FROM authority_state WHERE subject=?", (subject,)).fetchone()
            if exists:
                raise AuthorityError("SUBJECT_ALREADY_BOOTSTRAPPED")
            db.execute("INSERT INTO authority_state VALUES(?,?,?,?,?,?)",
                       (subject, epoch, recovery_digest, root_fingerprint, 0, "ACTIVE"))
            authority.append_audit(db, "BOOTSTRAP",
                {"subject":subject,"epoch":epoch,"digest":recovery_digest})
        return authority

    @staticmethod
    def append_audit(db, event, payload):
        sequence = db.execute("SELECT COALESCE(MAX(sequence),-1)+1 FROM authority_audit").fetchone()[0]
        db.execute("INSERT INTO authority_audit(sequence,event,payload) VALUES(?,?,?)",
                   (sequence, event, canonical(payload).decode()))
        return sequence

    def current(self, subject):
        with self.connect() as db:
            row = db.execute("SELECT epoch,recovery_digest,root_fingerprint,sequence,status FROM authority_state WHERE subject=?", (subject,)).fetchone()
        if not row or row[4] != "ACTIVE":
            raise AuthorityError("SUBJECT_UNAVAILABLE_OR_INACTIVE")
        return {"epoch":row[0],"recovery_digest":row[1],"root_fingerprint":row[2],
                "authority_sequence":row[3],"status":row[4]}

    def advance(self, *, subject, expected_epoch, expected_digest, expected_root,
                next_digest, transition_id):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT epoch,recovery_digest,root_fingerprint,sequence,status FROM authority_state WHERE subject=?", (subject,)).fetchone()
            if not row or row[4] != "ACTIVE":
                raise AuthorityError("SUBJECT_UNAVAILABLE_OR_INACTIVE")
            if (row[0],row[1],row[2]) != (expected_epoch,expected_digest,expected_root):
                raise AuthorityError("AUTHORITY_CAS_CONFLICT")
            seq = row[3] + 1
            payload = {"subject":subject,"epoch":expected_epoch+1,"digest":next_digest,
                       "root_fingerprint":expected_root,"transition_id":transition_id}
            db.execute("UPDATE authority_state SET epoch=?,recovery_digest=?,sequence=? WHERE subject=?",
                       (expected_epoch+1,next_digest,seq,subject))
            self.append_audit(db, "ADVANCE", payload)
        return self.current(subject)

    def issue_challenge(self, *, subject, scope, ttl=60):
        if not isinstance(scope,str) or not scope or type(ttl) is not int or not 1 <= ttl <= self.ttl_max:
            raise AuthorityError("CHALLENGE_INPUT_INVALID")
        now = time.time_ns()
        challenge = {"challenge_id":secrets.token_hex(16),"nonce":secrets.token_hex(32),
                     "subject":subject,"scope":scope,"issued_ns":now,"expires_ns":now+ttl*10**9}
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            state=db.execute("SELECT epoch,recovery_digest,root_fingerprint,sequence,status FROM authority_state WHERE subject=?",
                             (subject,)).fetchone()
            if not state or state[4] != "ACTIVE":
                raise AuthorityError("SUBJECT_UNAVAILABLE_OR_INACTIVE")
            db.execute("""INSERT INTO challenges(challenge_id,nonce,subject,scope,issued_ns,expires_ns,response_json,
                issued_epoch,issued_recovery_digest,issued_root_fingerprint,issued_authority_sequence)
                VALUES(?,?,?,?,?,?,NULL,?,?,?,?)""",
                (challenge["challenge_id"],challenge["nonce"],subject,scope,now,now+ttl*10**9,
                 state[0],state[1],state[2],state[3]))
        return challenge

    def attest(self, *, challenge_id, nonce):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("""SELECT nonce,subject,scope,issued_ns,expires_ns,response_json,
                issued_epoch,issued_recovery_digest,issued_root_fingerprint,issued_authority_sequence
                FROM challenges WHERE challenge_id=?""", (challenge_id,)).fetchone()
            if not row or row[0] != nonce:
                raise AuthorityError("CHALLENGE_UNKNOWN_OR_MISMATCH")
            if row[5]:
                return json.loads(row[5])
            if time.time_ns() >= row[4]:
                raise AuthorityError("CHALLENGE_EXPIRED")
            state = db.execute("SELECT epoch,recovery_digest,root_fingerprint,sequence,status FROM authority_state WHERE subject=?", (row[1],)).fetchone()
            if not state or state[4] != "ACTIVE":
                raise AuthorityError("SUBJECT_UNAVAILABLE_OR_INACTIVE")
            if (state[0],state[1],state[2],state[3]) != (row[6],row[7],row[8],row[9]):
                raise AuthorityError("CHALLENGE_POLICY_STATE_CHANGED")
            body = {"challenge_id":challenge_id,"nonce":nonce,"subject":row[1],"scope":row[2],
                    "epoch":state[0],"recovery_digest":state[1],"root_fingerprint":state[2],
                    "issued_ns":time.time_ns(),"expires_ns":min(row[4],time.time_ns()+60*10**9),
                    "authority_sequence":state[3],"key_id":self.key_id}
            signature = base64.b64encode(self.private_key.sign(DOMAIN+canonical(body))).decode()
            response = {"body":body,"signature":signature}
            db.execute("UPDATE challenges SET response_json=? WHERE challenge_id=? AND response_json IS NULL",
                       (canonical(response).decode(),challenge_id))
            self.append_audit(db, "ATTEST",
                {"challenge_id":challenge_id,"subject":row[1],"authority_sequence":state[3]})
            db.execute("COMMIT")
            return response

class Handler(BaseHTTPRequestHandler):
    authority = None
    def log_message(self, *_args):
        return
    def send_json(self, status, obj):
        raw = canonical(obj)
        self.send_response(status); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length","0"))
            if length <= 0 or length > 16384:
                raise AuthorityError("REQUEST_SIZE_INVALID")
            data = json.loads(self.rfile.read(length))
            if self.path == "/v1/challenge":
                result = self.authority.issue_challenge(subject=data["subject"],scope=data["scope"],ttl=data.get("ttl",60))
            elif self.path == "/v1/attest":
                result = self.authority.attest(challenge_id=data["challenge_id"],nonce=data["nonce"])
            else:
                self.send_json(404,{"error":"NOT_FOUND"}); return
            self.send_json(200,result)
        except (AuthorityError, KeyError, ValueError, TypeError) as exc:
            self.send_json(409,{"error":str(exc)})
        except Exception:
            self.send_json(503,{"error":"AUTHORITY_UNAVAILABLE"})

def load_key(path):
    raw = Path(path).read_bytes()
    return serialization.load_pem_private_key(raw,password=None)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db",required=True); parser.add_argument("--key",required=True)
    parser.add_argument("--host",default="127.0.0.1"); parser.add_argument("--port",type=int,required=True)
    parser.add_argument("--key-id",default="fixture-key-1")
    args = parser.parse_args()
    Handler.authority = WitnessAuthority(args.db,load_key(args.key),key_id=args.key_id)
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()


def sign_successor_authorization(private_key, body):
    """Fixture signer for a governance key distinct from the Issuer key."""
    signature=base64.b64encode(private_key.sign(SUCCESSOR_DOMAIN+canonical(body))).decode()
    return {"body":body,"signature":signature}


def verify_successor_authorization(response, *, public_key, expected_fingerprint,
                                   expected_key_id, expected_subject,
                                   expected_from_floor, expected_to_floor,
                                   now_ns=None):
    required={"subject","from_floor","to_floor","transition_id","issued_ns","expires_ns","key_id"}
    try:
        body=response["body"]
        if not isinstance(body,dict) or set(body)!=required:
            raise ValueError("SUCCESSOR_AUTH_SCHEMA_INVALID")
        if public_fingerprint(public_key)!=expected_fingerprint:
            raise ValueError("SUCCESSOR_AUTH_KEY_PIN_MISMATCH")
        if body["key_id"]!=expected_key_id or body["subject"]!=expected_subject:
            raise ValueError("SUCCESSOR_AUTH_IDENTITY_MISMATCH")
        if body["from_floor"]!=expected_from_floor or body["to_floor"]!=expected_to_floor:
            raise ValueError("SUCCESSOR_AUTH_TRANSITION_MISMATCH")
        if not isinstance(body["transition_id"],str) or not body["transition_id"]:
            raise ValueError("SUCCESSOR_AUTH_TRANSITION_ID_INVALID")
        now_ns=time.time_ns() if now_ns is None else now_ns
        if (type(body["issued_ns"]) is not int or type(body["expires_ns"]) is not int or
            not body["issued_ns"] <= now_ns < body["expires_ns"]):
            raise ValueError("SUCCESSOR_AUTH_STALE")
        TrustedFloorStore.validate_floor(body["from_floor"])
        TrustedFloorStore.validate_floor(body["to_floor"])
        signature=base64.b64decode(response["signature"],validate=True)
        public_key.verify(signature,SUCCESSOR_DOMAIN+canonical(body))
        return body
    except Exception as exc:
        raise AuthorityError("SUCCESSOR_AUTH_INVALID") from exc


def verify_and_persist_with_anchor(response, *, store, anchor, anchor_public_key,
                                   anchor_fingerprint, anchor_key_id, subject,
                                   public_key, expected_fingerprint, expected_challenge_id,
                                   expected_nonce, expected_subject, expected_scope,
                                   expected_key_id, trusted_genesis=None,
                                   successor_authorization=None, successor_public_key=None,
                                   successor_fingerprint=None, successor_key_id=None,
                                   now_ns=None):
    """Anchor-first commit; recover a one-step local lag from signed previous-floor binding."""
    if subject!=expected_subject:
        raise AuthorityError("TRUSTED_FLOOR_SUBJECT_MISMATCH")
    current=store.get(subject)
    local_index=store.get_event_index(subject)
    anchor_nonce=secrets.token_hex(32)
    receipt=anchor.read_receipt(subject,challenge_nonce=anchor_nonce)
    anchor_body=verify_floor_anchor_receipt(receipt,
        public_key=anchor_public_key,expected_fingerprint=anchor_fingerprint,
        expected_key_id=anchor_key_id,expected_subject=subject,
        expected_local_floor=None,expected_challenge_nonce=anchor_nonce,now_ns=now_ns)
    anchor_floor=anchor_body["floor"]
    if current is None:
        if trusted_genesis is None or anchor_floor!=TrustedFloorStore.validate_floor(trusted_genesis):
            raise AuthorityError("TRUSTED_FLOOR_GENESIS_MISMATCH")
        if anchor_body["anchor_sequence"]!=0 or anchor_body["previous_floor"] is not None:
            raise AuthorityError("ANCHOR_GENESIS_INVALID")
        return verify_and_persist_attestation(response,store=store,subject=subject,
            public_key=public_key,expected_fingerprint=expected_fingerprint,
            expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
            expected_subject=expected_subject,expected_scope=expected_scope,
            expected_key_id=expected_key_id,trusted_genesis=trusted_genesis,now_ns=now_ns)

    if anchor_floor==current:
        if anchor_body["anchor_sequence"]!=local_index:
            raise AuthorityError("ANCHOR_LOCAL_SEQUENCE_MISMATCH")
    elif anchor_body["previous_floor"]==current and anchor_body["anchor_sequence"]==local_index+1:
        # A prior process may have committed the anchor but died before local persistence.
        store.commit_verified(subject,anchor_floor,expected_previous=current)
        current=anchor_floor
        local_index=store.get_event_index(subject)
    else:
        raise AuthorityError("ANCHOR_LOCAL_FLOOR_MISMATCH")

    body=verify_attestation(response,public_key=public_key,
        expected_fingerprint=expected_fingerprint,
        expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
        expected_subject=expected_subject,expected_scope=expected_scope,
        expected_key_id=expected_key_id,now_ns=now_ns)
    next_floor={k:body[k] for k in TrustedFloorStore.FIELDS}
    verify_attestation_with_floor(response,trusted_floor=current,
        public_key=public_key,expected_fingerprint=expected_fingerprint,
        expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
        expected_subject=expected_subject,expected_scope=expected_scope,
        expected_key_id=expected_key_id,
        authorized_successor=(next_floor if body["epoch"]>current["epoch"] else None),
        now_ns=now_ns)
    if body["epoch"]>current["epoch"]:
        if successor_authorization is None or successor_public_key is None or not successor_fingerprint or not successor_key_id:
            raise AuthorityError("SUCCESSOR_AUTH_REQUIRED")
        verify_successor_authorization(successor_authorization,public_key=successor_public_key,
            expected_fingerprint=successor_fingerprint,expected_key_id=successor_key_id,
            expected_subject=subject,expected_from_floor=current,expected_to_floor=next_floor,
            now_ns=now_ns)
        commit_nonce=secrets.token_hex(32)
        committed=anchor.commit(subject,next_floor,expected_previous=current,
                                challenge_nonce=commit_nonce)
        committed_body=verify_floor_anchor_receipt(committed,
            public_key=anchor_public_key,expected_fingerprint=anchor_fingerprint,
            expected_key_id=anchor_key_id,expected_subject=subject,
            expected_local_floor=next_floor,expected_challenge_nonce=commit_nonce,
            now_ns=now_ns)
        if committed_body["previous_floor"]!=current or committed_body["anchor_sequence"]!=local_index+1:
            raise AuthorityError("ANCHOR_COMMIT_TRANSITION_MISMATCH")
        # Anchor is authoritative; local commit follows. If this write fails,
        # the next invocation can safely reconcile exactly one anchored successor.
        store.commit_verified(subject,next_floor,expected_previous=current)
    return body


def verify_and_persist_attestation(response, *, store, subject, public_key,
                                   expected_fingerprint, expected_challenge_id,
                                   expected_nonce, expected_subject, expected_scope,
                                   expected_key_id, trusted_genesis=None,
                                   successor_authorization=None, successor_public_key=None,
                                   successor_fingerprint=None, successor_key_id=None, now_ns=None):
    """Mandatory client path: verify against durable floor, then atomically persist.

    First use requires an independently provisioned genesis floor; no trust-on-first-use.
    """
    if subject != expected_subject:
        raise AuthorityError("TRUSTED_FLOOR_SUBJECT_MISMATCH")
    current=store.get(subject)
    if current is None:
        if trusted_genesis is None:
            raise AuthorityError("TRUSTED_FLOOR_UNINITIALIZED")
        genesis=TrustedFloorStore.validate_floor(trusted_genesis)
        body=verify_attestation(response,public_key=public_key,
            expected_fingerprint=expected_fingerprint,
            expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
            expected_subject=expected_subject,expected_scope=expected_scope,
            expected_key_id=expected_key_id,now_ns=now_ns)
        observed={k:body[k] for k in TrustedFloorStore.FIELDS}
        if observed != genesis:
            raise AuthorityError("TRUSTED_FLOOR_GENESIS_MISMATCH")
        store.commit_verified(subject,observed)
        return body
    # Verify the issuer signature and monotonic floor first. A forward move
    # additionally requires a separately pinned governance signature over the exact transition.
    body=verify_attestation(response,public_key=public_key,
        expected_fingerprint=expected_fingerprint,
        expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
        expected_subject=expected_subject,expected_scope=expected_scope,
        expected_key_id=expected_key_id,now_ns=now_ns)
    next_floor={k:body[k] for k in TrustedFloorStore.FIELDS}
    verify_attestation_with_floor(response,trusted_floor=current,
        public_key=public_key,expected_fingerprint=expected_fingerprint,
        expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
        expected_subject=expected_subject,expected_scope=expected_scope,
        expected_key_id=expected_key_id,
        authorized_successor=(next_floor if body["epoch"]>current["epoch"] else None),
        now_ns=now_ns)
    if body["epoch"]>current["epoch"]:
        if successor_authorization is None or successor_public_key is None or not successor_fingerprint or not successor_key_id:
            raise AuthorityError("SUCCESSOR_AUTH_REQUIRED")
        verify_successor_authorization(successor_authorization,public_key=successor_public_key,
            expected_fingerprint=successor_fingerprint,expected_key_id=successor_key_id,
            expected_subject=subject,expected_from_floor=current,expected_to_floor=next_floor,
            now_ns=now_ns)
    store.commit_verified(subject,next_floor,expected_previous=current)
    return body


def verify_attestation(response, *, public_key, expected_fingerprint, expected_challenge_id,
                       expected_nonce, expected_subject, expected_scope, expected_key_id, now_ns=None):
    try:
        body=response["body"]
        if set(body)!={"challenge_id","nonce","subject","scope","epoch","recovery_digest",
            "root_fingerprint","issued_ns","expires_ns","authority_sequence","key_id"}:
            raise ValueError("BODY_SCHEMA_INVALID")
        if public_fingerprint(public_key)!=expected_fingerprint:
            raise ValueError("KEY_PIN_MISMATCH")
        if body["key_id"] != expected_key_id:
            raise ValueError("KEY_ID_MISMATCH")
        if (body["challenge_id"],body["nonce"],body["subject"],body["scope"]) != (
            expected_challenge_id,expected_nonce,expected_subject,expected_scope):
            raise ValueError("CHALLENGE_BINDING_MISMATCH")
        now_ns=time.time_ns() if now_ns is None else now_ns
        if type(body["issued_ns"]) is not int or type(body["expires_ns"]) is not int or not body["issued_ns"] <= now_ns < body["expires_ns"]:
            raise ValueError("ATTESTATION_STALE")
        if type(body["epoch"]) is not int or body["epoch"] < 0 or type(body["authority_sequence"]) is not int or body["authority_sequence"] < 0:
            raise ValueError("AUTHORITY_STATE_INVALID")
        if not all(isinstance(body[k],str) and __import__("re").fullmatch("[0-9a-f]{64}",body[k]) for k in ("recovery_digest","root_fingerprint")):
            raise ValueError("AUTHORITY_DIGEST_INVALID")
        sig=base64.b64decode(response["signature"],validate=True)
        public_key.verify(sig,DOMAIN+canonical(body))
        return body
    except Exception as exc:
        raise AuthorityError("ATTESTATION_INVALID") from exc


def verify_attestation_with_floor(response, *, trusted_floor, public_key,
                                  expected_fingerprint, expected_challenge_id,
                                  expected_nonce, expected_subject, expected_scope,
                                  expected_key_id, authorized_successor=None, now_ns=None):
    """Verify signature and enforce a caller-retained monotonic authority floor.

    trusted_floor must be retained outside the issuer's administrative domain.
    This helper does not itself make that storage independent or durable.
    """
    required={"epoch","authority_sequence","recovery_digest","root_fingerprint"}
    if not isinstance(trusted_floor,dict) or set(trusted_floor)!=required:
        raise AuthorityError("TRUSTED_FLOOR_INVALID")
    if (type(trusted_floor["epoch"]) is not int or trusted_floor["epoch"] < 0 or
        type(trusted_floor["authority_sequence"]) is not int or trusted_floor["authority_sequence"] < 0 or
        not all(isinstance(trusted_floor[k],str) and __import__("re").fullmatch("[0-9a-f]{64}",trusted_floor[k])
                for k in ("recovery_digest","root_fingerprint"))):
        raise AuthorityError("TRUSTED_FLOOR_INVALID")
    body=verify_attestation(response,public_key=public_key,
        expected_fingerprint=expected_fingerprint,
        expected_challenge_id=expected_challenge_id,expected_nonce=expected_nonce,
        expected_subject=expected_subject,expected_scope=expected_scope,
        expected_key_id=expected_key_id,now_ns=now_ns)
    if body["epoch"] < trusted_floor["epoch"]:
        raise AuthorityError("AUTHORITY_EPOCH_ROLLBACK")
    if body["authority_sequence"] < trusted_floor["authority_sequence"]:
        raise AuthorityError("AUTHORITY_SEQUENCE_ROLLBACK")
    if body["root_fingerprint"] != trusted_floor["root_fingerprint"]:
        raise AuthorityError("AUTHORITY_ROOT_SUBSTITUTION")
    if body["epoch"] == trusted_floor["epoch"]:
        if body["recovery_digest"] != trusted_floor["recovery_digest"]:
            raise AuthorityError("SAME_EPOCH_POLICY_REWRITE")
        if body["authority_sequence"] != trusted_floor["authority_sequence"]:
            raise AuthorityError("SAME_EPOCH_SEQUENCE_REWRITE")
    elif body["epoch"] > trusted_floor["epoch"]:
        # A monotonic forward move is not self-authorizing. Its exact target state
        # must be independently authorized and supplied by a separate trust domain.
        required_successor={"epoch","authority_sequence","recovery_digest","root_fingerprint"}
        if not isinstance(authorized_successor,dict) or set(authorized_successor)!=required_successor:
            raise AuthorityError("AUTHORITY_TRANSITION_UNAUTHORIZED")
        actual={k:body[k] for k in required_successor}
        if actual != authorized_successor:
            raise AuthorityError("AUTHORITY_TRANSITION_MISMATCH")
    return body

if __name__ == "__main__":
    main()
