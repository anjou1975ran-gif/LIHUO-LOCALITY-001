import unittest,tempfile,subprocess,sys,copy
from unittest.mock import patch
from rana_i018_c2_candidates import *
from test_rana_i016_b3 import engine
from rana_i016_b3_registry import request

class C2Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/"root";seed(self.root)
        self.c=candidate();self.raw=canonical(self.c);self.now=100
    def runstage(self,stage):
        return fixture_action(self.root,stage,self.now)
    def deliver(self,stage):
        for s in STAGES[:STAGES.index(stage)+1]:self.runstage(s)
    def gate(self,fn):
        with open_root(self.root) as (_,p,d):
            k=load_fixture_keys(self.root);g=issue_fixture_grant(k,self.c,self.now)
            return fn(CandidateRegistry(p.j,k,lambda:self.now),k,g)
    def reject(self,fn,reason=None):
        with self.assertRaisesRegex(GateError,reason or ".+"):self.gate(fn)
    def test_fresh_process_lifecycle(self):
        rows=[]
        for s in (*STAGES,"inspect"):
            result=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("rana_i018_c2_candidates.py")),"--root",str(self.root),"--stage",s],capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr);rows.append(json.loads(result.stdout))
        self.assertEqual([r["state"] for r in rows],[*STAGES,"ENABLED"])
        self.assertEqual(rows[-1],rows[-2])
        self.assertEqual(len(rows[-1]["receipt_hashes"]),5)
        self.assertTrue(all(not r["dispatch_allowed"] and not r["installed"] and r["mode"]==MODE for r in rows))
    def test_candidate_digest(self):
        self.assertEqual(self.c["content_sha256"],digest(self.c["template"]))
        self.assertEqual(self.runstage("DRAFT")["state"],"DRAFT")
    def test_no_skip(self):
        self.reject(lambda r,k,g:r.transition(self.raw,g,"APPROVED"),"TRANSITION_DENIED")
    def test_duplicate(self):
        self.runstage("DRAFT")
        self.reject(lambda r,k,g:r.transition(self.raw,g,"DRAFT"),"TRANSITION_DENIED")
    def test_model_asserted_approval(self):
        self.runstage("DRAFT")
        self.reject(lambda r,k,g:r.transition(self.raw,g,"TESTED",{"decision":"approved"}),"ROLE_EVIDENCE")
    def test_forged_signature(self):
        self.runstage("DRAFT")
        def f(r,k,g):
            a=attest_fixture(k,self.c,"TESTED",r.inspect(self.raw,g)["receipt_hashes"][-1],g,self.now)
            a["mac"]="0"*64;r.transition(self.raw,g,"TESTED",a)
        self.reject(f,"SIGNATURE_DENIED")
    def test_wrong_role(self):
        self.runstage("DRAFT")
        def f(r,k,g):
            a=attest_fixture(k,self.c,"TESTED",r.inspect(self.raw,g)["receipt_hashes"][-1],g,self.now)
            a=signed(k,"reviewer",a["body"]);r.transition(self.raw,g,"TESTED",a)
        self.reject(f,"ROLE_EVIDENCE")
    def test_previous_binding(self):
        self.runstage("DRAFT")
        self.reject(lambda r,k,g:r.transition(self.raw,g,"TESTED",attest_fixture(k,self.c,"TESTED","0"*64,g,self.now)),"ATTESTATION_BINDING")
    def test_test_unknown(self):
        self.runstage("DRAFT")
        with patch.object(PythonFixed,"verify",return_value=False):
            with self.assertRaisesRegex(GateError,"TEMPLATE_TEST_UNKNOWN"):self.runstage("TESTED")
        self.assertEqual(self.runstage("inspect")["state"],"DRAFT")
    def test_unknown_attestation(self):
        self.runstage("DRAFT")
        def f(r,k,g):
            a=attest_fixture(k,self.c,"TESTED",r.inspect(self.raw,g)["receipt_hashes"][-1],g,self.now)
            a["body"]["evidence"]["result"]="UNKNOWN"
            r.transition(self.raw,g,"TESTED",signed(k,"tester",a["body"]))
        self.reject(f,"ATTESTATION_BINDING")
    def test_revoked(self):
        self.deliver("APPROVED")
        self.reject(lambda r,k,g:r.inspect(self.raw,issue_fixture_grant(k,self.c,self.now,revoked=True)),"GRANT_INACTIVE")
    def test_expired(self):
        self.runstage("DRAFT")
        self.reject(lambda r,k,g:r.inspect(self.raw,issue_fixture_grant(k,self.c,self.now,expires=self.now)),"GRANT_INACTIVE")
    def test_owner_scope(self):
        for kw in ({"actor":"wrong"},{"scope":"wrong"}):
            self.reject(lambda r,k,g:r.inspect(self.raw,issue_fixture_grant(k,self.c,self.now,**kw)),"GRANT_BINDING")
    def test_grant_forgery(self):
        def f(r,k,g):
            g["body"]["expires"]+=1;r.inspect(self.raw,g)
        self.reject(f,"SIGNATURE_DENIED")
    def test_version(self):
        c=copy.deepcopy(self.c);c["version"]="2.0.0"
        self.reject(lambda r,k,g:r.transition(canonical(c),g,"DRAFT"),"CANDIDATE_NOT_ALLOWLISTED")
    def test_expanded_capabilities(self):
        for field,value in (("capability","SHELL"),("side_effects","WRITE_DB"),("review_state","APPROVED"),("mode","PRODUCTION")):
            c={**self.c,field:value}
            self.reject(lambda r,k,g:r.transition(canonical(c),g,"DRAFT"),"CANDIDATE_NOT_ALLOWLISTED")
    def test_malicious_manifest(self):
        for field,value in (("code","print(1)"),("path","/etc/passwd"),("url","https://example.com"),("credentials","x"),("import","os")):
            self.reject(lambda r,k,g:r.transition(canonical({**self.c,field:value}),g,"DRAFT"),"CANDIDATE_NOT_ALLOWLISTED")
    def test_rehash_does_not_authorize(self):
        c=copy.deepcopy(self.c);c["template"]["contract"]["input_schema"]["shell"]="text";c["content_sha256"]=digest(c["template"])
        self.reject(lambda r,k,g:r.transition(canonical(c),g,"DRAFT"),"CANDIDATE_NOT_ALLOWLISTED")
    def test_duplicate_json(self):
        self.reject(lambda r,k,g:r.transition(b'{"x":1,"x":2}',g,"DRAFT"),"CANDIDATE_PARSE")
    def test_input_bounds(self):
        self.reject(lambda r,k,g:r.transition(b" "*4097,g,"DRAFT"),"CANDIDATE_BOUND")
    def test_source_drift(self):
        self.runstage("DRAFT")
        with patch.dict(SOURCE,{"rana_i016_b3_adapters.py":"0"*64}):
            val=canonical(candidate())
            self.reject(lambda r,k,g:r.inspect(val,g),"SOURCE_DRIFT")
    def test_schema_vectors(self):
        self.assertEqual(test_fixture_template(),expected_test())
        for x in ({"values":[True],"factor":1},{"values":[1],"factor":11},{"values":[1],"factor":1,"code":"x"}):
            self.assertFalse(schema(CONTRACT.input_fields,x))
        self.assertFalse(schema(CONTRACT.output_fields,{"values":[True]}))
    def test_history_tamper_simulated(self):
        self.deliver("TESTED")
        import rana_i018_c2_candidates as mod
        original=mod.events
        def altered(j,s):
            h=original(j,s);h[1]["payload"]["attestation"]["mac"]="0"*64;return h
        with patch.object(mod,"events",altered):
            self.reject(lambda r,k,g:r.inspect(self.raw,g),"SIGNATURE_DENIED")
    def test_activation_without_execution(self):
        for s in STAGES:
            self.runstage(s);self.reject(lambda r,k,g:r.dispatch(self.raw,g),"C2_02_HOLD")
    def test_b3_rejects_candidate(self):
        self.deliver("ENABLED");(self.root/"files").mkdir(mode=0o700)
        # B3 registry does not contain candidate identity (regardless of fixture state).
        with engine(self.root) as r:
            with self.assertRaisesRegex(GateError,"CONTRACT_DENIED"):
                r.run(request("candidate-x",CID,"scale",{"values":[1],"factor":2}))
    def test_timeout_at_transition(self):
        def f(r,k,g):
            t=iter([100,103]);r.clock=lambda:next(t)
            r.transition(self.raw,g,"DRAFT")
        self.reject(f,"TRANSITION_TIME_DRIFT")
        self.assertEqual(self.runstage("inspect")["state"],"ABSENT")
