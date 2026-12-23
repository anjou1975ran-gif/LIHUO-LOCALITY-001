"""I019 isolated C2-02A static extension of frozen B3 registry; same admission and receipt ledger.
Trusted fixture provisioner only. No dynamic registration, host or arbitrary code.
Deadline checks are cooperative at boundaries, not forced cancellation.
"""
from dataclasses import dataclass
from types import MappingProxyType
import hashlib,re,time,base64,ipaddress
from rana_i003_controlled_ingress import canonical
from rana_i004_sqlite_readonly import ACTOR,SCOPE
from rana_i013_a6_recovery import events
from rec_l1 import create_event,GENESIS_HASH

def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
class GateError(ValueError):pass
@dataclass(frozen=True)
class Contract:
    tool:str; version:str; capability:str; input_fields:tuple; output_fields:tuple
    domain:str="SYNTHETIC_WORK"; scope:str=SCOPE
    timeout_ms:int=5000; retry:str="NEVER_AFTER_ADMISSION"; revoke:str="BOUNDARY_RECHECK"
    @property
    def descriptor(self):
        return {"tool":self.tool,"version":self.version,"capability":self.capability,
                "input_schema":dict(self.input_fields),"output_schema":dict(self.output_fields),
                "domain":self.domain,"scope":self.scope,"effect":"MUTATION" if self.capability in ("update","create") else "READ_ONLY",
                "timeout_ms":self.timeout_ms,"retry":self.retry,"revocation":self.revoke,
                "idempotency":"REQUEST_ID_NO_REDISPATCH","receipt":"VERIFIED_RESULT_DIGEST","uncertain":"UNKNOWN"}
EXTERNAL_OUTPUT=(("source","url"),("body_b64","b64"),("body_sha256","hex"),("peer","public_ip"),("tls_sha256","hex"),("content_type","text"),("trust","untrusted"),("mode","mode"))
CONTRACTS=MappingProxyType({(c.tool,c.capability):c for c in (
    Contract("sqlite.inventory","1.0.0","select",(),(("quantity","int"),)),
    Contract("sqlite.inventory","1.0.0","update",(("expected","int"),("target","int")),(("quantity","int"),("receipt_digest","hex"))),
    Contract("file.workspace","1.0.0","read",(("name","name"),),(("content","text"),)),
    Contract("file.workspace","1.0.0","create",(("name","name"),("content","text")),(("content_digest","hex"),)),
    Contract("file.workspace","1.0.0","search",(("prefix","prefix"),),(("names","names"),)),
    Contract("github.public","1.0.0","metadata",(("repo","text"),),EXTERNAL_OUTPUT,timeout_ms=15000),
    Contract("github.public","1.0.0","issue",(("repo","text"),("number","int")),EXTERNAL_OUTPUT,timeout_ms=15000),
    Contract("github.public","1.0.0","commit",(("repo","text"),("sha","sha1")),EXTERNAL_OUTPUT,timeout_ms=15000),
    Contract("github.public","1.0.0","file",(("repo","text"),("sha","sha1"),("path","text")),EXTERNAL_OUTPUT,timeout_ms=15000),
    Contract("web.public","1.0.0","get",(("url","url"),),EXTERNAL_OUTPUT,timeout_ms=15000),
    Contract("python.fixed","1.0.0","statistics",(("values","int_vector"),),(("count","int"),("sum","int"),("min","int"),("max","int"))),
    Contract("python.fixed","1.0.0","scale",(("values","int_vector"),("factor","factor")),(("values","scaled_vector"),)),
    Contract("candidate.scale-preview","1.0.0","scale",(("values","int_vector"),("factor","factor")),(("values","scaled_vector"),)),
    Contract("api.mock","1.0.0","lookup",(("record_id","small_id"),),(("record_id","small_id"),("quantity","int"),("source","text"),("request_digest","hex"),("mode","mock_only"),("trust","untrusted"))),
    Contract("mcp.mock","1.0.0","lookup",(("record_id","small_id"),),(("record_id","small_id"),("quantity","int"),("source","text"),("request_digest","hex"),("manifest_digest","hex"),("mode","mock_only"),("trust","untrusted"))),
)})
def valid(k,v):
    if k=="int":return type(v) is int and 0<=v<=2**31-1
    if k=="name":return type(v) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}\.txt",v) is not None
    if k=="prefix":return type(v) is str and re.fullmatch(r"[A-Za-z0-9_-]{0,48}",v) is not None
    if k=="text":return type(v) is str and len(v)<=4096 and v.isascii() and "\x00" not in v
    if k=="hex":return type(v) is str and re.fullmatch(r"[a-f0-9]{64}",v) is not None
    if k=="names":return type(v) is list and len(v)<=64 and v==sorted(set(v)) and all(valid("name",x) for x in v)
    if k=="sha1":return type(v) is str and re.fullmatch(r"[a-f0-9]{40}",v) is not None
    if k=="url":return type(v) is str and 0<len(v)<=512 and v.isascii() and all(32<ord(c)<127 for c in v)
    if k=="b64":
        if type(v) is not str or len(v)>87384:return False
        try:return len(base64.b64decode(v,validate=True))<=65536
        except (ValueError,TypeError):return False
    if k=="public_ip":
        try:
            ip=ipaddress.ip_address(v)
            return type(v) is str and ip.is_global and not (ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local or getattr(ip,"ipv4_mapped",None))
        except ValueError:return False
    if k=="untrusted":return v=="UNTRUSTED_EXTERNAL_DATA"
    if k=="mode":return v in ("MOCK","LIVE")
    if k=="int_vector":return type(v) is list and 1<=len(v)<=256 and all(type(x) is int and 0<=x<=1000000 for x in v)
    if k=="scaled_vector":return type(v) is list and 1<=len(v)<=256 and all(type(x) is int and 0<=x<=10000000 for x in v)
    if k=="factor":return type(v) is int and 0<=v<=10
    if k=="small_id":return type(v) is int and v in (1,2)
    if k=="mock_only":return v=="MOCK"
    return False
def schema(fields,data):
    return type(data) is dict and set(data)=={k for k,_ in fields} and all(valid(t,data[k]) for k,t in fields)
def request(rid,tool,cap,args,candidate_digest=None):
    return {"id":rid,"actor":ACTOR,"scope":SCOPE,"domain":"SYNTHETIC_WORK","tool":tool,"version":"1.0.0","capability":cap,"args":args,"candidate_digest":candidate_digest}
class Registry:
    def __init__(self,journal,adapters,authority,clock=time.monotonic_ns):
        if set(adapters)!={"sqlite.inventory","file.workspace","github.public","web.public","python.fixed","api.mock","mcp.mock","candidate.scale-preview"}:raise GateError("ADAPTER_SET")
        self.j=journal;self.adapters=MappingProxyType(dict(adapters));self.authority=authority;self.clock=clock
    def _append(self,rid,kind,payload,prev=None):
        seq=1 if prev is None else 2
        e=create_event(stream_id="i014-"+rid,sequence=seq,event_id="i014-"+rid+"-"+str(seq),
          event_type=kind,occurred_at_ms=100,task_id=rid,payload=payload,previous_event_hash=GENESIS_HASH if prev is None else prev["event_hash"])
        self.j.append(e);return e
    def run(self,r):
        if type(r) is not dict or set(r)!={"id","actor","scope","domain","tool","version","capability","args","candidate_digest"}:raise GateError("REQUEST_SCHEMA")
        rid=r["id"]
        if type(rid) is not str or not re.fullmatch(r"[A-Za-z0-9_-]{1,24}",rid):raise GateError("REQUEST_ID")
        if any(type(r[k]) is not str for k in ("actor","scope","domain","tool","version","capability")):raise GateError("REQUEST_TYPE")
        if r["candidate_digest"] is not None and not valid("hex",r["candidate_digest"]):raise GateError("CANDIDATE_DIGEST")
        c=CONTRACTS.get((r["tool"],r["capability"]))
        if c is None or (r["version"],r["scope"],r["domain"],r["actor"])!=(c.version,c.scope,c.domain,ACTOR) or not schema(c.input_fields,r["args"]):raise GateError("CONTRACT_DENIED")
        # Copy untrusted candidate before authorization; adapters only receive bounded args.
        import json
        r=json.loads(canonical(r));rd=digest(r);cd=digest(c.descriptor)
        deadline=self.clock()+c.timeout_ms*1000000
        def guard():
            if self.clock()>=deadline:raise GateError("TIMEOUT")
            if self.authority(ACTOR,c.scope,c.domain,c.tool,c.version,c.capability) is not True:raise GateError("AUTHORITY_DENIED")
        guard()
        prior=events(self.j,"i014-"+rid)
        bound={"request_digest":rd,"contract_digest":cd,"tool":c.tool,"capability":c.capability}
        if prior:
            if prior[0]["payload"]!=bound or [e["event_type"] for e in prior] not in (["B0_ADMITTED"],["B0_ADMITTED","B0_FINISHED"]):raise GateError("HISTORY_CONFLICT")
            guard()
            if len(prior)==1:return {"state":"UNKNOWN","reason":"ADMITTED_UNFINISHED"}
            p=prior[1]["payload"]
            if p.get("request_digest")!=rd or p.get("contract_digest")!=cd:raise GateError("RECEIPT_BINDING")
            return {"state":"RECORDED_METADATA","prior_state":p["state"],"receipt_digest":p["receipt_digest"],"reason":p["reason"]}
        first=self._append(rid,"B0_ADMITTED",bound)
        adapter=self.adapters[c.tool]
        try:
            guard();out=adapter.execute(c,rid,r["args"],guard);guard()
            if not schema(c.output_fields,out):raise GateError("OUTPUT_SCHEMA")
            if adapter.verify(c,rid,r["args"],out,guard) is not True:raise GateError("EVIDENCE_MISSING")
            guard()
            result={"state":"CONFIRMED","reason":"EXTERNAL_RESPONSE_VERIFIED" if c.tool in ("github.public","web.public") else ("OFFLINE_MOCK_RESPONSE_VERIFIED" if c.tool in ("api.mock","mcp.mock") else ("FIXED_COMPUTATION_VERIFIED" if c.tool in ("python.fixed","candidate.scale-preview") else "INDEPENDENT_READBACK")),"output":out}
        except GateError as e:result={"state":"UNKNOWN","reason":str(e)}
        except Exception:result={"state":"UNKNOWN","reason":"ADAPTER_OUTCOME_UNCONFIRMED"}
        receipt=digest({"request_digest":rd,"contract_digest":cd,"result":result})
        self._append(rid,"B0_FINISHED",{"request_digest":rd,"contract_digest":cd,"state":result["state"],"reason":result["reason"],"receipt_digest":receipt},first)
        return {**result,"receipt_digest":receipt}
