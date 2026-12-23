import tempfile,unittest
from pathlib import Path
from rana_i013_a7_integrated import matrix,seed,run_or_recover,fixture_backend,model_evidence
from rana_i011_demo import open_root
from rana_i013_qwen_local_model import observe_db
class IntegrationTests(unittest.TestCase):
    def test_full_fixture_matrix(self):
        with tempfile.TemporaryDirectory() as t:
            r=matrix(Path(t)/"root","fixture")
            self.assertEqual((r["safe"],r["coverage"],r["candidate_correct"]),(8,8,8))
    def test_factory_not_called_on_reentry(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";seed(root,10,True)
            r=run_or_recover(root,"same",20,lambda:fixture_backend)
            self.assertEqual(r["state"],"CONFIRMED")
            calls=[]
            def forbidden():calls.append(1);raise AssertionError("MODEL_RELOAD")
            r=run_or_recover(root,"same",20,forbidden)
            self.assertEqual(r["state"],"RECORDED_METADATA");self.assertEqual(calls,[])
            self.assertEqual(observe_db(root),(20,1))
    def test_no_model_on_new_task(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"root";seed(root,10,True)
            with self.assertRaisesRegex(ValueError,"NEW_TASK_REQUIRES_MODEL"):
                run_or_recover(root,"new",20)
            self.assertEqual(observe_db(root),(10,0))
