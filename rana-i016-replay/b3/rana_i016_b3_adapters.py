"""B3: pure fixed Python operations, offline API and MCP-shaped mock bridges.
No arbitrary code, execution of model text, imports from inputs, filesystem/network,
credentials or remote transport. Trusted in-process fixture only.
"""
from rana_i016_b3_registry import GateError,digest,valid
from rana_i003_controlled_ingress import canonical
import json
from types import MappingProxyType

class PythonFixed:
    def execute(self,c,rid,a,guard):
        guard()
        xs=a["values"]
        if not valid("int_vector",xs):raise GateError("RESOURCE_BOUND")
        if c.capability=="statistics":
            result={"count":len(xs),"sum":sum(xs),"min":min(xs),"max":max(xs)}
        elif c.capability=="scale" and valid("factor",a["factor"]):
            result={"values":[x*a["factor"] for x in xs]}
        else:raise GateError("FIXED_CAPABILITY_DENIED")
        guard();return result
    def verify(self,c,rid,a,out,guard):
        guard();xs=a["values"]
        # Separate bounded arithmetic check, not an independent external reviewer.
        if c.capability=="statistics":
            ordered=sorted(xs);total=0
            for x in ordered:total+=x
            return out=={"count":len(ordered),"sum":total,"min":ordered[0],"max":ordered[-1]}
        if c.capability=="scale":
            return len(out["values"])==len(xs) and all(y==sum([x]*a["factor"]) for x,y in zip(xs,out["values"]))
        return False

DATA=MappingProxyType({1:20,2:7})
API_ID="fixture-api-inventory"
MCP_ID="fixture-mcp-inventory"
VERSION="1.0.0"
PROTOCOL="2025-06-18"
# Static contract anchored locally, manifest cannot grant rights or install tools.
def manifest():
    return [{"name":"inventory_lookup","description":"Offline synthetic lookup",
             "inputSchema":{"type":"object","properties":{"record_id":{"type":"integer","enum":[1,2]}},"required":["record_id"],"additionalProperties":False},
             "outputSchema":{"type":"object","properties":{"record_id":{"type":"integer","enum":[1,2]},"quantity":{"type":"integer","minimum":0,"maximum":2147483647}},"required":["record_id","quantity"],"additionalProperties":False}}]
MANIFEST_DIGEST=digest(manifest())
def bounded_copy(x):
    raw=canonical(x)
    if len(raw)>4096:raise GateError("MOCK_MESSAGE_BOUND")
    return json.loads(raw)
class APIMock:
    def exchange(self,req):
        # No address, client, network or credential field exists.
        if set(req)!={"service","version","operation","request_id","args","mode"} or (req["service"],req["version"],req["operation"],req["mode"])!=(API_ID,VERSION,"lookup","MOCK"):raise GateError("API_REQUEST")
        a=req["args"];i=a["record_id"]
        return {"service":API_ID,"version":VERSION,"request_digest":digest(req),"status":200,"mode":"MOCK","data":{"record_id":i,"quantity":DATA[i]}}
class APIMockAdapter:
    def __init__(self):self.mock=APIMock();self.evidence={}
    def request(self,rid,a):return {"service":API_ID,"version":VERSION,"operation":"lookup","request_id":rid,"args":a,"mode":"MOCK"}
    def parse(self,req,res):
        if type(res) is not dict or set(res)!={"service","version","request_digest","status","mode","data"} or (res["service"],res["version"],res["request_digest"],res["status"],res["mode"])!=(API_ID,VERSION,digest(req),200,"MOCK"):
            raise GateError("API_RESPONSE_BINDING")
        i=req["args"]["record_id"]
        if res["data"]!={"record_id":i,"quantity":DATA[i]}:raise GateError("API_RESULT_SCHEMA")
        return {**res["data"],"source":API_ID,"request_digest":digest(req),"mode":"MOCK","trust":"UNTRUSTED_EXTERNAL_DATA"}
    def execute(self,c,rid,a,guard):
        guard();req=self.request(rid,a);res=bounded_copy(self.mock.exchange(bounded_copy(req)));guard()
        out=self.parse(req,res);self.evidence[rid]=res;return out
    def verify(self,c,rid,a,out,guard):
        guard();r=self.evidence.pop(rid,None)
        return r is not None and out==self.parse(self.request(rid,a),r)

class MCPMock:
    """Minimal JSON-RPC-shaped in-process mock, not a full MCP implementation."""
    def exchange(self,req):
        m=req["method"];rid=req["id"]
        if req["jsonrpc"]!="2.0":raise GateError("MCP_RPC")
        if m=="initialize":
            result={"protocolVersion":PROTOCOL,"capabilities":{"tools":{}},"serverInfo":{"name":MCP_ID,"version":VERSION}}
        elif m=="tools/list":result={"tools":manifest()}
        elif m=="tools/call" and req["params"]["name"]=="inventory_lookup":
            i=req["params"]["arguments"]["record_id"]
            result={"content":[{"type":"text","text":canonical({"record_id":i,"quantity":DATA[i]}).decode("ascii")}],
                    "structuredContent":{"record_id":i,"quantity":DATA[i]},"isError":False}
        else:raise GateError("MCP_METHOD_DENIED")
        return {"jsonrpc":"2.0","id":rid,"result":result}
class MCPMockAdapter:
    def __init__(self):self.mock=MCPMock();self.evidence={}
    def requests(self,rid,a):
        return [{"jsonrpc":"2.0","id":rid+"-init","method":"initialize","params":{"protocolVersion":PROTOCOL,"capabilities":{},"clientInfo":{"name":"RANA-B3-offline","version":VERSION}}},
            {"jsonrpc":"2.0","id":rid+"-list","method":"tools/list","params":{}},
            {"jsonrpc":"2.0","id":rid+"-call","method":"tools/call","params":{"name":"inventory_lookup","arguments":a}}]
    def envelope(self,q,r):
        if type(r) is not dict or set(r)!={"jsonrpc","id","result"} or r["jsonrpc"]!="2.0" or r["id"]!=q["id"] or type(r["result"]) is not dict:raise GateError("MCP_RESPONSE_BINDING")
        return r["result"]
    def validate_at(self,n,q,r):
        v=self.envelope(q,r)
        if n==0:
            if v!={"protocolVersion":PROTOCOL,"capabilities":{"tools":{}},"serverInfo":{"name":MCP_ID,"version":VERSION}}:raise GateError("MCP_SERVER_IDENTITY")
        elif n==1:
            if set(v)!={"tools"} or digest(v["tools"])!=MANIFEST_DIGEST:raise GateError("MCP_MANIFEST_DENIED")
        else:
            i=q["params"]["arguments"]["record_id"];expected={"record_id":i,"quantity":DATA[i]}
            if v!={"content":[{"type":"text","text":canonical(expected).decode("ascii")}],"structuredContent":expected,"isError":False}:raise GateError("MCP_RESULT_SCHEMA")
        return v
    def parse(self,qs,rs):
        if len(rs)!=3:raise GateError("MCP_EVIDENCE")
        for n,(q,r) in enumerate(zip(qs,rs)):v=self.validate_at(n,q,r)
        return {**v["structuredContent"],"source":MCP_ID,"request_digest":digest(qs[-1]),
                "manifest_digest":MANIFEST_DIGEST,"mode":"MOCK","trust":"UNTRUSTED_EXTERNAL_DATA"}
    def execute(self,c,rid,a,guard):
        qs=self.requests(rid,a);rs=[]
        for n,q in enumerate(qs):
            guard();r=bounded_copy(self.mock.exchange(bounded_copy(q)));guard()
            self.validate_at(n,q,r);rs.append(r)
        out=self.parse(qs,rs);self.evidence[rid]=rs;return out
    def verify(self,c,rid,a,out,guard):
        guard();rs=self.evidence.pop(rid,None)
        return rs is not None and out==self.parse(self.requests(rid,a),rs)
