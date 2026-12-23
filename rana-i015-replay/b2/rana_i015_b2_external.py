"""B2 read-only public external sources. No credentials, arbitrary URL, redirects,
proxy, automatic retries, or external content execution. Trusted transport boundary.
"""
import base64,hashlib,http.client,ipaddress,json,socket,ssl
from dataclasses import dataclass
from urllib.parse import urlsplit
from rana_i015_b2_registry import GateError,valid
REPO="anjou1975ran-gif/LIHUO-LOCALITY-001"
SHA="ba52d113f80cc01f2fc56a3e7285379bd5c1c3b9"
FILE="rana-i014-replay/b0-b1/test_rana_i014_b1.py"
GH="https://api.github.com/repos/"+REPO
WEB="https://example.com/"
MAX=65536
def sha(b):return hashlib.sha256(b).hexdigest()
def public_ip(v):
    if not valid("public_ip",v):raise GateError("SSRF_ADDRESS")
    return str(ipaddress.ip_address(v))
def resolve(host,resolver=socket.getaddrinfo):
    # Reject entire DNS answer set if any address is non-public. Pin one checked IP.
    checked={public_ip(x[4][0]) for x in resolver(host,443,type=socket.SOCK_STREAM)}
    # B2 only dials IPv4; IPv6-only endpoints are outside this fixture profile.
    ips=sorted(x for x in checked if ipaddress.ip_address(x).version==4)
    if not ips:raise GateError("DNS_EMPTY")
    return ips[0]
def source(c,a):
    if c.tool=="web.public":
        if a["url"]!=WEB:raise GateError("WEB_ALLOWLIST")
        return WEB
    if a["repo"]!=REPO:raise GateError("REPO_ALLOWLIST")
    if c.capability=="metadata":return GH
    if c.capability=="issue":
        if a["number"]!=3:raise GateError("ISSUE_ALLOWLIST")
        return GH+"/issues/3"
    if a["sha"]!=SHA:raise GateError("COMMIT_ALLOWLIST")
    if c.capability=="commit":return GH+"/commits/"+SHA
    if c.capability=="file" and a["path"]==FILE:return GH+"/contents/"+FILE+"?ref="+SHA
    raise GateError("FILE_ALLOWLIST")
ALLOWED={GH,GH+"/issues/3",GH+"/commits/"+SHA,GH+"/contents/"+FILE+"?ref="+SHA,WEB}
@dataclass(frozen=True)
class Response:
    source:str;status:int;body:bytes;peer:str;tls_sha256:str;content_type:str;mode:str
class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self,host,ip):
        super().__init__(host,443,timeout=5,context=ssl.create_default_context())
        self.ip=public_ip(ip)
    def connect(self):
        raw=socket.create_connection((self.ip,443),timeout=self.timeout)
        try:
            if public_ip(raw.getpeername()[0])!=self.ip:raise GateError("PEER_MISMATCH")
            self.sock=self._context.wrap_socket(raw,server_hostname=self.host)
        except BaseException:raw.close();raise
class HTTPSGet:
    mode="LIVE"
    def get(self,url,guard):
        if url not in ALLOWED:raise GateError("URL_ALLOWLIST")
        u=urlsplit(url)
        if u.scheme!="https" or u.netloc not in ("api.github.com","example.com"):raise GateError("URL_SCHEME_HOST")
        guard();ip=resolve(u.hostname);guard()
        c=PinnedHTTPS(u.hostname,ip)
        try:
            c.connect();guard()
            cert=sha(c.sock.getpeercert(binary_form=True))
            # Exactly one GET; no auth/header forwarding or redirect implementation.
            path=u.path or "/"
            if u.query:path+="?"+u.query
            c.request("GET",path,headers={"User-Agent":"RANA-B2-readonly-fixture","Accept":"application/vnd.github+json" if u.hostname=="api.github.com" else "text/html","Accept-Encoding":"identity","Connection":"close"})
            r=c.getresponse();guard()
            if 300<=r.status<400:raise GateError("REDIRECT_DENIED")
            if r.status!=200:raise GateError("HTTP_STATUS_"+str(r.status))
            if r.getheader("Content-Encoding","identity").lower()!="identity":raise GateError("ENCODING_DENIED")
            body=r.read(MAX+1);guard()
            if len(body)>MAX:raise GateError("RESPONSE_BOUND")
            ct=r.getheader("Content-Type","").split(";",1)[0].strip().lower()
            return Response(url,r.status,body,ip,cert,ct,self.mode)
        finally:c.close()
def validate_response(c,a,r,url,mode):
    if type(r) is not Response or r.source!=url or r.mode!=mode or not valid("hex",r.tls_sha256):raise GateError("SOURCE_EVIDENCE")
    public_ip(r.peer)
    if 300<=r.status<400:raise GateError("REDIRECT_DENIED")
    if r.status!=200:raise GateError("HTTP_STATUS_"+str(r.status))
    if type(r.body) is not bytes or not 0<len(r.body)<=MAX:raise GateError("RESPONSE_BOUND")
    if c.tool=="web.public":
        if r.content_type not in ("text/html","text/plain"):raise GateError("MEDIA_TYPE")
    else:
        if r.content_type not in ("application/json","application/vnd.github+json"):raise GateError("MEDIA_TYPE")
        try:j=json.loads(r.body)
        except (ValueError,UnicodeError):raise GateError("GITHUB_JSON") from None
        if type(j) is not dict:raise GateError("GITHUB_JSON")
        ok=False
        if c.capability=="metadata":ok=j.get("full_name")==REPO and j.get("private") is False
        elif c.capability=="issue":ok=j.get("number")==a["number"] and j.get("repository_url")==GH and "pull_request" not in j
        elif c.capability=="commit":ok=j.get("sha")==SHA and j.get("url")==GH+"/commits/"+SHA
        elif c.capability=="file":
            if j.get("path")==FILE and j.get("type")=="file" and j.get("encoding")=="base64":
                try:
                    raw=base64.b64decode(j["content"].replace("\n",""),validate=True)
                    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
                    ok=blob==j.get("sha") and len(raw)==j.get("size")
                except (ValueError,KeyError,TypeError,AttributeError):pass
        if not ok:raise GateError("GITHUB_IDENTITY")
    return {"source":url,"body_b64":base64.b64encode(r.body).decode("ascii"),"body_sha256":sha(r.body),
            "peer":r.peer,"tls_sha256":r.tls_sha256,"content_type":r.content_type,"trust":"UNTRUSTED_EXTERNAL_DATA","mode":r.mode}
class ExternalAdapter:
    def __init__(self,transport):
        if transport.mode not in ("MOCK","LIVE"):raise GateError("TRANSPORT_MODE")
        self.transport=transport;self.evidence={}
    def execute(self,c,rid,a,guard):
        url=source(c,a);guard()
        r=self.transport.get(url,guard);guard()
        out=validate_response(c,a,r,url,self.transport.mode)
        self.evidence[rid]=r
        return out
    def verify(self,c,rid,a,out,guard):
        guard();r=self.evidence.pop(rid,None)
        if r is None:return False
        return out==validate_response(c,a,r,source(c,a),self.transport.mode)
