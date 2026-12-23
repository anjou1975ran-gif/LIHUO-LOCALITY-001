"""C2-02A: one fixed, source-pinned candidate, TEST fixture only.
No code loader, dynamic imports, shell, remote services or production authority.
The only dispatcher is the isolated static extension of the B3 Registry.
"""
import argparse, hashlib, json, os, secrets, time
from pathlib import Path
import rana_i018_c2_candidates as c2
import rana_i016_b3_registry as frozen
import rana_i019_c2_registry as ext
from rana_i016_b3_adapters import PythonFixed, APIMockAdapter, MCPMockAdapter
from rana_i014_b1_adapters import SQLiteAdapter, FileAdapter
from rana_i015_b2_external import ExternalAdapter
from test_rana_i015_b2 import Mock
from rana_i011_demo import open_root, check_file, create_file
from rana_i013_a6_recovery import events
from rec_l1 import create_event, GENESIS_HASH
from rana_i003_controlled_ingress import canonical

CID=c2.CID
MODE=c2.MODE
STREAM="i019-load-scale-preview"
PIN={"rana_i018_c2_candidates.py":"0fce5e7f7493c18819d5a93b37e4778c6f39c202c450c3305d249f228aaf88a4",
     "rana_i019_c2_registry.py":"fbf2c7a47f1ecce2dc156878b4f02a25a936c31e0ed2ad11ac888e960a6e5da6",**c2.SOURCE}
def require(ok,reason):
    if not ok:raise ext.GateError(reason)
def request():
    return ext.request("c2a-scale-001",CID,"scale",{"values":[2,7,10],"factor":3},c2.digest(c2.candidate()))
def check_source(raw):
    for n,h in PIN.items():
        require(hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()==h,"SOURCE_DRIFT")
    c=c2.parse_candidate(raw)
    require(set(ext.CONTRACTS)==set(frozen.CONTRACTS)|{(CID,"scale")} and all(ext.CONTRACTS[k].descriptor==v.descriptor for k,v in frozen.CONTRACTS.items()),"REGISTRY_DRIFT")
    new=ext.CONTRACTS[CID,"scale"].descriptor
    require({**new,"tool":"python.fixed"}==c2.CONTRACT.descriptor,"TEMPLATE_CONTRACT_DRIFT")
    return c
def seed(root):
    c2.seed(root)
    (root/"files").mkdir(mode=0o700)
    create_file(root/"c2a-loader-key",secrets.token_bytes(32))
def keys(root):
    k=c2.load_fixture_keys(root);f=root/"c2a-loader-key";check_file(f)
    require(f.stat().st_mode&0o077==0,"KEY_PERMISSIONS")
    with os.fdopen(os.open(f,os.O_RDONLY|os.O_NOFOLLOW),"rb") as s:k["loader"]=s.read(33)
    require(len(k["loader"])==32 and len(set(k.values()))==len(k),"ROLE_CONFLICT")
    return k
def append(j,h,kind,payload,now):
    seq=len(h)+1
    e=create_event(stream_id=STREAM,sequence=seq,event_id=STREAM+"-"+str(seq),event_type=kind,occurred_at_ms=now*1000,
        task_id="c2a-scale",payload=payload,previous_event_hash=h[-1]["event_hash"] if h else GENESIS_HASH)
    j.append(e)
def base_body(c,history,g,r,now,expires):
    return {"mode":MODE,"decision":"TEST_LOAD_ONE_REQUEST","candidate_digest":c2.digest(c),
            "candidate_history":history["receipt_hashes"],"grant_digest":c2.digest(g),
            "request_digest":c2.digest(r),"contract_digest":ext.digest(ext.CONTRACTS[CID,"scale"].descriptor),
            "sources":PIN.copy(),"issued":now,"expires":expires,"production":False}
def validate_load(j,k,raw,r,clock,check_active=True):
    now=clock();c=check_source(raw);h=events(j,STREAM)
    require(len(h) in (1,2) and h[0]["event_type"]=="C2A_LOAD","LOAD_NOT_AUTHORIZED")
    p=h[0]["payload"];require(set(p)=={"grant","load"},"LOAD_PAYLOAD")
    doc=p["load"];g=p["grant"];body=c2.verify(k,"loader",doc)
    require(type(body) is dict,"LOAD_BODY")
    issued=body.get("issued");expires=body.get("expires")
    require(type(issued) is int and type(expires) is int and issued<=now and issued<expires<=issued+3600,"LOAD_TIME")
    # Historical governance and grant validated as of signed load time, current grant separately.
    hist=c2.CandidateRegistry(j,k,lambda:issued).inspect(raw,g)
    require(hist["state"]=="ENABLED" and hist["mode"]==MODE and not hist["installed"] and not hist["dispatch_allowed"],"CANDIDATE_NOT_READY")
    require(canonical(body)==canonical(base_body(c,hist,g,r,issued,expires)),"LOAD_BINDING")
    require(canonical(r)==canonical(request()),"REQUEST_SCOPE")
    if len(h)==2:
        revoke=h[1]
        require(revoke["event_type"]=="C2A_REVOKE","REVOCATION_HISTORY")
        b=c2.verify(k,"loader",revoke["payload"])
        require(type(b) is dict and type(b.get("time")) is int and issued<=b["time"]<=now and b=={"mode":MODE,"decision":"TEST_REVOKE","load_event":h[0]["event_hash"],"time":b["time"]},"REVOCATION_BINDING")
        if check_active:raise ext.GateError("LOAD_REVOKED")
    if check_active:
        require(now<expires,"LOAD_EXPIRED")
        c2.check_grant(k,c,g,now)
        # Re-read current candidate state with current signed grant; no inherited authorization.
        current=c2.CandidateRegistry(j,k,clock).inspect(raw,g)
        require(current==hist,"CANDIDATE_HISTORY_DRIFT")
    return h
def authorize(root,raw,clock,ttl=120):
    """Fixture loader explicitly authorizes one exact request, never called from run."""
    with open_root(root) as (_,p,d):
        k=keys(root);c=check_source(raw);j=p.j;now=clock()
        require(not events(j,STREAM),"LOAD_ALREADY_ISSUED")
        require(type(ttl) is int and 0<ttl<=3600,"TTL_SCOPE")
        g=c2.issue_fixture_grant(k,c,now,expires=now+ttl)
        hist=c2.CandidateRegistry(j,k,clock).inspect(raw,g)
        require(hist["state"]=="ENABLED","CANDIDATE_NOT_READY")
        b=base_body(c,hist,g,request(),now,now+ttl)
        doc=c2.signed(k,"loader",b)
        append(j,[],"C2A_LOAD",{"grant":g,"load":doc},now)
        h=validate_load(j,k,raw,request(),clock)
        return {"state":"TEST_LOAD_AUTHORIZED","mode":MODE,"load_hash":h[0]["event_hash"],"expires":now+ttl}
def revoke(root,raw,clock):
    with open_root(root) as (_,p,d):
        k=keys(root);j=p.j;h=validate_load(j,k,raw,request(),clock,False)
        require(len(h)==1,"ALREADY_REVOKED")
        now=clock();doc=c2.signed(k,"loader",{"mode":MODE,"decision":"TEST_REVOKE","load_event":h[0]["event_hash"],"time":now})
        append(j,h,"C2A_REVOKE",doc,now)
        return {"state":"REVOKED","mode":MODE}
def dispatch(root,raw,r,clock,wrap=None):
    # All code is trusted local fixture code. wrap only for author's fault injection tests.
    with open_root(root) as (_,p,d):
        k=keys(root);j=p.j
        r=json.loads(canonical(r))
        h=validate_load(j,k,raw,r,clock)
        load_hash=h[0]["event_hash"]
        f=FileAdapter(root/"files")
        try:
            adapters={"sqlite.inventory":SQLiteAdapter(d),"file.workspace":f,"python.fixed":PythonFixed(),
                "github.public":ExternalAdapter(Mock()),"web.public":ExternalAdapter(Mock()),
                "api.mock":APIMockAdapter(),"mcp.mock":MCPMockAdapter(),CID:PythonFixed()}
            if wrap:wrap(adapters)
            def authority(actor,scope,domain,tool,version,cap):
                if (actor,scope,domain,tool,version,cap)!=(ext.ACTOR,ext.SCOPE,"SYNTHETIC_WORK",CID,"1.0.0","scale"):return False
                try:return validate_load(j,k,raw,r,clock)[0]["event_hash"]==load_hash
                except Exception:return False
            result=ext.Registry(j,adapters,authority).run(r)
            return {"mode":MODE,"load_hash":load_hash,"request_digest":ext.digest(r),"result":result}
        finally:f.close()
def fixture(root,action,clock=lambda:int(time.time()),crash=False):
    raw=canonical(c2.candidate())
    if action=="prepare":
        seed(root)
        for s in c2.STAGES:c2.fixture_action(root,s)
        return {"state":"CANDIDATE_PREPARED","mode":MODE}
    if action=="authorize":return authorize(root,raw,clock)
    if action=="revoke":return revoke(root,raw,clock)
    def wrap(a):
        old=a[CID].execute
        def terminate(*args):
            old(*args);os._exit(77)
        a[CID].execute=terminate
    return dispatch(root,raw,request(),clock,wrap if crash else None)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--action",choices=["prepare","authorize","run","revoke"],required=True);p.add_argument("--crash-after-effect",action="store_true")
    a=p.parse_args()
    try:print(json.dumps(fixture(a.root,a.action,crash=a.crash_after_effect),sort_keys=True),flush=True)
    except Exception as e:
        print(json.dumps({"state":"HOLD","mode":MODE,"reason":str(e)},sort_keys=True),flush=True);raise SystemExit(2)
