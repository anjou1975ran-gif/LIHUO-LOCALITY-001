"""Fixture challenge lifecycle. Local SQLite is not rollback-resistant."""
import sqlite3, secrets, time
from pathlib import Path
from trust_anchor_store import TrustAnchorStoreError

class NonceStore:
    @classmethod
    def provision(cls,path):
        path=Path(path)
        if path.exists() or path.is_symlink():
            raise TrustAnchorStoreError("NONCE_STORE_ALREADY_EXISTS")
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE challenges(nonce TEXT PRIMARY KEY, scope TEXT NOT NULL, expires INTEGER NOT NULL, used INTEGER NOT NULL DEFAULT 0)")
        return cls(path)
    def __init__(self,path):
        self.path=Path(path)
    def connect(self):
        if not self.path.is_file() or self.path.is_symlink():
            raise TrustAnchorStoreError("NONCE_STORE_UNAVAILABLE")
        return sqlite3.connect(self.path.resolve().as_uri()+"?mode=rw",uri=True,timeout=10)
    def issue(self,scope,*,ttl=60):
        if not isinstance(scope,str) or not scope or type(ttl) is not int or not 1<=ttl<=300:
            raise TrustAnchorStoreError("NONCE_INPUT_INVALID")
        nonce=secrets.token_hex(32)
        try:
            with self.connect() as db:
                db.execute("INSERT INTO challenges(nonce,scope,expires) VALUES(?,?,?)",(nonce,scope,time.time_ns()+ttl*10**9))
        except sqlite3.Error as exc:
            raise TrustAnchorStoreError("NONCE_STORE_UNAVAILABLE") from exc
        return nonce
    def consume(self,nonce,scope):
        try:
            with self.connect() as db:
                db.execute("BEGIN IMMEDIATE")
                count=db.execute("UPDATE challenges SET used=1 WHERE nonce=? AND scope=? AND used=0 AND expires>?",(nonce,scope,time.time_ns())).rowcount
                if count!=1:
                    raise TrustAnchorStoreError("NONCE_NOT_CURRENT_OR_USED")
        except sqlite3.Error as exc:
            raise TrustAnchorStoreError("NONCE_STORE_UNAVAILABLE") from exc

def verify_once(nonce_store, anchor_store, *, expected_nonce, expected_scope, **kwargs):
    from signed_witness import verify_signed_witness
    # Burn before verification: invalid response requires a new challenge.
    nonce_store.consume(expected_nonce,expected_scope)
    return verify_signed_witness(anchor_store,expected_nonce=expected_nonce,expected_scope=expected_scope,**kwargs)
