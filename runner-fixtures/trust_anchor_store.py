"""SQLite compare-and-swap store for Provider registry trust anchors.

TEST_FIXTURE_ONLY. SQLite durability is not tamper-proof or hardware-backed.
The database must be stored and backed up in a security domain independent
from the replaceable registry snapshot.
"""
from __future__ import annotations
import re
import sqlite3
from pathlib import Path

class TrustAnchorStoreError(ValueError):
    def __init__(self,code:str):
        super().__init__(code)
        self.code=code
        self.state="UNKNOWN"
        self.dispatch=False
        self.auto_resume=False

class TrustAnchorStore:
    ZERO_DIGEST="0"*64

    def __init__(self,path:Path):
        self.path=Path(path)
        if self.path.exists() and self.path.is_symlink():
            raise TrustAnchorStoreError("ANCHOR_STORE_SYMLINK_REJECTED")
        self.path.parent.mkdir(parents=True,exist_ok=True)
        try:
            with self._connect() as db:
                db.execute("PRAGMA journal_mode=DELETE")
                db.execute("PRAGMA synchronous=FULL")
                db.execute("""CREATE TABLE IF NOT EXISTS trust_anchor (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    epoch INTEGER NOT NULL CHECK(epoch>=0),
                    digest TEXT NOT NULL,
                    root_fingerprint TEXT NOT NULL
                )""")
        except Exception as exc:
            raise TrustAnchorStoreError("ANCHOR_STORE_INITIALIZATION_FAILED") from exc

    def _connect(self):
        if self.path.exists() and self.path.is_symlink():
            raise TrustAnchorStoreError("ANCHOR_STORE_SYMLINK_REJECTED")
        return sqlite3.connect(self.path,timeout=10,isolation_level=None)

    @staticmethod
    def _valid_hex(value:str)->bool:
        return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None

    def read(self)->dict:
        try:
            with self._connect() as db:
                integrity=db.execute("PRAGMA integrity_check").fetchone()[0]
                if integrity!="ok":
                    raise TrustAnchorStoreError("ANCHOR_STORE_INTEGRITY_FAILURE")
                rows=db.execute("SELECT epoch,digest,root_fingerprint FROM trust_anchor WHERE singleton=1").fetchall()
            if len(rows)!=1:
                raise TrustAnchorStoreError("ANCHOR_STORE_ANCHOR_MISSING_OR_DUPLICATE")
            epoch,digest,root=rows[0]
            if not isinstance(epoch,int) or epoch<0 or not self._valid_hex(digest) or not self._valid_hex(root):
                raise TrustAnchorStoreError("ANCHOR_STORE_ANCHOR_SCHEMA_INVALID")
            return {"epoch":epoch,"digest":digest,"root_fingerprint":root,
                    "persistent":True,"integrity_checked":True}
        except TrustAnchorStoreError:
            raise
        except Exception as exc:
            raise TrustAnchorStoreError("ANCHOR_STORE_UNREADABLE") from exc

    def initialize(self,*,bootstrap_epoch:int,bootstrap_digest:str,
                   expected_bootstrap_digest:str,root_fingerprint:str,
                   expected_root_fingerprint:str)->dict:
        if (not isinstance(bootstrap_epoch,int) or bootstrap_epoch<0
            or not self._valid_hex(bootstrap_digest) or not self._valid_hex(expected_bootstrap_digest)
            or not self._valid_hex(root_fingerprint) or not self._valid_hex(expected_root_fingerprint)):
            raise TrustAnchorStoreError("ANCHOR_BOOTSTRAP_INPUT_INVALID")
        if bootstrap_digest!=expected_bootstrap_digest or root_fingerprint!=expected_root_fingerprint:
            raise TrustAnchorStoreError("ANCHOR_BOOTSTRAP_TRUST_PIN_MISMATCH")
        try:
            with self._connect() as db:
                db.execute("BEGIN IMMEDIATE")
                rows=db.execute("SELECT epoch,digest,root_fingerprint FROM trust_anchor WHERE singleton=1").fetchall()
                candidate=(bootstrap_epoch,bootstrap_digest,root_fingerprint)
                if rows:
                    if len(rows)==1 and tuple(rows[0])==candidate:
                        db.execute("COMMIT")
                        return self.read()
                    raise TrustAnchorStoreError("ANCHOR_ALREADY_INITIALIZED")
                db.execute("INSERT INTO trust_anchor(singleton,epoch,digest,root_fingerprint) VALUES(1,?,?,?)",candidate)
                db.execute("COMMIT")
            return self.read()
        except TrustAnchorStoreError:
            raise
        except Exception as exc:
            raise TrustAnchorStoreError("ANCHOR_BOOTSTRAP_WRITE_FAILED") from exc

    def advance(self,*,expected_epoch:int,expected_digest:str,
                expected_root_fingerprint:str,next_epoch:int,next_digest:str)->dict:
        if (not isinstance(expected_epoch,int) or expected_epoch<0
            or not isinstance(next_epoch,int) or next_epoch!=expected_epoch+1
            or not self._valid_hex(expected_digest) or not self._valid_hex(expected_root_fingerprint)
            or not self._valid_hex(next_digest)):
            raise TrustAnchorStoreError("ANCHOR_ADVANCE_INPUT_INVALID")
        try:
            with self._connect() as db:
                db.execute("BEGIN IMMEDIATE")
                rows=db.execute("SELECT epoch,digest,root_fingerprint FROM trust_anchor WHERE singleton=1").fetchall()
                if len(rows)!=1:
                    raise TrustAnchorStoreError("ANCHOR_STORE_ANCHOR_MISSING_OR_DUPLICATE")
                current=tuple(rows[0])
                if current[2]!=expected_root_fingerprint:
                    raise TrustAnchorStoreError("ANCHOR_ROOT_FINGERPRINT_MISMATCH")
                expected=(expected_epoch,expected_digest,expected_root_fingerprint)
                if current!=expected:
                    raise TrustAnchorStoreError("ANCHOR_STALE_COMPARE_AND_SWAP")
                changed=db.execute("""UPDATE trust_anchor SET epoch=?,digest=?
                    WHERE singleton=1 AND epoch=? AND digest=? AND root_fingerprint=?""",
                    (next_epoch,next_digest,expected_epoch,expected_digest,expected_root_fingerprint)).rowcount
                if changed!=1:
                    raise TrustAnchorStoreError("ANCHOR_STALE_COMPARE_AND_SWAP")
                db.execute("COMMIT")
            return self.read()
        except TrustAnchorStoreError:
            try:
                db.execute("ROLLBACK")
            except Exception:
                pass
            raise
        except Exception as exc:
            try:
                db.execute("ROLLBACK")
            except Exception:
                pass
            raise TrustAnchorStoreError("ANCHOR_ADVANCE_WRITE_FAILED") from exc
