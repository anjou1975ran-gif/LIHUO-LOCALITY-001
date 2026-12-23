"""C2-01 candidate metadata governance only. No candidate execution or registration in B3.
All identities/keys/approvals are trusted local TEST fixtures, not genuine independent actors.
"""
import argparse, hashlib, hmac, json, os, secrets, time
from pathlib import Path
from rana_i016_b3_registry import CONTRACTS, GateError, digest, schema, ACTOR, SCOPE
from rana_i003_controlled_ingress import canonical
from rana_i016_b3_adapters import PythonFixed
from rana_i011_demo import init, open_root, check_file, create_file
from rana_i013_a6_recovery import events
from rec_l1 import create_event, GENESIS_HASH

CID="candidate.scale-preview"
STREAM="i018-scale-preview"
ROLES=("issuer","tester","reviewer","approver","enabler")
STAGES=("DRAFT","TESTED","REVIEWED","APPROVED","ENABLED")
STAGE_ROLES=dict(zip(STAGES[1:],ROLES[1:]))
SOURCE={"rana_i016_b3_adapters.py":"7008895041e9702ea2f4bd3f713c1a8719d17ee042c56f54985ee2a8ba8d10bd",
        "rana_i016_b3_registry.py":"c6c1ab8478aa8868705f07c9f6737e987f820d42b4c8afc56e5d94cefe984c9c"}
CONTRACT=CONTRACTS["python.fixed","scale"]
MODE="TEST_FIXTURE_ONLY"
def require(ok,reason):
    if not ok:raise GateError(reason)
def candidate():
    # AI-authored candidate descriptor for a pre-existing reviewed template, not live model output.
    template={"id":"fixed.scale.v1","version":"1.0.0","contract":CONTRACT.descriptor,"dependencies":SOURCE.copy()}
    return {"candidate_id":CID,"version":"1.0.0","source":"AI_AUTHORED_DESCRIPTOR_FIXTURE",
            "template":template,"content_sha256":digest(template),
            "owner":ACTOR,"scope":SCOPE,"domain":"SYNTHETIC_WORK","grant_id":"c2-fixture",
            "capability":"PURE_SCALE","side_effects":"NONE","review_state":"DRAFT","mode":MODE}
def parse_candidate(raw):
    require(type(raw) is bytes and len(raw)<=4096,"CANDIDATE_BOUND")
    def pairs(xs):
        d={}
        for k,v in xs:
            require(k not in d,"DUPLICATE_FIELD");d[k]=v
        return d
    try:c=json.loads(raw,object_pairs_hook=pairs)
    except (UnicodeError,ValueError,RecursionError) as e:raise GateError("CANDIDATE_PARSE") from e
    require(canonical(c)==canonical(candidate()),"CANDIDATE_NOT_ALLOWLISTED")
    for n,h in SOURCE.items():
        require(hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest()==h,"SOURCE_DRIFT")
    require((CID,"scale") not in CONTRACTS,"REGISTRY_COLLISION")
    return c
def sign(key,role,body):
    return hmac.new(key,b"RANA-I018-TEST:"+role.encode()+b":"+canonical(body),hashlib.sha256).hexdigest()
def signed(keys,role,body):
    return {"role":role,"body":body,"mac":sign(keys[role],role,body)}
def verify(keys,role,doc):
    require(type(doc) is dict and set(doc)=={"role","body","mac"} and doc["role"]==role and type(doc["mac"]) is str,"ROLE_EVIDENCE")
    require(hmac.compare_digest(doc["mac"],sign(keys[role],role,doc["body"])),"SIGNATURE_DENIED")
    return doc["body"]
def issue_fixture_grant(keys,c,now,*,expires=None,revoked=False,actor=ACTOR,scope=SCOPE):
    return signed(keys,"issuer",{"id":"c2-fixture","candidate_digest":digest(c),"owner":actor,"scope":scope,
        "domain":"SYNTHETIC_WORK","capability":"PURE_SCALE","mode":MODE,"issued":now,
        "expires":now+3600 if expires is None else expires,"revoked":revoked})
def check_grant(keys,c,doc,now):
    g=verify(keys,"issuer",doc)
    expected={"id":c["grant_id"],"candidate_digest":digest(c),"owner":c["owner"],"scope":c["scope"],
        "domain":c["domain"],"capability":c["capability"],"mode":MODE}
    require(type(g) is dict and set(g)==set(expected)|{"issued","expires","revoked"} and all(g[k]==v for k,v in expected.items()),"GRANT_BINDING")
    require(type(g["issued"]) is int and type(g["expires"]) is int and g["issued"]<=now<g["expires"]<=g["issued"]+3600 and g["revoked"] is False,"GRANT_INACTIVE")
    return g
def expected_test():
    return {"vectors":[{"args":{"values":[0,2,1000000],"factor":3},"output":{"values":[0,6,3000000]}},
                       {"args":{"values":[5],"factor":0},"output":{"values":[0]}}],
            "existing_adapter":"python.fixed/scale","candidate_executed":False,"result":"PASS"}
def test_fixture_template():
    # Only the already-authorized, frozen B3 adapter is tested; not a candidate invocation.
    a=PythonFixed();proof=expected_test()
    for vector in proof["vectors"]:
        x=vector["args"];out=a.execute(CONTRACT,"c2-proof",x,lambda:None)
        require(schema(CONTRACT.input_fields,x) and schema(CONTRACT.output_fields,out)
                and out==vector["output"] and a.verify(CONTRACT,"c2-proof",x,out,lambda:None),"TEMPLATE_TEST_UNKNOWN")
    return proof
def expected_evidence(stage):
    return {"TESTED":expected_test(),"REVIEWED":{"policy":"STATIC_TEMPLATE_ONLY","source":"PINNED_SHA256","side_effects":"NONE"},
            "APPROVED":{"decision":"TEST_APPROVAL","production":False},
            "ENABLED":{"decision":"SIMULATED_ENABLE","dispatch":False,"registry_install":False}}[stage]
def attest_fixture(keys,c,stage,previous,grant,now):
    role=STAGE_ROLES[stage]
    evidence=test_fixture_template() if stage=="TESTED" else expected_evidence(stage)
    return signed(keys,role,{"candidate_digest":digest(c),"stage":stage,"previous":previous,
        "grant_digest":digest(grant),"time":now,"mode":MODE,"evidence":evidence})
def check_attestation(keys,c,stage,previous,grant,now,a):
    body=verify(keys,STAGE_ROLES[stage],a)
    t=body.get("time") if type(body) is dict else None
    require(type(t) is int and 0<=now-t<=2,"ATTESTATION_TIME")
    check_grant(keys,c,grant,t)
    expected={"candidate_digest":digest(c),"stage":stage,"previous":previous,
        "grant_digest":digest(grant),"time":t,"mode":MODE,"evidence":expected_evidence(stage)}
    require(canonical(body)==canonical(expected),"ATTESTATION_BINDING")
def seed(root):
    init(root,False)
    create_file(root/"c2-fixture-keys",b"".join(secrets.token_bytes(32) for _ in ROLES))
def load_fixture_keys(root):
    f=root/"c2-fixture-keys";check_file(f);require(f.stat().st_mode&0o077==0,"KEY_PERMISSIONS")
    with os.fdopen(os.open(f,os.O_RDONLY|os.O_NOFOLLOW),"rb") as stream:raw=stream.read(161)
    require(len(raw)==160,"KEY_LENGTH")
    keys=dict(zip(ROLES,[raw[i:i+32] for i in range(0,160,32)]))
    require(len(set(keys.values()))==len(ROLES),"ROLE_KEY_COLLISION")
    return keys

class CandidateRegistry:
    def __init__(self,j,keys,clock=lambda:int(time.time())):
        self.j=j;self.keys=keys;self.clock=clock
    def history(self,c,now):
        h=events(self.j,STREAM)
        require(len(h)<=len(STAGES),"HISTORY_LIMIT")
        for i,e in enumerate(h):
            stage=STAGES[i];p=e["payload"]
            require(e["event_type"]=="C2_"+stage and set(p)=={"candidate","grant","attestation","time","mode"} and canonical(p["candidate"])==canonical(c) and p["mode"]==MODE,"HISTORY_CONFLICT")
            t=p["time"]
            require(type(t) is int and t<=now and (i==0 or h[i-1]["payload"]["time"]<=t),"HISTORY_TIME")
            check_grant(self.keys,c,p["grant"],t)
            if i==0:require(p["attestation"] is None,"DRAFT_EVIDENCE")
            else:check_attestation(self.keys,c,stage,h[i-1]["event_hash"],p["grant"],t,p["attestation"])
        return h
    def inspect(self,raw,grant):
        c=parse_candidate(raw);now=self.clock();check_grant(self.keys,c,grant,now)
        h=self.history(c,now)
        return {"state":STAGES[len(h)-1] if h else "ABSENT","mode":MODE,"candidate_digest":digest(c),
                "receipt_hashes":[e["event_hash"] for e in h],"dispatch_allowed":False,"installed":False}
    def transition(self,raw,grant,stage,attestation=None):
        c=parse_candidate(raw);now=self.clock();check_grant(self.keys,c,grant,now)
        h=self.history(c,now);i=len(h)
        require(i<len(STAGES) and stage==STAGES[i],"TRANSITION_DENIED")
        if i==0:require(attestation is None,"DRAFT_EVIDENCE")
        else:check_attestation(self.keys,c,stage,h[-1]["event_hash"],grant,now,attestation)
        end=self.clock()
        require(0<=end-now<=2,"TRANSITION_TIME_DRIFT")
        check_grant(self.keys,c,grant,end)
        p={"candidate":c,"grant":grant,"attestation":attestation,"time":now,"mode":MODE}
        e=create_event(stream_id=STREAM,sequence=i+1,event_id=STREAM+"-"+str(i+1),event_type="C2_"+stage,
            occurred_at_ms=now*1000,task_id="c2-scale-preview",payload=p,previous_event_hash=h[-1]["event_hash"] if h else GENESIS_HASH)
        self.j.append(e)
        return self.inspect(raw,grant)
    def dispatch(self,*args,**kwargs):
        raise GateError("C2_02_HOLD_NO_CANDIDATE_EXECUTION")

def fixture_action(root,stage,now=None):
    fixed=now
    clock=(lambda:int(time.time())) if fixed is None else (lambda:fixed)
    now=clock()
    with open_root(root) as (_,p,d):
        keys=load_fixture_keys(root);c=candidate();raw=canonical(c)
        g=issue_fixture_grant(keys,c,now)
        r=CandidateRegistry(p.j,keys,clock)
        if stage=="inspect":return r.inspect(raw,g)
        if stage=="dispatch":return r.dispatch(raw,g)
        prior=r.inspect(raw,g)["receipt_hashes"]
        a=None if stage=="DRAFT" else attest_fixture(keys,c,stage,prior[-1] if prior else GENESIS_HASH,g,now)
        return r.transition(raw,g,stage,a)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",required=True,type=Path)
    p.add_argument("--init",action="store_true");p.add_argument("--stage",required=True,choices=[*STAGES,"inspect","dispatch"])
    a=p.parse_args()
    if a.init:seed(a.root)
    try:print(json.dumps(fixture_action(a.root,a.stage),sort_keys=True))
    except Exception as e:
        print(json.dumps({"state":"UNKNOWN" if "UNKNOWN" in str(e) else "HOLD","mode":MODE,"reason":str(e),"dispatch_allowed":False},sort_keys=True))
        raise SystemExit(2)
