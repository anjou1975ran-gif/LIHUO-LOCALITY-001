import tempfile, unittest, subprocess, sys, copy
from unittest.mock import patch
from rana_i019_c2_load import *
from rana_i016_b3_registry import Registry as OldRegistry

class C2ATests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root"
        seed(self.root)
        self.now=100;self.clock=lambda:self.now
        self.raw=canonical(c2.candidate());self.r=request()
    def ready(self):
        for s in c2.STAGES:c2.fixture_action(self.root,s,self.now)
    def loaded(self,ttl=120):
        self.ready();return authorize(self.root,self.raw,self.clock,ttl)
    def runit(self,r=None,raw=None,wrap=None):
        return dispatch(self.root,self.raw if raw is None else raw,self.r if r is None else r,self.clock,wrap)
    def reject(self,fn,reason):
        with self.assertRaisesRegex(ValueError,reason):fn()
    def count(self):
        with open_root(self.root) as (_,p,d):return len(events(p.j,"i014-"+self.r["id"]))
    def process(self,action,*args,code=0):
        p=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("rana_i019_c2_load.py")),"--root",str(self.root),"--action",action,*args],capture_output=True,text=True,timeout=30)
        self.assertEqual(p.returncode,code,p.stdout+p.stderr)
        return json.loads(p.stdout) if code!=77 else None
    def test_no_load_before_candidate_ready(self):
        self.reject(lambda:authorize(self.root,self.raw,self.clock),"CANDIDATE_NOT_READY")
        self.assertEqual(self.count(),0)
    def test_simulated_enabled_not_authorized(self):
        self.ready()
        self.reject(self.runit,"LOAD_NOT_AUTHORIZED");self.assertEqual(self.count(),0)
    def test_real_calculation_receipt_reentry(self):
        self.loaded();a=self.runit()["result"]
        self.assertEqual(a["output"],{"values":[6,21,30]});self.assertEqual(a["state"],"CONFIRMED")
        def wrap(adapters):
            adapters[CID].execute=lambda *x: self.fail("redispatched")
        b=self.runit(wrap=wrap)["result"]
        self.assertEqual((b["state"],b["prior_state"],b["receipt_digest"]),("RECORDED_METADATA","CONFIRMED",a["receipt_digest"]))
        self.assertEqual(self.count(),2)
    def test_no_second_load(self):
        self.loaded()
        self.reject(lambda:authorize(self.root,self.raw,self.clock),"LOAD_ALREADY_ISSUED")
    def test_revoke_before_effect(self):
        self.loaded();revoke(self.root,self.raw,self.clock)
        self.reject(self.runit,"LOAD_REVOKED");self.assertEqual(self.count(),0)
    def test_revoked_after_receipt(self):
        self.loaded();self.runit();revoke(self.root,self.raw,self.clock)
        self.reject(self.runit,"LOAD_REVOKED");self.assertEqual(self.count(),2)
        self.reject(lambda:authorize(self.root,self.raw,self.clock),"LOAD_ALREADY_ISSUED")
    def test_expiry(self):
        self.loaded(ttl=1);self.now+=1
        self.reject(self.runit,"LOAD_EXPIRED");self.assertEqual(self.count(),0)
    def test_expiry_after_receipt(self):
        self.loaded(ttl=1);self.runit();self.now+=1
        self.reject(self.runit,"LOAD_EXPIRED");self.assertEqual(self.count(),2)
    def test_wrong_actor_scope_version_capability(self):
        self.loaded()
        for k,v in (("actor","other"),("scope","other"),("version","2.0"),("capability","exec"),("domain","other"),("candidate_digest","0"*64)):
            self.reject(lambda:self.runit({**self.r,k:v}),"LOAD_BINDING")
        self.assertEqual(self.count(),0)
    def test_request_replay_new_id_denied(self):
        self.loaded();self.runit()
        self.reject(lambda:self.runit({**self.r,"id":"new-id"}),"LOAD_BINDING")
        self.assertEqual(self.count(),2)
    def test_data_bounds(self):
        self.loaded()
        for args in ({"values":[1000001],"factor":1},{"values":[True],"factor":1},{"values":[1],"factor":11},{"values":[1],"factor":2,"code":"x"}):
            self.reject(lambda:self.runit({**self.r,"args":args}),"LOAD_BINDING")
        self.assertEqual(self.count(),0)
    def test_manifest_tamper(self):
        self.loaded()
        for k,v in (("version","2.0"),("capability","SHELL"),("code","print(1)"),("owner","other")):
            self.reject(lambda:self.runit(raw=canonical({**c2.candidate(),k:v})),"CANDIDATE_NOT_ALLOWLISTED")
    def test_source_drift(self):
        self.loaded()
        with patch.dict(PIN,{"rana_i019_c2_registry.py":"0"*64}):
            self.reject(self.runit,"SOURCE_DRIFT")
        self.assertEqual(self.count(),0)
    def mutate_history(self,fn):
        import rana_i019_c2_load as m
        orig=m.events
        def altered(j,s):
            h=orig(j,s)
            if s==STREAM and h:fn(h)
            return h
        return patch.object(m,"events",altered)
    def test_forged_loader_signature(self):
        self.loaded()
        with self.mutate_history(lambda h:h[0]["payload"]["load"].update(mac="0"*64)):
            self.reject(self.runit,"SIGNATURE_DENIED")
        self.assertEqual(self.count(),0)
    def test_wrong_loader_role(self):
        self.loaded()
        with self.mutate_history(lambda h:h[0]["payload"]["load"].update(role="approver")):
            self.reject(self.runit,"ROLE_EVIDENCE")
    def test_grant_tamper(self):
        self.loaded()
        with self.mutate_history(lambda h:h[0]["payload"]["grant"]["body"].update(expires=9999)):
            self.reject(self.runit,"SIGNATURE_DENIED")
    def test_attestation_tamper(self):
        self.loaded()
        orig=c2.events
        def altered(j,s):
            h=orig(j,s)
            if s==c2.STREAM:h[-1]["payload"]["attestation"]["mac"]="0"*64
            return h
        with patch.object(c2,"events",altered):
            self.reject(self.runit,"SIGNATURE_DENIED")
    def test_role_key_collision(self):
        self.loaded()
        k=c2.load_fixture_keys(self.root)
        (self.root/"c2a-loader-key").write_bytes(k["issuer"])
        self.reject(self.runit,"ROLE_CONFLICT")
    def test_unknown_output_schema(self):
        self.loaded()
        def wrap(a):a[CID].execute=lambda *x:{"values":[True]}
        r=self.runit(wrap=wrap)["result"];self.assertEqual((r["state"],r["reason"]),("UNKNOWN","OUTPUT_SCHEMA"))
        self.assertEqual(self.runit()["result"]["prior_state"],"UNKNOWN")
    def test_unknown_verification(self):
        self.loaded()
        def wrap(a):a[CID].verify=lambda *x:False
        r=self.runit(wrap=wrap)["result"];self.assertEqual((r["state"],r["reason"]),("UNKNOWN","EVIDENCE_MISSING"))
        self.assertEqual(self.count(),2)
    def test_actual_crash_gap_fresh_process(self):
        self.now=int(time.time());self.loaded()
        self.process("run","--crash-after-effect",code=77)
        self.assertEqual(self.count(),1)
        r=self.process("run")["result"];self.assertEqual((r["state"],r["reason"]),("UNKNOWN","ADMITTED_UNFINISHED"))
        self.assertEqual(self.count(),1)
    def test_process_reentry_and_persistent_revoke(self):
        self.now=int(time.time());self.loaded()
        a=self.process("run")["result"];b=self.process("run")["result"]
        self.assertEqual(a["receipt_digest"],b["receipt_digest"])
        self.assertEqual(b["state"],"RECORDED_METADATA")
        self.process("revoke")
        self.assertEqual(self.process("run",code=2)["reason"],"LOAD_REVOKED")
        self.assertEqual(self.count(),2)
    def test_frozen_registry_does_not_have_candidate(self):
        self.assertNotIn((CID,"scale"),frozen.CONTRACTS)
        self.assertEqual(len(ext.CONTRACTS),len(frozen.CONTRACTS)+1)
    def test_expiry_during_effect(self):
        self.loaded(ttl=1)
        def wrap(a):
            old=a[CID].execute
            def execute(*args):
                out=old(*args);self.now+=1;return out
            a[CID].execute=execute
        r=self.runit(wrap=wrap)["result"]
        self.assertEqual((r["state"],r["reason"]),("UNKNOWN","AUTHORITY_DENIED"))
        self.reject(self.runit,"LOAD_EXPIRED")
