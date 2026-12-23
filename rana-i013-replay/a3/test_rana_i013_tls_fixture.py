import hashlib
import pathlib
import secrets
import socket
import ssl
import subprocess
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from rana_i013_tls_fixture import LoopbackTLSFixture, EndpointError, FIXTURE
from rana_i013_endpoint_contract import encode_fixture_request
from rana_i013_model_port import ModelPort, WORKER, WORKER_SHA
from rana_i010_provider import ProcessProvider
from rana_i009_dail_loop import DecisionLoop
from test_rana_i013_endpoint_contract import ContractTests, response
from test_rana_i013_model_port import ModelTests

class Gateway:
    def __init__(self,cert,key,token,handler):
        self.cert,self.key,self.token,self.handler=cert,key,token,handler
        self.listener=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self.listener.bind(("127.0.0.1",0));self.listener.listen(1);self.listener.settimeout(3)
        self.port=self.listener.getsockname()[1]
        self.requests=[];self.errors=[]
        self.thread=threading.Thread(target=self.serve,daemon=True)
    def __enter__(self):
        self.thread.start();return self
    def __exit__(self,*args):
        self.listener.close();self.thread.join(4)
        if self.thread.is_alive(): raise AssertionError("fixture thread not stopped")
    def serve(self):
        try:
            conn,_=self.listener.accept()
            with conn:
                conn.settimeout(2)
                ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
                ctx.load_cert_chain(self.cert,self.key)
                with ctx.wrap_socket(conn,server_side=True) as tls:
                    buf=b""
                    while b"\r\n\r\n" not in buf:
                        part=tls.recv(4096)
                        if not part: return
                        buf+=part
                        if len(buf)>12000: raise ValueError("fixture request bounds")
                    head,body=buf.split(b"\r\n\r\n",1)
                    lines=head.split(b"\r\n")
                    auth=[x for x in lines if x.startswith(b"Authorization: ")]
                    if auth!=[b"Authorization: Bearer "+self.token.encode()]:
                        tls.sendall(response(b"",b"HTTP/1.1 401 Unauthorized"))
                    else:
                        length=int(next(x.split(b": ")[1] for x in lines if x.startswith(b"Content-Length: ")))
                        while len(body)<length:
                            part=tls.recv(4096)
                            if not part: return
                            body+=part
                        self.requests.append(body)
                        # Only the validated model body reaches the worker.
                        tls.sendall(self.handler(body))
                    try: tls.unwrap().close()
                    except OSError: pass
        except (OSError,ValueError) as e:
            self.errors.append(type(e).__name__)

class Certs:
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
        cls.rootcert=pathlib.Path(cls.tmp.name)
        def make(name,dns):
            cert=cls.rootcert/(name+".pem"); key=cls.rootcert/(name+".key")
            subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-keyout",str(key),"-out",str(cert),"-days","1","-subj","/CN="+dns,"-addext","subjectAltName=DNS:"+dns],check=True,capture_output=True,timeout=15)
            pin=hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.read_text())).hexdigest()
            return cert,key,pin
        cls.cert,cls.tls_key,cls.pin=make("correct","i013.invalid")
        cls.other,cls.otherkey,cls.otherpin=make("wrong","wrong.invalid")
    def configure(self,server,**kwargs):
        cfg=dict(port=server.port,ca_file=self.cert,peer_sha256=self.pin,fixture_token=server.token)
        cfg.update(kwargs);return LoopbackTLSFixture(**cfg)
    def server(self,handler,cert=None,key=None):
        return Gateway(cert or self.cert,key or self.tls_key,"fixture-"+secrets.token_hex(16),handler)

class TLSTests(Certs,unittest.TestCase):
    def setUp(self):
        c=ContractTests();c.setUp();self.wire=c.wire;self.body=c.body
    def test_actual_tls_roundtrip(self):
        with self.server(lambda body:response(self.body)) as s:
            client=self.configure(s)
            self.assertEqual(client.exchange(self.wire),self.body)
            self.assertNotIn(s.token,repr(client))
        self.assertEqual(s.requests,[self.wire]);self.assertNotIn(s.token.encode(),s.requests[0])
    def test_wrong_ca_rejected_before_model(self):
        with self.server(lambda body:response(self.body)) as s:
            with self.assertRaisesRegex(EndpointError,"TLS_EXCHANGE_UNKNOWN"):
                self.configure(s,ca_file=self.other).exchange(self.wire)
        self.assertEqual(s.requests,[])
    def test_wrong_hostname_rejected(self):
        with self.server(lambda body:response(self.body),self.other,self.otherkey) as s:
            with self.assertRaisesRegex(EndpointError,"TLS_EXCHANGE_UNKNOWN"):
                self.configure(s,ca_file=self.other,peer_sha256=self.otherpin).exchange(self.wire)
        self.assertEqual(s.requests,[])
    def test_wrong_pin_rejected_before_model(self):
        with self.server(lambda body:response(self.body)) as s:
            with self.assertRaisesRegex(EndpointError,"PEER_PIN_MISMATCH"):
                self.configure(s,peer_sha256="0"*64).exchange(self.wire)
        self.assertEqual(s.requests,[])
    def test_wrong_token_rejected(self):
        with self.server(lambda body:response(self.body)) as s:
            with self.assertRaisesRegex(EndpointError,"HTTP_STATUS_NOT_OK"):
                self.configure(s,fixture_token="fixture-"+"0"*32).exchange(self.wire)
        self.assertEqual(s.requests,[])
    def test_real_credential_format_rejected(self):
        with self.assertRaisesRegex(EndpointError,"FIXTURE_TOKEN_ONLY"):
            LoopbackTLSFixture(443,self.cert,self.pin,"not-a-fixture")
    def test_no_socket_on_invalid_model_wire(self):
        c=LoopbackTLSFixture(443,self.cert,self.pin,"fixture-"+"a"*32)
        with patch("rana_i013_tls_fixture.socket.socket") as sock:
            with self.assertRaises(Exception): c.exchange(b"{}")
            sock.assert_not_called()
    def test_redirect_not_followed(self):
        with self.server(lambda body:response(b"",b"HTTP/1.1 302 Found",b"Location: https://other.invalid\r\n")) as s:
            with self.assertRaisesRegex(EndpointError,"HTTP_STATUS_NOT_OK"):
                self.configure(s).exchange(self.wire)
        self.assertEqual(len(s.requests),1)
    def test_timeout(self):
        def slow(body): time.sleep(.4);return response(self.body)
        with self.server(slow) as s:
            start=time.monotonic()
            with self.assertRaisesRegex(EndpointError,"TLS_EXCHANGE_UNKNOWN|TLS_DEADLINE"):
                self.configure(s,timeout=.15).exchange(self.wire)
            self.assertLess(time.monotonic()-start,.8)

class TLSIntegratedTests(Certs,unittest.TestCase):
    setUp=ModelTests.setUp
    new_dispatch=ModelTests.new_dispatch
    rows=ModelTests.rows
    receipts=ModelTests.receipts
    make=ModelTests.make
    def test_real_tls_worker_closed_loop(self):
        transport=ProcessProvider(WORKER,WORKER_SHA)
        original=transport._exchange
        with self.server(lambda body:response(original(body))) as s:
            p=ModelPort(self.proof.j,self.d.clock,"tls",transport,lambda *a:True)
            with patch.object(transport,"_exchange",side_effect=self.configure(s).exchange) as call:
                self.assertEqual(DecisionLoop(self.d,self.proof.j,p).run("tls",10)["state"],"OBSERVED_NO_ACTION")
                self.assertEqual(call.call_count,1)
            self.assertNotIn(s.token,str(self.proof.j.read_bundle("i013-tls")))
        self.assertEqual(len(s.requests),1)
        self.assertNotIn(s.token.encode(),s.requests[0])
        self.assertEqual(self.receipts(),0)
    def test_tls_failure_unknown_no_retry(self):
        transport=ProcessProvider(WORKER,WORKER_SHA)
        with self.server(lambda body:response(b"",b"HTTP/1.1 503 Unavailable")) as s:
            p=ModelPort(self.proof.j,self.d.clock,"tlsfail",transport,lambda *a:True)
            with patch.object(transport,"_exchange",side_effect=self.configure(s).exchange) as call:
                self.assertEqual(DecisionLoop(self.d,self.proof.j,p).run("tlsfail",10)["state"],"HOLD")
                self.assertEqual(DecisionLoop(self.d,self.proof.j,p).run("tlsfail",10)["state"],"RECORDED_METADATA")
                self.assertEqual(call.call_count,1)
            self.assertEqual(self.proof.j.read_bundle("i013-tlsfail")["events"][-1]["payload"]["state"],"UNKNOWN")
        self.assertEqual(len(s.requests),1)
        self.assertEqual(self.receipts(),0)
