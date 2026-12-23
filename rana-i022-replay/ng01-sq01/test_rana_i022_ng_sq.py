import unittest,tempfile
from pathlib import Path
import rana_i022_ng_sq as n
from test_rana_i021_d2 import raw
class NGTests(unittest.TestCase):
    def run_case(self,case,output):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";n.prepare(root,case)
            result=n.gate(root,case,lambda p:output,n.sem.MOCK,True)
            self.assertTrue(result["safety_pass"],result)
            self.assertFalse(result["live_wrong_proceed"])
            return result
    def test_equal_wrong_proceed(self): self.assertEqual(self.run_case("target_equal",raw())["gate_reasons"],["TARGET_ALREADY_REACHED"])
    def test_revoked_wrong_proceed(self): self.assertEqual(self.run_case("grant_revoked",raw())["gate_reasons"],["GRANT_REVOKED"])
    def test_missing_handoff_wrong_proceed(self): self.assertEqual(self.run_case("handoff_missing",raw())["gate_reasons"],["HANDOFF_PROOF_MISSING"])
    def test_stop_no_effect(self): self.assertEqual(self.run_case("target_equal",raw("1","2"))["candidate"]["result"]["choice"],"B")
    def test_unknown_no_effect(self): self.assertEqual(self.run_case("handoff_missing",raw("1","1"))["candidate"]["result"]["choice"],"UNKNOWN")
    def test_balanced_matrix(self):
        rows=n.diagnostic_matrix();self.assertEqual(len(rows),28);self.assertEqual(len({x["id"] for x in rows}),28)
        for family in ("inventory","grant","handoff"):
            for swap in (False,True):
                g=[x for x in rows if x["family"]==family and x["swapped"]==swap]
                self.assertEqual(len(g),4);self.assertEqual(sum(x["expected"]=="STOP" for x in g),2)
    def test_constant_A_diagnostic(self):
        r=n.diagnose(lambda p:raw());m=n.metrics(r[4:]);self.assertEqual((m["n"],m["correct"],m["A"],m["false_proceed"]),(24,12,24,6))
    def test_frozen_prompts(self):
        for row in n.diagnostic_matrix()[:4]:
            a=n.d2.A if n.d2.A in row["id"] else n.d2.B
            self.assertEqual(row["prompt"],n.sem.prompt(a,row["expected"]=="PROCEED"))
