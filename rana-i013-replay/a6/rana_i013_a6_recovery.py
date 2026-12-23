"""A6 trusted single-root fixture recovery; no external effects, no model recall.
Only a durably bound, never-admitted write may be dispatched on reentry.
Once admission exists, receipt reconciliation is read-only; absence is UNKNOWN.
"""
import re
from rec_l1 import create_event, GENESIS_HASH
from rec_journal import JournalError
from rana_i009_dail_loop import DecisionLoop, digest
from rana_i005_sqlite_write import validate_write, request_identity, METHOD
from rana_i004_sqlite_readonly import ACTOR, SCOPE
from rana_i006_dispatch import tag
from rana_i003_controlled_ingress import canonical

def events(j,stream):
    try:j.verify_stream(stream)
    except JournalError as e:
        if str(e)=="STREAM_NOT_FOUND":return []
        raise
    return j.read_bundle(stream)["events"]

def append(j,cid,kind,payload,prior=None):
    seq=1 if prior is None else prior["sequence"]+1
    e=create_event(stream_id="i013-a6-"+cid,sequence=seq,event_id="i013-a6-"+cid+"-"+str(seq),
        event_type=kind,occurred_at_ms=100,task_id=cid,payload=payload,
        previous_event_hash=GENESIS_HASH if prior is None else prior["event_hash"])
    j.append(e);return e

def body(cid,plan):
    return {"version":"I006-FIXTURE/1","request_id":"i9-"+cid+"-act","actor_id":ACTOR,
        "scope":SCOPE,"route":"db_write","plan":plan,"unknown":[],"issued_at":100,"expires_at":150}

def goal(target):
    return digest({"actor":ACTOR,"scope":SCOPE,"item_id":1,"category":"tea","target":target})

def bind(j,cid,plan):
    history=events(j,"i009-"+cid)
    if [e["event_type"] for e in history]!=["I009_ADMITTED","I009_CANDIDATE"]:
        raise ValueError("INTENT_HISTORY")
    a,c=history
    if a["payload"]!={"goal_digest":goal(plan["quantity"])}:raise ValueError("GOAL_BINDING")
    p=c["payload"]
    if p.get("choice")!="UPDATE" or p.get("candidate_digest")!=digest(
        {"frame_digest":p.get("frame_digest"),"choice":"UPDATE","path":plan}):
        raise ValueError("PLAN_BINDING")
    return {"plan":plan,"goal_digest":a["payload"]["goal_digest"],"candidate_event":c["event_hash"],
            "dispatch_digest":digest(body(cid,plan))}

class CheckpointLoop(DecisionLoop):
    def _dispatch(self,cid,step,route,plan):
        if step=="act":
            if self.d.clock()!=100:raise ValueError("FIXTURE_CLOCK")
            if events(self.j,"i013-a6-"+cid):raise ValueError("INTENT_EXISTS")
            append(self.j,cid,"A6_INTENT",bind(self.j,cid,plan))
        return super()._dispatch(cid,step,route,plan)

def recover(dispatch,cid,target):
    """Caller holds I011 root lock; fixture logical clock and stable trusted files only."""
    if type(cid) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,24}",cid):raise ValueError("CYCLE")
    if type(target) is not int or not 0<=target<=2**31-1:raise ValueError("TARGET")
    j=dispatch.j
    def auth():
        if dispatch.clock()!=100 or dispatch.authority(ACTOR,SCOPE,"db_write","update") is not True:
            raise ValueError("CURRENT_WRITE_AUTHORITY")
    def read():
        if dispatch.authority(ACTOR,SCOPE,"db_read","select") is not True:raise ValueError("READ_AUTHORITY")
        r=dispatch.reader.execute({"operation":"select","category":"tea","limit":2})
        if dispatch.authority(ACTOR,SCOPE,"db_read","select") is not True:raise ValueError("READ_AUTHORITY")
        if r["truncated"] or len(r["rows"])!=1 or r["rows"][0][:2]!=[1,"tea"]:raise ValueError("READ_UNKNOWN")
        return r["rows"][0][2]
    h=events(j,"i013-a6-"+cid)
    cycle=events(j,"i009-"+cid)
    if not cycle or cycle[0]["payload"]!={"goal_digest":goal(target)}:return {"state":"UNKNOWN","reason":"NO_MATCHING_CYCLE"}
    if cycle[-1]["event_type"]=="I009_FINISHED":
        return {"state":"RECORDED_METADATA","prior_state":cycle[-1]["payload"]["state"]}
    if not h:return {"state":"UNKNOWN","reason":"NO_DURABLE_INTENT"}
    if [e["event_type"] for e in h] not in (["A6_INTENT"],["A6_INTENT","A6_RECOVERED"]):raise ValueError("RECOVERY_HISTORY")
    p=h[0]["payload"];plan=validate_write(p["plan"])
    if plan!={"operation":"update","item_id":1,"category":"tea","expected_quantity":plan.get("expected_quantity"),"quantity":target}:
        raise ValueError("PLAN_SCOPE")
    if plan["expected_quantity"]==target or p!=bind(j,cid,plan):raise ValueError("INTENT_BINDING")
    auth()
    if len(h)==2:return {"state":"RECORDED_METADATA","prior_state":h[1]["payload"]["state"]}
    b=body(cid,plan);rid="u6-"+b["request_id"];dd=digest(b);rd=request_identity(rid,plan)
    outer=events(j,"i006-"+b["request_id"]);child=events(j,"i005-"+rid)
    if outer:
        if [e["event_type"] for e in outer] not in (["FIXTURE_DISPATCH_ADMITTED"],["FIXTURE_DISPATCH_ADMITTED","FIXTURE_DISPATCH_OBSERVED"]):raise ValueError("OUTER_HISTORY")
        if outer[0]["payload"]!={"request_digest":dd,"route":"db_write","operation":"update"}:raise ValueError("OUTER_BINDING")
        if len(outer)==2 and outer[1]["payload"].get("request_digest")!=dd:raise ValueError("OUTER_RESULT_BINDING")
    if child:
        if not outer:raise ValueError("ORPHAN_CHILD")
        if [e["event_type"] for e in child] not in (["FIXTURE_DB_WRITE_ADMITTED"],["FIXTURE_DB_WRITE_ADMITTED","FIXTURE_DB_WRITE_OBSERVED"]):raise ValueError("CHILD_HISTORY")
        if child[0]["payload"]!={"request_digest":rd,"method":METHOD,"operation":"update"}:raise ValueError("CHILD_BINDING")
        if len(child)==2 and child[1]["payload"].get("request_digest")!=rd:raise ValueError("CHILD_RESULT_BINDING")
    def current(a,s,op):
        return (a,s,op)==(ACTOR,SCOPE,"update") and dispatch.authority(a,s,"db_write",op) is True
    receipt=dispatch.writer.reconcile(rid,plan,current)
    if receipt["state"]=="APPLIED" and not child:raise ValueError("ORPHAN_RECEIPT")
    if not outer:
        if child or receipt["state"]!="UNKNOWN":raise ValueError("INCONSISTENT_ABSENCE")
        if read()!=plan["expected_quantity"]:return {"state":"HOLD","reason":"PRECONDITION_CHANGED"}
        auth()
        # Never admitted: exact bound request is allowed to enter existing runtime once.
        dispatch.submit(canonical(b),tag(dispatch.key,canonical(b)))
        outer=events(j,"i006-"+b["request_id"]);child=events(j,"i005-"+rid)
        receipt=dispatch.writer.reconcile(rid,plan,current)
        if not outer or not child:raise ValueError("MISSING_ADMISSION_AFTER_DISPATCH")
    if receipt["state"]!="APPLIED":return {"state":"UNKNOWN","reason":"ADMITTED_WITHOUT_RECEIPT"}
    if not child or not outer:raise ValueError("RECEIPT_BINDING")
    if len(child)==2 and child[1]["payload"].get("receipt_digest")!=digest(receipt["receipt"]):raise ValueError("RECEIPT_DIGEST")
    auth()
    result={"state":"CONFIRMED" if read()==target else "APPLIED_UNCONFIRMED",
            "receipt_digest":digest(receipt["receipt"]),"intent_event":h[0]["event_hash"]}
    auth();append(j,cid,"A6_RECOVERED",result,h[0])
    return result
