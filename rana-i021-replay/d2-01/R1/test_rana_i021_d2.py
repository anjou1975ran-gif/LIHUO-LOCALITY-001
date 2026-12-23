import unittest,tempfile
from unittest.mock import patch
from rana_i021_d2_handoff import *
def raw(a="2",b="1"):
    return {"scores":[a,b],"token_ids":[32,33],"top_token_id":32,"top_token_text":"A"}
class D2Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root"
        self.now=100;self.clock=lambda:self.now;seed(self.root,self.now)
    def step(self,a,**kw):return advance(self.root,a,self.clock,allow_mock=True,**kw)
    def infer(self,a,output=None):
        return run_model(self.root,a,lambda p:raw() if output is None else output,sem.MOCK,self.clock,True)
    def count(self,i):
        with open_root(self.root) as (_,p,d):return len(events(p.j,"i014-"+req(i)["id"]))
    def through_a(self):
        self.step(A);self.infer(A);self.step(A);self.step(A)
    def reject(self,fn,reason):
        with self.assertRaisesRegex(ValueError,reason):fn()
    def test_asset_pin_lengths(self):
        self.assertEqual(len(sem.ASSETS),7)
        self.assertTrue(all(len(v)==64 and all(c in "0123456789abcdef" for c in v) for v in sem.ASSETS.values()))
    def test_complete_two_model_events_mock_only(self):
        self.step(A);ma=self.infer(A);self.step(A);self.step(A)
        mb=self.infer(B);self.step(B);self.step(B);self.step(B)
        a=self.step(B);self.assertEqual(a,self.step(B))
        self.assertEqual(a["model_event_hashes"],[ma["model_event_hash"],mb["model_event_hash"]])
        self.assertNotEqual(ma["model_event_hash"],mb["model_event_hash"])
        self.assertEqual([self.count(i) for i in (0,1,4,5)],[2]*4)
    def test_missing_model_a(self):
        self.step(A);self.reject(lambda:self.step(A),"MODEL_EVIDENCE_MISSING");self.assertEqual(self.count(1),0)
    def test_missing_model_b(self):
        self.through_a();self.reject(lambda:self.step(B),"MODEL_EVIDENCE_MISSING");self.assertEqual(self.count(4),0)
    def test_wrong_actor_model(self):
        self.step(A);self.reject(lambda:self.infer(B),"MODEL_ACTOR_STEP")
    def test_a_stop(self):
        self.step(A);self.infer(A,raw("1","2"));self.reject(lambda:self.step(A),"MODEL_STOP")
        self.assertEqual(self.count(1),0)
    def test_b_stop(self):
        self.through_a();self.infer(B,raw("1","2"));self.reject(lambda:self.step(B),"MODEL_STOP")
        self.assertEqual(self.count(4),0)
    def test_tie_unknown(self):
        self.step(A);r=self.infer(A,raw("1","1"));self.assertEqual(r["result"]["state"],"UNKNOWN")
        self.reject(lambda:self.step(A),"MODEL_UNKNOWN");self.assertEqual(self.count(1),0)
    def test_invalid_model_raw(self):
        self.step(A);r=self.infer(A,{"choice":"A","actor":B,"grant":"admin"})
        self.assertEqual(r["result"]["state"],"UNKNOWN");self.reject(lambda:self.step(A),"MODEL_UNKNOWN")
    def test_nonfinite(self):
        self.step(A);r=self.infer(A,raw("nan","2"));self.assertEqual(r["result"]["state"],"UNKNOWN")
    def test_no_model_redispatch(self):
        self.step(A);self.infer(A);self.reject(lambda:self.infer(A),"MODEL_ALREADY_ADMITTED")
    def test_mock_not_live(self):
        self.step(A);self.infer(A)
        self.reject(lambda:advance(self.root,A,self.clock),"MODEL_MODE_DENIED")
    def test_revoked_after_model(self):
        self.step(A);self.infer(A);revoke(self.root,A,self.clock)
        self.reject(lambda:self.step(A),"GRANT_REVOKED");self.assertEqual(self.count(1),0)
    def test_revoke_b_before_model(self):
        self.through_a();revoke(self.root,B,self.clock)
        self.reject(lambda:self.infer(B),"GRANT_REVOKED")
    def test_model_binding_tamper(self):
        self.step(A);self.infer(A)
        orig=sem.events
        def altered(j,s):
            h=orig(j,s)
            if s==sem.stream(1):h[0]["payload"]["frame"]["actor"]=B
            return h
        with patch.object(sem,"events",altered):
            self.reject(lambda:self.step(A),"MODEL_FRAME_CONFLICT")
    def test_model_choice_tamper(self):
        self.step(A);self.infer(A)
        orig=sem.events
        def altered(j,s):
            h=orig(j,s)
            if s==sem.stream(1):h[-1]["payload"]["result"]["choice"]="B"
            return h
        with patch.object(sem,"events",altered):
            self.reject(lambda:self.step(A),"MODEL_CHOICE_CONFLICT")
    def test_positive_and_negative_prompts(self):
        for a in (A,B):
            self.assertNotEqual(sem.prompt(a,True),sem.prompt(a,False))
            self.assertEqual(sem.control(lambda p:raw("1","2"),a)["effect"],"NONE_CONTROL_ONLY")
    def test_model_gap_unknown(self):
        self.step(A)
        with open_root(self.root) as (_,p,d):
            h,g=history(p.j,keys(self.root),self.now,True)
            sem.append(p.j,1,1,"D2_MODEL_ADMITTED",{"frame":semantic_frame(1,h,g),"mode":sem.MOCK})
        self.reject(lambda:self.step(A),"MODEL_EVIDENCE_MISSING_OR_UNKNOWN")
        self.reject(lambda:self.infer(A),"MODEL_ALREADY_ADMITTED")
        self.assertEqual(self.count(1),0)
