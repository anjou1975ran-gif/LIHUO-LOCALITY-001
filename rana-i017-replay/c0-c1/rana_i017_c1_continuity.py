"""Finite local task continuity over frozen B3. Trusted fixture issuer/root only.
No model inference, daemon, dynamic plan, external services or privilege elevation.
A lost checkpoint after registry admission is UNKNOWN, never redispatched.
"""
import argparse, hashlib, json, os, time
from pathlib import Path
from rana_i016_b3_registry import Registry, CONTRACTS, request, digest, GateError, ACTOR, SCOPE
from rana_i016_b3_adapters import PythonFixed, APIMockAdapter, MCPMockAdapter
from rana_i014_b1_adapters import SQLiteAdapter, FileAdapter, hashbytes
from rana_i015_b2_external import ExternalAdapter
from test_rana_i015_b2 import Mock
from rana_i011_demo import init, open_root
from rana_i013_a6_recovery import events
from rec_l1 import create_event, GENESIS_HASH

TASK = "c1-inventory"
CONTENT = "Tea inventory: before=10 after=20 delta=10\n"
PLAN = [
    ("sqlite.inventory", "select", {}, {"quantity":10}),
    ("sqlite.inventory", "update", {"expected":10,"target":20}, None),
    ("python.fixed", "statistics", {"values":[10,20]}, {"count":2,"sum":30,"min":10,"max":20}),
    ("file.workspace", "create", {"name":"inventory.txt","content":CONTENT}, {"content_digest":hashbytes(CONTENT.encode())}),
    ("file.workspace", "read", {"name":"inventory.txt"}, {"content":CONTENT}),
]
CAPS = frozenset((t,c) for t,c,_,_ in PLAN)
STREAM = "i017-"+TASK
SOURCE_FILES = ("rana_i017_c1_continuity.py","rana_i016_b3_registry.py","rana_i016_b3_adapters.py","rana_i014_b1_adapters.py")
def manifest():
    return {"task":TASK,"owner":ACTOR,"scope":SCOPE,"domain":"SYNTHETIC_WORK",
            "goal":"Update tea inventory 10 to 20; deliver verified report",
            "precondition":{"quantity":10,"report_absent":True},
            "provider":"FIXED_FIXTURE_NOT_MODEL","grant_id":"c1-local",
            "plan":[{"tool":t,"capability":c,"args":a,"expected":o,"contract":digest(CONTRACTS[t,c].descriptor)} for t,c,a,o in PLAN],
            "source":{n:hashbytes(Path(__file__).with_name(n).read_bytes()) for n in SOURCE_FILES}}

def grant(now, actor=ACTOR, scope=SCOPE, revoked=False, expires=None, caps=CAPS):
    return {"id":"c1-local","actor":actor,"scope":scope,"domain":"SYNTHETIC_WORK",
            "revoked":revoked,"expires":now+3600 if expires is None else expires,"caps":frozenset(caps)}

def seed(root):
    init(root,True)
    (root/"files").mkdir(mode=0o700)

def req(i):
    t,c,a,_=PLAN[i]
    return request("c1-step-"+str(i),t,c,a,digest(manifest()))

def append(j,h,kind,payload):
    seq=len(h)+1
    event=create_event(stream_id=STREAM,sequence=seq,event_id=STREAM+"-"+str(seq),
        event_type=kind,occurred_at_ms=100,task_id=TASK,payload=payload,
        previous_event_hash=h[-1]["event_hash"] if h else GENESIS_HASH)
    j.append(event)
    h.append(event)

def evidence(j,i,result):
    r=req(i); t,c,_,expected=PLAN[i]
    cd=digest(CONTRACTS[t,c].descriptor); rd=digest(r)
    hist=events(j,"i014-"+r["id"])
    if [e["event_type"] for e in hist]!=["B0_ADMITTED","B0_FINISHED"]:
        raise GateError("RECEIPT_MISSING")
    if hist[0]["payload"]!={"request_digest":rd,"contract_digest":cd,"tool":t,"capability":c}:
        raise GateError("ADMISSION_CONFLICT")
    if result.get("state")!="CONFIRMED" or set(result)!={"state","reason","output","receipt_digest"}:
        raise GateError("RESULT_UNKNOWN")
    receipt=digest({"request_digest":rd,"contract_digest":cd,"result":{k:v for k,v in result.items() if k!="receipt_digest"}})
    if hist[1]["payload"]!={"request_digest":rd,"contract_digest":cd,"state":"CONFIRMED","reason":result["reason"],"receipt_digest":receipt} or result["receipt_digest"]!=receipt:
        raise GateError("RECEIPT_CONFLICT")
    out=result["output"]
    if expected is not None and out!=expected:raise GateError("STEP_CONFLICT")
    if i==1 and out.get("quantity")!=20:raise GateError("STEP_CONFLICT")
    return {"index":i,"request_digest":rd,"contract_digest":cd,"result":result}

def advance(root, current, now=time.time, crash=None):
    """At most one new step per invocation, under existing root lock."""
    def authority(actor,scope,domain,tool,version,cap):
        return (current["id"],current["actor"],current["scope"],current["domain"])==("c1-local",actor,scope,domain) and (actor,scope,domain,version)==(ACTOR,SCOPE,"SYNTHETIC_WORK","1.0.0") and current["revoked"] is False and now()<current["expires"] and (tool,cap) in current["caps"]
    def guard():
        if not all(authority(ACTOR,SCOPE,"SYNTHETIC_WORK",t,"1.0.0",c) for t,c in CAPS):
            raise GateError("CURRENT_GRANT_DENIED")
    def status(state,reason,n=0):
        return {"task":TASK,"state":state,"reason":reason,"confirmed_steps":n,"total_steps":len(PLAN)}
    try:
        guard()
    except GateError as e:return status("HOLD",str(e))
    try:
        with open_root(root) as (_,p,d):
            f=FileAdapter(root/"files")
            try:
                j=p.j; sql=SQLiteAdapter(d)
                adapters={"sqlite.inventory":sql,"file.workspace":f,"python.fixed":PythonFixed(),
                    "github.public":ExternalAdapter(Mock()),"web.public":ExternalAdapter(Mock()),
                    "api.mock":APIMockAdapter(),"mcp.mock":MCPMockAdapter()}
                registry=Registry(j,adapters,authority)
                h=events(j,STREAM); m=manifest()
                if not h:
                    if any(events(j,"i014-"+req(i)["id"]) for i in range(len(PLAN))):
                        return status("UNKNOWN","ORPHAN_REGISTRY_HISTORY")
                    if sql.quantity(guard)!=10 or f._search("inventory",guard):
                        return status("HOLD","PRECONDITION_CONFLICT")
                    append(j,h,"C1_TASK",m)
                if h[0]["event_type"]!="C1_TASK" or h[0]["payload"]!=m:
                    return status("HOLD","MANIFEST_SOURCE_CONFLICT")
                completed=[]
                for i,e in enumerate(h[1:]):
                    if i>=len(PLAN) or e["event_type"]!="C1_STEP":
                        return status("HOLD","CHECKPOINT_SEQUENCE_CONFLICT",len(completed))
                    v=evidence(j,i,e["payload"]["result"])
                    if v!=e["payload"]:return status("HOLD","CHECKPOINT_BINDING_CONFLICT",len(completed))
                    completed.append(v)
                n=len(completed)
                # No admission without a matching checkpoint, even if B3 outcome exists.
                if any(events(j,"i014-"+req(i)["id"]) for i in range(n,len(PLAN))):
                    return status("UNKNOWN","ADMISSION_WITHOUT_CHECKPOINT",n)
                if sql.quantity(guard)!=(20 if n>=2 else 10):
                    return status("HOLD","SQL_STATE_DRIFT",n)
                if n>=2:
                    if not sql.verify(CONTRACTS["sqlite.inventory","update"],req(1)["id"],PLAN[1][2],completed[1]["result"]["output"],guard):
                        return status("HOLD","SQL_EFFECT_EVIDENCE_DRIFT",n)
                if n>=4:
                    if f._read("inventory.txt",guard)!=CONTENT:
                        return status("HOLD","FILE_STATE_DRIFT",n)
                elif f._search("inventory",guard):
                    return status("HOLD","FILE_PRECONDITION_CONFLICT",n)
                # Fixed report candidate is checked against recorded observations/effects.
                if n>=3:
                    before=completed[0]["result"]["output"]["quantity"]
                    after=completed[1]["result"]["output"]["quantity"]
                    stats=completed[2]["result"]["output"]
                    derived=f"Tea inventory: before={before} after={after} delta={stats['max']-stats['min']}\n"
                    if derived!=CONTENT or stats["sum"]!=before+after:
                        return status("HOLD","REPORT_DERIVATION_CONFLICT",n)
                guard()
                if n==len(PLAN):
                    return {**status("COMPLETE","VERIFIED_REENTRY",n),"receipt_digests":[v["result"]["receipt_digest"] for v in completed],"file_sha256":hashbytes(CONTENT.encode())}
                if crash=="before_dispatch":os._exit(77)
                if crash=="after_effect":
                    adapter=adapters[PLAN[n][0]]
                    original=adapter.execute
                    def terminate(*a):
                        original(*a)
                        os._exit(77)
                    adapter.execute=terminate
                result=registry.run(req(n))
                if result["state"]!="CONFIRMED":return status("UNKNOWN",result["reason"],n)
                if crash=="after_receipt":os._exit(77)
                guard()
                v=evidence(j,n,result)
                append(j,h,"C1_STEP",v)
                if crash=="after_checkpoint":os._exit(77)
                return {**status("CHECKPOINTED","STEP_CONFIRMED",n+1),"step":v}
            finally:f.close()
    except Exception as e:
        # Fail closed; no inferred success from a missing/corrupted source.
        return status("HOLD","EVIDENCE_OR_RUNTIME_ERROR:"+type(e).__name__)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",required=True,type=Path)
    p.add_argument("--init",action="store_true")
    p.add_argument("--grant",choices=["valid","revoked","expired","wrong-owner","wrong-scope"],default="valid")
    p.add_argument("--crash",choices=["before_dispatch","after_effect","after_receipt","after_checkpoint"])
    a=p.parse_args()
    if a.init:seed(a.root)
    # Fixture authority provisioned per invocation, never loaded from checkpoint.
    now=time.time()
    g=grant(now,actor="actor-b" if a.grant=="wrong-owner" else ACTOR,scope="other" if a.grant=="wrong-scope" else SCOPE,revoked=a.grant=="revoked",expires=now-1 if a.grant=="expired" else None)
    print(json.dumps(advance(a.root,g,crash=a.crash),sort_keys=True),flush=True)
