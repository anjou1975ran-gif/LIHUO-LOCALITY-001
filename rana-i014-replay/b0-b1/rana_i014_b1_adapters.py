"""Trusted adapters for fixed SQLite row and flat private text-file root.
No arbitrary file paths, SQL text, overwrite, deletion, or dynamic code.
"""
import os,stat,hashlib
from pathlib import Path
from rana_i014_b0_registry import GateError,valid
from rana_i003_controlled_ingress import canonical
from rana_i004_sqlite_readonly import ACTOR,SCOPE
from rana_i006_dispatch import tag
from rana_i005_sqlite_write import request_identity

def hashbytes(b):return hashlib.sha256(b).hexdigest()
class SQLiteAdapter:
    def __init__(self,d):self.d=d
    def plan(self,c,a):
        if c.capability=="select":return {"operation":"select","category":"tea","limit":2}
        return {"operation":"update","item_id":1,"category":"tea","expected_quantity":a["expected"],"quantity":a["target"]}
    def quantity(self,guard):
        guard()
        if self.d.authority(ACTOR,SCOPE,"db_read","select") is not True:raise GateError("READ_AUTHORITY")
        r=self.d.reader.execute({"operation":"select","category":"tea","limit":2})
        guard()
        if r["truncated"] or len(r["rows"])!=1 or r["rows"][0][:2]!=[1,"tea"]:raise GateError("ROW_UNKNOWN")
        return r["rows"][0][2]
    def execute(self,c,rid,a,guard):
        plan=self.plan(c,a);route="db_read" if c.capability=="select" else "db_write"
        if c.capability=="update" and a["expected"]==a["target"]:raise GateError("UNNECESSARY_WRITE")
        now=self.d.clock()
        b={"version":"I006-FIXTURE/1","request_id":"b1-"+rid,"actor_id":ACTOR,"scope":SCOPE,"route":route,
           "plan":plan,"unknown":[],"issued_at":now,"expires_at":now+50}
        guard();r=self.d.submit(canonical(b),tag(self.d.key,canonical(b)));guard()
        if route=="db_read":
            if r["state"]!="OBSERVED":raise GateError("SQL_OBSERVATION_UNKNOWN")
            data=r["result"]
            if data["truncated"] or len(data["rows"])!=1 or data["rows"][0][:2]!=[1,"tea"]:raise GateError("ROW_UNKNOWN")
            return {"quantity":data["rows"][0][2]}
        if r["state"]!="APPLIED":raise GateError("SQL_EFFECT_UNKNOWN")
        return {"quantity":a["target"],"receipt_digest":hashbytes(canonical(r["receipt"]))}
    def verify(self,c,rid,a,out,guard):
        if self.quantity(guard)!=out["quantity"]:return False
        if c.capability=="select":return True
        def current(actor,scope,operation):
            guard();return self.d.authority(actor,scope,"db_write",operation)
        receipt=self.d.writer.reconcile("u6-b1-"+rid,self.plan(c,a),current)
        return receipt["state"]=="APPLIED" and hashbytes(canonical(receipt["receipt"]))==out["receipt_digest"]

class FileAdapter:
    """Directory FD pinned to private root; single-level ASCII names, no links.
    Trusted fixture root/no hostile same-UID process; no writes outside it.
    Create uses O_EXCL; partial file after crash is UNKNOWN and never retried.
    """
    def __init__(self,root):
        root=Path(root).absolute()
        if root.resolve()!=root:raise GateError("ROOT_ALIAS")
        self.fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        s=os.fstat(self.fd)
        if s.st_uid!=os.getuid() or s.st_mode&0o077:
            os.close(self.fd);raise GateError("ROOT_NOT_PRIVATE")
    def close(self):os.close(self.fd)
    def _name(self,n):
        if not valid("name",n):raise GateError("PATH_DENIED")
    def _read(self,n,guard):
        self._name(n);guard()
        fd=os.open(n,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=self.fd)
        try:
            s=os.fstat(fd)
            if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or s.st_uid!=os.getuid() or s.st_size>4096:raise GateError("FILE_SOURCE_DENIED")
            with os.fdopen(fd,"rb",closefd=False) as f:b=f.read(4097)
            if len(b)>4096:raise GateError("FILE_BOUND")
            text=b.decode("ascii")
            if not valid("text",text):raise GateError("FILE_FORMAT")
            guard();return text
        finally:os.close(fd)
    def _search(self,prefix,guard):
        guard();out=[];count=0
        with os.scandir(self.fd) as entries:
            for e in entries:
                count+=1
                if count>128:raise GateError("SEARCH_BOUND")
                if valid("name",e.name) and e.name.startswith(prefix):
                    s=e.stat(follow_symlinks=False)
                    if stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid() and s.st_size<=4096:out.append(e.name)
        guard()
        if len(out)>64:raise GateError("SEARCH_BOUND")
        return sorted(out)
    def execute(self,c,rid,a,guard):
        if c.capability=="read":return {"content":self._read(a["name"],guard)}
        if c.capability=="search":return {"names":self._search(a["prefix"],guard)}
        self._name(a["name"]);guard();b=a["content"].encode("ascii")
        fd=os.open(a["name"],os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=self.fd)
        with os.fdopen(fd,"wb") as f:
            f.write(b);f.flush();os.fsync(f.fileno())
        os.fsync(self.fd);guard()
        return {"content_digest":hashbytes(b)}
    def verify(self,c,rid,a,out,guard):
        if c.capability=="read":return self._read(a["name"],guard)==out["content"]
        if c.capability=="search":return self._search(a["prefix"],guard)==out["names"]
        return hashbytes(self._read(a["name"],guard).encode("ascii"))==out["content_digest"]==hashbytes(a["content"].encode("ascii"))
