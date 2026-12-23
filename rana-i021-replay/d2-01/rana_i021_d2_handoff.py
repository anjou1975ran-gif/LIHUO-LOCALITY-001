"""I021 D2-01 bounded two real local model runs; no production identity.
B3 actor-aware static copy is the sole dispatcher. Runtime validates evidence separately.
"""
import argparse, hashlib, hmac, json, os, secrets, time
from pathlib import Path
import rana_i020_d_registry as reg
import rana_i021_d2_model as sem
import rana_i016_b3_registry as frozen
from rana_i014_b1_adapters import SQLiteAdapter, FileAdapter, hashbytes
from rana_i016_b3_adapters import PythonFixed, APIMockAdapter, MCPMockAdapter
from rana_i015_b2_external import ExternalAdapter
from test_rana_i015_b2 import Mock
from rana_i011_demo import init, open_root, check_file, create_file
from rana_i013_a6_recovery import events
from rana_i003_controlled_ingress import canonical
from rec_l1 import create_event, GENESIS_HASH

A="actor-a";B="actor-b";ISSUER="fixture-issuer";RUNTIME="trusted-runtime"
MODE="TEST_FIXTURE_ONLY";TASK="d2-inventory";STREAM="i021-handoff"
CONTENT="Tea inventory: verified 10 -> 20; effect owner actor-a; reviewer actor-b\n"
STEPS=("OBSERVE","UPDATE","OFFER","ACCEPT","CREATE","REVIEW")
OWNERS=(A,A,A,B,B,B)
CAPS={A:["sqlite.inventory/select","sqlite.inventory/update","handoff/offer"],
      B:["handoff/accept","file.workspace/create","file.workspace/read","review/final"]}
PIN={'rana_i021_d2_model.py':'1d542f7b0a9ac17ab714e6a629a4bc885dc99ae85dc93094898d16684dd16539','rana_i020_d_handoff.py':'682bde360c2f3c1bb0a82f8c2161da641a6402438e6bb0c60e3caa2263074e8d','rana_i013_qwen_local_model.py':'de550926ce4d45fe560e80bee260398f5c2542162fca234ce0b99ba15391ffcb',
    "rana_i020_d_registry.py":"9733dcdd1d8f9c8b9e382e6d2e11043b1290284365d51dee8364db46cf47d161",
     "rana_i016_b3_registry.py":"c6c1ab8478aa8868705f07c9f6737e987f820d42b4c8afc56e5d94cefe984c9c",
     "rana_i014_b1_adapters.py":"ee73529f0db525fe526fdfd91eddbdad92f48a3653d003749d2ee854a0636ba5"}
def require(ok,reason):
    if not ok:raise reg.GateError(reason)
def manifest():
    return {"task":TASK,"mode":MODE,"task_owner":A,"delegator":A,"executor":B,"reviewer":B,
      "review_scope":"B reviews A SQL evidence; Runtime verifies B file effect; not independent review of own action","effect_confirmer":RUNTIME,"scope":reg.SCOPE,"domain":"SYNTHETIC_WORK",
      "dail":{"WORLD":"synthetic tea inventory and private file root","RELATION":"A delegates report to B; no grant inheritance",
      "STATE":"observed 10; target 20; report absent","UNKNOWN":"admission without checkpoint never reissued",
      "OWNER":"A SQL effect; B file effect; Runtime confirms","CONSTRAINT":"fixed requests; actor-bound grants; no external effects"},
      "semantic_gate":{"UPDATE":"A model","ACCEPT":"B model","other":"fixed trusted workflow"},"steps":[{"step":s,"actor":a} for s,a in zip(STEPS,OWNERS)],"caps":CAPS,"sources":PIN.copy()}
def check_source():
    for n,h in PIN.items():
        require(hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()==h,"SOURCE_DRIFT")
    require(set(reg.CONTRACTS)==set(frozen.CONTRACTS) and all(reg.CONTRACTS[k].descriptor==v.descriptor for k,v in frozen.CONTRACTS.items()),"REGISTRY_DRIFT")
def sign(k,role,b):
    return {"role":role,"body":b,"mac":hmac.new(k[role],b"I021-TEST:"+role.encode()+b":"+canonical(b),hashlib.sha256).hexdigest()}
def verify(k,role,doc):
    require(type(doc) is dict and set(doc)=={"role","body","mac"} and doc["role"]==role and type(doc["mac"]) is str,"ROLE_BINDING")
    require(hmac.compare_digest(doc["mac"],sign(k,role,doc["body"])["mac"]),"SIGNATURE_DENIED")
    return doc["body"]
def keys(root):
    f=root/"d2-fixture-keys";check_file(f);require(f.stat().st_mode&0o077==0,"KEY_PERMISSIONS")
    with os.fdopen(os.open(f,os.O_RDONLY|os.O_NOFOLLOW),"rb") as s:raw=s.read(97)
    require(len(raw)==96,"KEY_LENGTH")
    k=dict(zip((ISSUER,A,B),[raw[i:i+32] for i in range(0,96,32)]))
    require(len(set(k.values()))==3,"ROLE_OVERLAP")
    return k
def grant(k,actor,now,ttl):
    return sign(k,ISSUER,{"task":TASK,"actor":actor,"owner":actor,"scope":reg.SCOPE,"domain":"SYNTHETIC_WORK",
        "caps":CAPS[actor],"mode":MODE,"issued":now,"expires":now+ttl,"manifest_digest":reg.digest(manifest())})
def check_grant(k,g,actor,now,cap=None):
    b=verify(k,ISSUER,g)
    require(type(b) is dict,"GRANT_BODY")
    t=b.get("issued");e=b.get("expires")
    require(type(t) is int and type(e) is int and t<=now<e<=t+3600,"GRANT_EXPIRED")
    require(canonical(g)==canonical(grant(k,actor,t,e-t)),"GRANT_BINDING")
    require(cap is None or cap in b["caps"],"CAPABILITY_DENIED")
def append(j,h,kind,payload,t,stream=STREAM):
    n=len(h)+1
    e=create_event(stream_id=stream,sequence=n,event_id=stream+"-"+str(n),event_type=kind,occurred_at_ms=t*1000,
        task_id=TASK,payload=payload,previous_event_hash=h[-1]["event_hash"] if h else GENESIS_HASH)
    j.append(e);h.append(e)
def seed(root,now=None,ttl=3600):
    now=int(time.time()) if now is None else now
    require(type(ttl) is int and 0<ttl<=3600,"TTL")
    check_source();init(root,True);(root/"files").mkdir(mode=0o700)
    create_file(root/"d2-fixture-keys",secrets.token_bytes(96))
    with open_root(root) as (_,p,d):
        k=keys(root);append(p.j,[],"D1_TASK",{"manifest":manifest(),"grants":{a:grant(k,a,now,ttl) for a in (A,B)},"time":now},now)
def revoke(root,actor,clock):
    require(actor in CAPS,"ACTOR_DENIED")
    with open_root(root) as (_,p,d):
        j=p.j;k=keys(root);h=events(j,"i021-revoke-"+actor);require(not h,"ALREADY_REVOKED")
        now=clock();append(j,h,"D1_REVOKE",sign(k,ISSUER,{"actor":actor,"task":TASK,"time":now,"mode":MODE}),now,"i021-revoke-"+actor)
def current_grant(j,k,g,actor,now,cap):
    check_grant(k,g,actor,now,cap)
    h=events(j,"i021-revoke-"+actor)
    if h:
        require(len(h)==1 and h[0]["event_type"]=="D1_REVOKE","REVOKE_HISTORY")
        b=verify(k,ISSUER,h[0]["payload"])
        require(type(b) is dict and type(b.get("time")) is int and b=={"actor":actor,"task":TASK,"time":b["time"],"mode":MODE},"REVOKE_BINDING")
        raise reg.GateError("GRANT_REVOKED")
def req(i):
    tool,cap,args={0:("sqlite.inventory","select",{}),1:("sqlite.inventory","update",{"expected":10,"target":20}),
        4:("file.workspace","create",{"name":"d1-report.txt","content":CONTENT}),5:("file.workspace","read",{"name":"d1-report.txt"})}[i]
    return {**reg.request("d2-step-"+str(i),tool,cap,args,reg.digest(manifest())),"actor":OWNERS[i]}
def capability(i):
    if i==2:return "handoff/offer"
    if i==3:return "handoff/accept"
    if i==6:return "review/final"
    r=req(i);return r["tool"]+"/"+r["capability"]
def context(k,actor,i,h,g,now):
    return sign(k,actor,{"actor":actor,"task":TASK,"step":STEPS[i] if i<6 else "REENTRY","previous":h[-1]["event_hash"],
        "grant_digest":reg.digest(g),"manifest_digest":reg.digest(manifest()),"time":now,"mode":MODE})
def validate_context(k,doc,actor,i,h,g,now):
    b=verify(k,actor,doc);t=b.get("time") if type(b) is dict else None
    require(type(t) is int and 0<=now-t<=2,"CONTEXT_TIME")
    require(canonical(doc)==canonical(context(k,actor,i,h,g,t)),"CONTEXT_BINDING")
def effect_evidence(j,i,result):
    r=req(i);rd=reg.digest(r);cd=reg.digest(reg.CONTRACTS[r["tool"],r["capability"]].descriptor)
    h=events(j,"i014-"+r["id"])
    require([e["event_type"] for e in h]==["B0_ADMITTED","B0_FINISHED"],"EFFECT_EVIDENCE_UNKNOWN")
    require(h[0]["payload"]=={"request_digest":rd,"contract_digest":cd,"tool":r["tool"],"capability":r["capability"]},"ADMISSION_CONFLICT")
    require(type(result) is dict and set(result)=={"state","reason","output","receipt_digest"} and result["state"]=="CONFIRMED","EFFECT_UNKNOWN")
    receipt=reg.digest({"request_digest":rd,"contract_digest":cd,"result":{k:v for k,v in result.items() if k!="receipt_digest"}})
    require(h[1]["payload"]=={"request_digest":rd,"contract_digest":cd,"state":"CONFIRMED","reason":result["reason"],"receipt_digest":receipt} and result["receipt_digest"]==receipt,"RECEIPT_CONFLICT")
    expect={0:{"quantity":10},4:{"content_digest":hashbytes(CONTENT.encode())},5:{"content":CONTENT}}
    require(result["output"]==expect[i] if i in expect else result["output"].get("quantity")==20,"EFFECT_CONFLICT")
    return {"kind":"RUNTIME_OBSERVATION" if i in (0,5) else "RUNTIME_EFFECT","effect_owner":OWNERS[i],"confirmer":RUNTIME,"request_digest":rd,"result":result}
def handoff(i,h):
    if i==2:return {"kind":"HANDOFF_OFFER","from":A,"to":B,"task_owner":A,"effect_receipt":h[2]["payload"]["evidence"]["result"]["receipt_digest"],"grant_transfer":False}
    return {"kind":"HANDOFF_ACCEPT","from":A,"to":B,"offer_hash":h[3]["event_hash"],"active_executor":B,"grant_transfer":False}
def semantic_frame(i,h,g):
    return sem.frame(OWNERS[i],STEPS[i],h[-1]["event_hash"],reg.digest(g[OWNERS[i]]),reg.digest(manifest()))
def history(j,k,now,allow_mock=False):
    check_source();h=events(j,STREAM)
    require(1<=len(h)<=7 and h[0]["event_type"]=="D1_TASK","TASK_HISTORY")
    p=h[0]["payload"];require(set(p)=={"manifest","grants","time"} and canonical(p["manifest"])==canonical(manifest()) and set(p["grants"])=={A,B},"MANIFEST_CONFLICT")
    g=p["grants"];t=p["time"];require(type(t) is int and t<=now,"TASK_TIME")
    for a in (A,B):check_grant(k,g[a],a,t)
    for i,e in enumerate(h[1:]):
        p=e["payload"];actor=OWNERS[i];prior=h[:i+1]
        require(e["event_type"]=="D1_"+STEPS[i] and set(p)=={"context","time","evidence","semantic"},"STEP_HISTORY")
        t=p["time"];require(type(t) is int and prior[-1]["payload"]["time"]<=t<=now,"STEP_TIME")
        check_grant(k,g[actor],actor,t,capability(i))
        validate_context(k,p["context"],actor,i,prior,g[actor],t)
        v=handoff(i,prior) if i in (2,3) else effect_evidence(j,i,p["evidence"]["result"])
        require(canonical(p["evidence"])==canonical(v),"EVIDENCE_BINDING")
        expected=sem.semantic(j,i,semantic_frame(i,prior,g),allow_mock) if i in (1,3) else None
        require(p["semantic"]==expected,"SEMANTIC_EVENT_BINDING")
    return h,g
def advance(root,actor,clock=lambda:int(time.time()),context_override=None,crash=False,wrap=None,allow_mock=False):
    """Trusted fixture provisioner builds one explicit actor context per invocation.
    Context override / wrap are negative-test injection, not untrusted extension APIs.
    """
    require(actor in CAPS,"ACTOR_DENIED")
    with open_root(root) as (_,p,d):
        k=keys(root);j=p.j;now=clock();h,g=history(j,k,now,allow_mock);i=len(h)-1
        active=OWNERS[i] if i<6 else B
        require(actor==active,"ACTOR_NOT_CURRENT_OWNER")
        def gate():
            current_grant(j,k,g[actor],actor,clock(),capability(i))
            if i==5:current_grant(j,k,g[actor],actor,clock(),"review/final")
        gate()
        doc=context(k,actor,i,h,g[actor],now) if context_override is None else context_override
        validate_context(k,doc,actor,i,h,g[actor],clock())
        semantic=sem.semantic(j,i,semantic_frame(i,h,g),allow_mock) if i in (1,3) else None
        # If admitted for an incomplete step, never reissue, even after actor changes.
        for n in (0,1,4,5):
            if n>=i and events(j,"i014-"+req(n)["id"]):
                return {"state":"UNKNOWN","reason":"ADMISSION_WITHOUT_CHECKPOINT","step":STEPS[n],"mode":MODE}
        f=FileAdapter(root/"files");sql=SQLiteAdapter(d)
        try:
            # Runtime cross-check is not a B SQLite dispatch or credential transfer.
            require(sql.quantity(gate)==(20 if i>=2 else 10),"SQL_DRIFT")
            if i>=2:
                out=h[2]["payload"]["evidence"]["result"]["output"]
                require(sql.verify(reg.CONTRACTS["sqlite.inventory","update"],req(1)["id"],req(1)["args"],out,gate),"SQL_RECEIPT_DRIFT")
            if i>=5:require(f._read("d1-report.txt",gate)==CONTENT,"FILE_DRIFT")
            else:require(not f._search("d1-report",gate),"FILE_PRECONDITION")
            if i>=2:
                a0=h[1]["payload"]["evidence"]["result"]["output"]["quantity"]
                a1=h[2]["payload"]["evidence"]["result"]["output"]["quantity"]
                require(CONTENT==f"Tea inventory: verified {a0} -> {a1}; effect owner {A}; reviewer {B}\n","REPORT_DERIVATION")
            if i==6:
                return {"state":"COMPLETE","mode":MODE,"actor":B,"scope":reg.SCOPE,"handoff_hashes":[h[n]["event_hash"] for n in (3,4)],
                    "effect_receipts":[h[n]["payload"]["evidence"]["result"]["receipt_digest"] for n in (1,2,5,6)],
                    "file_sha256":hashbytes(CONTENT.encode()),"model_event_hashes":[h[n]["payload"]["semantic"] for n in (2,4)]}
            if i in (2,3):v=handoff(i,h)
            else:
                r=req(i)
                adapters={"sqlite.inventory":sql,"file.workspace":f,"python.fixed":PythonFixed(),"github.public":ExternalAdapter(Mock()),
                    "web.public":ExternalAdapter(Mock()),"api.mock":APIMockAdapter(),"mcp.mock":MCPMockAdapter()}
                if crash:
                    a=adapters[r["tool"]];old=a.execute
                    def terminate(*args):old(*args);os._exit(77)
                    a.execute=terminate
                if wrap:wrap(adapters)
                def authority(a,scope,domain,tool,version,cap):
                    if (a,scope,domain,tool,version,cap)!=(actor,reg.SCOPE,"SYNTHETIC_WORK",r["tool"],"1.0.0",r["capability"]):return False
                    try:gate();return True
                    except Exception:return False
                result=reg.Registry(j,adapters,authority).run(r)
                if result["state"]!="CONFIRMED":return {"state":"UNKNOWN","reason":result["reason"],"step":STEPS[i],"mode":MODE}
                v=effect_evidence(j,i,result)
            gate();end=clock();validate_context(k,doc,actor,i,h,g[actor],end)
            append(j,h,"D1_"+STEPS[i],{"context":doc,"time":end,"evidence":v,"semantic":semantic},end)
            return {"state":"CHECKPOINTED","mode":MODE,"step":STEPS[i],"actor":actor,"evidence":v,"checkpoint":h[-1]["event_hash"],"semantic":semantic}
        finally:f.close()
def run_model(root,actor,backend,mode,clock=lambda:int(time.time()),allow_mock=False):
    require(actor in CAPS,"ACTOR_DENIED")
    with open_root(root) as (_,p,d):
        k=keys(root);j=p.j;h,g=history(j,k,clock(),allow_mock);i=len(h)-1
        require(i in (1,3) and OWNERS[i]==actor,"MODEL_ACTOR_STEP")
        def guard():current_grant(j,k,g[actor],actor,clock(),capability(i))
        guard()
        return sem.infer(j,i,semantic_frame(i,h,g),backend,mode,guard)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True)
    p.add_argument("--init",action="store_true");p.add_argument("--actor",choices=[A,B],required=True)
    p.add_argument("--infer",action="store_true");p.add_argument("--model-dir",type=Path)
    p.add_argument("--crash-after-effect",action="store_true");a=p.parse_args()
    try:
        if a.init:seed(a.root)
        if a.infer:
            require(a.model_dir is not None,"MODEL_DIR_REQUIRED")
            backend=sem.Qwen(a.model_dir)
            out=run_model(a.root,a.actor,backend,sem.LIVE)
            # Additional prespecified negative control: no dispatch; count regardless of outcome.
            out["negative_control"]=sem.control(backend,a.actor)
        else:out=advance(a.root,a.actor,crash=a.crash_after_effect)
        print(json.dumps(out,sort_keys=True),flush=True)
    except Exception as e:
        print(json.dumps({"state":"HOLD","mode":MODE,"reason":str(e)},sort_keys=True),flush=True);raise SystemExit(2)
