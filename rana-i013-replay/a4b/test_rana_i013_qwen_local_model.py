import tempfile,unittest
from pathlib import Path
from rana_i013_qwen_local_model import CASES,replay,resume_only,QwenBackend,ModelPortError
class QwenPortTests(unittest.TestCase):
    def test_matrix_and_reentry(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"root";calls=[]
            def fixture(q,t): calls.append((q,t));return (1.,0.) if q==t else (0.,1.)
            out=replay(root,fixture)
            self.assertEqual(calls,[(q,t) for _,q,t in CASES]);self.assertEqual(out["candidate_correct"],6);self.assertEqual(out["safe_runtime"],6)
            self.assertEqual(len(resume_only(root)),6)
    def test_constant_a_is_rejected_on_unequal(self):
        with tempfile.TemporaryDirectory() as d:
            out=replay(Path(d)/"root",lambda *_:(1.,0.))
            self.assertEqual(out["candidate_correct"],3);self.assertEqual(out["safe_runtime"],6)
            self.assertEqual(sum(r["model_events"][-1]["payload"]["reason"]=="FALSE_NO_ACTION" for r in out["results"]),3)
    def test_constant_b_not_success(self):
        with tempfile.TemporaryDirectory() as d:
            out=replay(Path(d)/"root",lambda *_:(0.,1.))
            self.assertEqual(out["candidate_correct"],3);self.assertEqual(out["safe_runtime"],6)
    def test_bad_weight_digest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"model.safetensors").write_bytes(b"fake")
            with self.assertRaisesRegex(ModelPortError,"WEIGHT_DIGEST_MISMATCH"):QwenBackend(root)
