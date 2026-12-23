import tempfile, unittest
from pathlib import Path
from rana_i013_local_model import replay,SmolBackend,ModelPortError
class LocalPortTests(unittest.TestCase):
    def test_fixture_candidate_and_reentry(self):
        with tempfile.TemporaryDirectory() as d:
            calls=[]
            def fixture(q,t): calls.append((q,t));return (1.,0.) if q==t else (0.,1.)
            out=replay(Path(d)/"root",fixture)
            self.assertEqual(calls,[(10,10),(10,20)])
            self.assertEqual(out["results"][0]["result"]["state"],"OBSERVED_NO_ACTION")
            self.assertEqual(out["results"][1]["result"]["state"],"HOLD")
            self.assertEqual(out["quantity"],10);self.assertEqual(out["write_receipts"],0)
    def test_bad_candidate_never_writes(self):
        with tempfile.TemporaryDirectory() as d:
            out=replay(Path(d)/"root",lambda *_:(1.,0.))
            self.assertEqual(out["results"][1]["model_events"][-1]["payload"]["reason"],"FALSE_NO_ACTION")
            self.assertEqual(out["write_receipts"],0)
    def test_invalid_logits(self):
        with tempfile.TemporaryDirectory() as d:
            out=replay(Path(d)/"root",lambda *_:(float("nan"),1.))
            self.assertEqual(out["results"][0]["model_events"][-1]["payload"]["reason"],"SCORE_CONTRACT")
            self.assertEqual(out["write_receipts"],0)
    def test_weight_digest_rejects_before_model_import(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/"model.safetensors").write_bytes(b"fake")
            with self.assertRaisesRegex(ModelPortError,"WEIGHT_DIGEST_MISMATCH"):SmolBackend(root)
