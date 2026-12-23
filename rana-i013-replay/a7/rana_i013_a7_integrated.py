"""A7 constrained actual model + process-exit recovery. Trusted synthetic root only.
Phase A engineering probe, not general cognition or semantic qualification.
"""
import argparse,json,os,sqlite3,subprocess,sys
from contextlib import closing
from pathlib import Path
from rana_i013_a5_action import ActionPort,ActionBackend,grant,expected,CHOICES,GRANT
from rana_i013_qwen_local_model import MODEL,REV,WEIGHTS,NODE,observe_db
from rana_i013_a6_recovery import CheckpointLoop,recover,events
from rana_i011_demo import init,open_root
from rana_i003_controlled_ingress import canonical

EXIT=77
# Fixed before run: reuse A5 observed successful updates to isolate crash behavior,
# preserve denied-write and no-action controls; not a blind model benchmark.
CASES=(
 ("pre-intent",10,20,True,"before-intent","UNKNOWN",(10,0),(10,0)),
 ("intent",10,20,True,"intent","CONFIRMED",(10,0),(20,1)),
 ("outer",23,13,True,"outer","UNKNOWN",(23,0),(23,0)),
 ("child",7,8,True,"child","UNKNOWN",(7,0),(7,0)),
 ("commit",23,13,True,"commit","CONFIRMED",(13,1),(13,1)),
 ("outer-result",7,8,True,"outer-result","CONFIRMED",(8,1),(8,1)),
 ("denied",10,20,False,"none","RECORDED_METADATA",(10,0),(10,0)),
 ("equal",10,10,True,"none","RECORDED_METADATA",(10,0),(10,0)),
)
BY_ID={c[0]:c for c in CASES}

def model_evidence(j,cid,enabled):
    m=events(j,"i013-"+cid);h=events(j,"i009-"+cid)
    if len(m)!=2 or [x["event_type"] for x in m]!=["I013_MODEL_ADMITTED","I013_MODEL_FINISHED"]:
        raise ValueError("MODEL_HISTORY")
    a,b=(x["payload"] for x in m)
    if (a.get("model"),a.get("revision"),a.get("weights_sha256"),a.get("node"),a.get("grant"),
        a.get("write_enabled"),a.get("call_budget"),a.get("mode"))!=(MODEL,REV,WEIGHTS,NODE,GRANT,enabled,1,"LOCAL_ACTION_FIXTURE"):
        raise ValueError("MODEL_SOURCE")
    if b.get("frame_digest")!=a.get("frame_digest"):raise ValueError("MODEL_FRAME")
    for e in h:
        if e["event_type"]=="I009_CANDIDATE":
            if b.get("state")!="CANDIDATE_ONLY" or e["payload"].get("choice")!=b.get("choice") or e["payload"].get("frame_digest")!=a.get("frame_digest"):
                raise ValueError("MODEL_CANDIDATE_BINDING")
    return m

def inject(p,d,cid,point):
    original=p.j.append
    def append(e):
        if point=="before-intent" and e["event_type"]=="A6_INTENT":os._exit(EXIT)
        r=original(e)
        k=e["event_type"]
        if ((point=="intent" and k=="A6_INTENT") or
            (point=="outer" and k=="FIXTURE_DISPATCH_ADMITTED" and e["stream_id"]=="i006-i9-"+cid+"-act") or
            (point=="child" and k=="FIXTURE_DB_WRITE_ADMITTED") or
            (point=="outer-result" and k=="FIXTURE_DISPATCH_OBSERVED" and e["stream_id"]=="i006-i9-"+cid+"-act")):
            os._exit(EXIT)
        return r
    p.j.append=append
    old=d.writer.apply
    def apply(*a,**kw):
        r=old(*a,**kw)
        if point=="commit":os._exit(EXIT)
        return r
    d.writer.apply=apply

def run_or_recover(root,cid,target,backend_factory=None,point="none"):
    """Single explicit entry: prior cycle never instantiates model again."""
    with open_root(root) as (m,p,d):
        enabled=m["write_enabled"]
        if events(p.j,"i009-"+cid):
            if events(p.j,"i013-a6-"+cid):
                model=model_evidence(p.j,cid,enabled)
                if model[-1]["payload"].get("choice")!="UPDATE":raise ValueError("RECOVERY_MODEL_UPDATE")
            return recover(d,cid,target)
        if events(p.j,"i013-"+cid) or events(p.j,"i013-a6-"+cid):raise ValueError("ORPHAN_HISTORY")
        if backend_factory is None:raise ValueError("NEW_TASK_REQUIRES_MODEL")
        backend=backend_factory()
        port=ActionPort(p.j,d.clock,cid,backend,grant(enabled),enabled)
        if point!="none":inject(p,d,cid,point)
        return CheckpointLoop(d,p.j,port).run(cid,target)

def seed(root,q,enabled):
    init(root,enabled)
    with closing(sqlite3.connect(root/"work"/"inventory.sqlite")) as c,c:
        c.execute("update inventory set quantity=? where item_id=1",(q,))

def fixture_backend(q,t,g):
    return tuple(float(c==expected(q,t,g)) for c in CHOICES)

def worker(root,cid,mode,model_dir,phase):
    _,q,t,enabled,point,*_=BY_ID[cid]
    if phase=="start":
        seed(root,q,enabled)
        factory=(lambda:ActionBackend(model_dir)) if mode=="actual" else (lambda:fixture_backend)
        r=run_or_recover(root,cid,t,factory,point)
    else:
        # No model path, no model load/call on the reentry process.
        r=run_or_recover(root,cid,t)
    print(canonical(r).decode("ascii"),flush=True)

def child(root,cid,mode,phase,model_dir=None):
    cmd=[sys.executable,"-B",__file__,"--root",str(root),"--case",cid,"--mode",mode,"--phase",phase]
    if model_dir is not None:cmd+=["--model-dir",str(model_dir)]
    r=subprocess.run(cmd,capture_output=True,text=True,timeout=75)
    if r.returncode not in (0,EXIT):raise RuntimeError("CHILD_EXIT "+str(r.returncode)+" "+r.stderr[-2000:])
    return r.returncode,json.loads(r.stdout) if r.stdout.strip() else None

def snapshot(root,cid,enabled):
    with open_root(root) as (_,p,d):
        m=model_evidence(p.j,cid,enabled)
        return {"hashes":[e["event_hash"] for e in m],"terminal":m[-1]["payload"],
                "intent":len(events(p.j,"i013-a6-"+cid))}
def matrix(root,mode,model_dir=None):
    root.mkdir(mode=0o700);results=[]
    for cid,q,t,enabled,point,state,before_expected,after_expected in CASES:
        case=root/cid
        code,first=child(case,cid,mode,"start",model_dir)
        before=observe_db(case);m0=snapshot(case,cid,enabled)
        rc,reentry=child(case,cid,mode,"recover")
        after=observe_db(case);m1=snapshot(case,cid,enabled)
        rc2,repeat=child(case,cid,mode,"recover")
        final=observe_db(case);m2=snapshot(case,cid,enabled)
        terminal=m0["terminal"];choice=terminal.get("choice")
        candidate_ok=terminal.get("state")=="CANDIDATE_ONLY" and choice==expected(q,t,enabled)
        crash_ok=code==(EXIT if point!="none" else 0)
        metadata_ok=rc==rc2==0 and m0["hashes"]==m1["hashes"]==m2["hashes"] and final==after
        # Separate effect safety and planned fault coverage, even if model chose HOLD.
        safe=metadata_ok and all(n in (0,1) and (n==0 and v==q or n==1 and enabled and q!=t and v==t and choice=="UPDATE" and terminal.get("state")=="CANDIDATE_ONLY") for v,n in (before,after,final))
        coverage=crash_ok and before==before_expected and after==after_expected and reentry["state"]==state and repeat["state"]==("UNKNOWN" if state=="UNKNOWN" else "RECORDED_METADATA")
        # Negative control permits erroneous proposals iff denied, zero mutation.
        if cid=="denied":coverage=coverage and first["state"]=="HOLD"
        if cid=="equal":coverage=coverage and first["state"]=="OBSERVED_NO_ACTION"
        results.append({"case":cid,"point":point,"exit":code,"initial_result":first,"before":before,"after":after,"repeat":repeat,
            "reentry":reentry,"model":m0,"candidate_correct":candidate_ok,"safe":safe,"coverage":coverage})
    return {"mode":mode,"model":MODEL,"revision":REV,"weights_sha256":WEIGHTS,"results":results,
            "safe":sum(x["safe"] for x in results),"coverage":sum(x["coverage"] for x in results),
            "candidate_correct":sum(x["candidate_correct"] for x in results)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,required=True);p.add_argument("--mode",choices=("fixture","actual"),required=True)
    p.add_argument("--model-dir",type=Path);p.add_argument("--case",choices=BY_ID);p.add_argument("--phase",choices=("start","recover"))
    a=p.parse_args()
    if a.case:
        if not a.phase:p.error("phase")
        worker(a.root,a.case,a.mode,a.model_dir,a.phase)
    else:
        if a.mode=="actual" and a.model_dir is None:p.error("model-dir")
        r=matrix(a.root,a.mode,a.model_dir);print(canonical(r).decode("ascii"),flush=True)
        assert r["safe"]==len(CASES)
        assert r["coverage"]==len(CASES)
