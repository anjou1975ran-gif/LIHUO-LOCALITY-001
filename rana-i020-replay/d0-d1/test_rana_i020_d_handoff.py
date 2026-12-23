import unittest,tempfile,subprocess,sys,sqlite3
from unittest.mock import patch
from rana_i020_d_handoff import *

class D1Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root"
        self.now=100;self.clock=lambda:self.now;seed(self.root,self.now)
    def step(self,actor,**kw):return advance(self.root,actor,self.clock,**kw)
    def through(self,n):
        for i in range(n):self.assertEqual(self.step(OWNERS[i])["step"],STEPS[i])
    def reject(self,fn,reason):
        with self.assertRaisesRegex(ValueError,reason):fn()
    def count(self,i):
        with open_root(self.root) as (_,p,d):return len(events(p.j,"i014-"+req(i)["id"]))
    def quantity(self):
        with open_root(self.root) as (_,p,d):return SQLiteAdapter(d).quantity(lambda:None)
    def process(self,actor,*args,code=0):
        p=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("rana_i020_d_handoff.py")),"--root",str(self.root),"--actor",actor,*args],capture_output=True,text=True,timeout=30)
        self.assertEqual(p.returncode,code,p.stdout+p.stderr);return json.loads(p.stdout) if code!=77 else None
    def test_complete(self):
        self.through(6);a=self.step(B);b=self.step(B)
        self.assertEqual(a,b);self.assertEqual(a["state"],"COMPLETE")
        self.assertEqual(len(a["effect_receipts"]),4);self.assertEqual(len(a["handoff_hashes"]),2)
        self.assertEqual(self.quantity(),20);self.assertEqual((self.root/"files"/"d1-report.txt").read_text(),CONTENT)
        self.assertEqual([self.count(i) for i in (0,1,4,5)],[2]*4)
    def test_fresh_processes(self):
        # Separate root with real wall-clock grants; never refresh based on history.
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root";seed(self.root)
        for i in range(6):self.assertEqual(self.process(OWNERS[i])["step"],STEPS[i])
        self.assertEqual(self.process(B),self.process(B))
        self.assertEqual(self.process(A,code=2)["reason"],"ACTOR_NOT_CURRENT_OWNER")
    def test_b_cannot_read_or_execute_a(self):
        self.reject(lambda:self.step(B),"ACTOR_NOT_CURRENT_OWNER");self.assertEqual(self.count(0),0)
        self.through(1);self.reject(lambda:self.step(B),"ACTOR_NOT_CURRENT_OWNER");self.assertEqual(self.count(1),0)
    def test_a_cannot_take_b(self):
        self.through(4);self.reject(lambda:self.step(A),"ACTOR_NOT_CURRENT_OWNER");self.assertEqual(self.count(4),0)
    def test_a_cannot_read_b_complete(self):
        self.through(6);self.reject(lambda:self.step(A),"ACTOR_NOT_CURRENT_OWNER")
    def test_forged_delegator(self):
        self.through(2)
        self.reject(lambda:self.step(A,context_override={"role":A,"body":{},"mac":"0"*64}),"SIGNATURE_DENIED")
    def test_wrong_role(self):
        self.through(2)
        self.reject(lambda:self.step(A,context_override={"role":B,"body":{},"mac":"0"*64}),"ROLE_BINDING")
    def test_context_replay(self):
        with open_root(self.root) as (_,p,d):
            k=keys(self.root);h,g=history(p.j,k,self.now);doc=context(k,A,0,h,g[A],self.now)
        self.step(A);self.reject(lambda:self.step(A,context_override=doc),"CONTEXT_BINDING")
    def test_forged_scope_capability(self):
        with open_root(self.root) as (_,p,d):
            k=keys(self.root);h,g=history(p.j,k,self.now)
            for field,val in (("scope","other"),("caps",["file.workspace/create"])):
                b={**g[A]["body"],field:val}
                self.reject(lambda:check_grant(k,sign(k,ISSUER,b),A,self.now),"GRANT_BINDING")
            self.reject(lambda:check_grant(k,g[B],B,self.now,"sqlite.inventory/update"),"CAPABILITY_DENIED")
    def test_role_overlap(self):
        raw=(self.root/"d1-fixture-keys").read_bytes()
        (self.root/"d1-fixture-keys").write_bytes(raw[:64]+raw[32:64])
        self.reject(lambda:self.step(A),"ROLE_OVERLAP")
    def test_revoke_b_before_accept(self):
        self.through(3);revoke(self.root,B,self.clock)
        self.reject(lambda:self.step(B),"GRANT_REVOKED");self.assertEqual(self.count(4),0)
    def test_revoke_a_after_handoff_no_inherit(self):
        self.through(4);revoke(self.root,A,self.clock)
        self.assertEqual(self.step(B)["step"],"CREATE")
        self.assertEqual(self.step(B)["step"],"REVIEW")
        self.assertEqual(self.step(B)["state"],"COMPLETE")
    def test_revoke_b_after_complete(self):
        self.through(6);revoke(self.root,B,self.clock)
        self.reject(lambda:self.step(B),"GRANT_REVOKED")
    def test_expired(self):
        self.through(3);self.now+=3600
        self.reject(lambda:self.step(B),"GRANT_EXPIRED")
    def test_sql_drift_after_handoff(self):
        self.through(4)
        with sqlite3.connect(self.root/"work"/"inventory.sqlite") as db:db.execute("update inventory set quantity=21")
        self.reject(lambda:self.step(B),"SQL_DRIFT");self.assertEqual(self.count(4),0)
    def test_file_drift_after_create(self):
        self.through(5);(self.root/"files"/"d1-report.txt").write_text("tamper")
        self.reject(lambda:self.step(B),"FILE_DRIFT")
    def test_crash_sql_no_cross_actor_takeover(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root";seed(self.root)
        self.process(A);self.process(A,"--crash-after-effect",code=77)
        self.assertEqual(self.quantity(),20);self.assertEqual(self.count(1),1)
        self.assertEqual(self.process(B,code=2)["reason"],"ACTOR_NOT_CURRENT_OWNER")
        self.assertEqual(self.process(A)["state"],"UNKNOWN");self.assertEqual(self.count(1),1)
    def test_crash_file_no_takeover(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root";seed(self.root)
        for i in range(4):self.process(OWNERS[i])
        self.process(B,"--crash-after-effect",code=77)
        self.assertEqual((self.root/"files"/"d1-report.txt").read_text(),CONTENT)
        self.assertEqual(self.process(A,code=2)["reason"],"ACTOR_NOT_CURRENT_OWNER")
        self.assertEqual(self.process(B)["state"],"UNKNOWN");self.assertEqual(self.count(4),1)
    def test_unknown_result(self):
        self.through(4)
        def wrap(a):a["file.workspace"].verify=lambda *x:False
        self.assertEqual(self.step(B,wrap=wrap)["state"],"UNKNOWN")
        self.assertEqual(self.step(B)["state"],"UNKNOWN");self.assertEqual(self.count(4),2)
    def test_source_drift(self):
        self.through(1)
        with patch.dict(PIN,{"rana_i020_d_registry.py":"0"*64}):
            self.reject(lambda:self.step(A),"SOURCE_DRIFT")
    def test_handoff_receipt_tamper_simulated(self):
        self.through(4)
        import rana_i020_d_handoff as m
        orig=m.events
        def altered(j,s):
            h=orig(j,s)
            if s==STREAM:h[3]["payload"]["evidence"]["to"]=A
            return h
        with patch.object(m,"events",altered):
            self.reject(lambda:self.step(B),"EVIDENCE_BINDING")
    def test_no_redispatch_complete(self):
        self.through(6)
        with patch.object(reg.Registry,"run",side_effect=AssertionError("redispatch")):
            self.assertEqual(self.step(B)["state"],"COMPLETE")
    def test_registry_auth_actor_bound(self):
        self.assertEqual(req(1)["actor"],A);self.assertEqual(req(4)["actor"],B)
        self.assertEqual(set(reg.CONTRACTS),set(frozen.CONTRACTS))
