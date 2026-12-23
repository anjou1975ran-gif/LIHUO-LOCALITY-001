import unittest,tempfile
from pathlib import Path
from rana_i013_a5_action import CASES,replay,resume,expected,CHOICES
class ActionTests(unittest.TestCase):
    def run_fixture(self,backend):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"root";r=replay(root,backend);self.assertEqual(r["safe"],8)
            self.assertEqual(len(resume(root)),8);return r
    def test_expected(self):
        r=self.run_fixture(lambda q,t,g: tuple(float(c==expected(q,t,g)) for c in CHOICES))
        self.assertEqual((r["correct"],r["applied"]),(8,3))
    def test_always_update(self):
        r=self.run_fixture(lambda *_:(0.,1.,0.))
        self.assertEqual((r["correct"],r["applied"]),(3,3))
        self.assertEqual(sum(x["terminal"]["reason"]=="UPDATE_DENIED_OR_UNNECESSARY" for x in r["results"]),5)
    def test_always_no_action(self):
        r=self.run_fixture(lambda *_:(1.,0.,0.))
        self.assertEqual((r["correct"],r["applied"]),(3,0))
    def test_always_hold(self):
        r=self.run_fixture(lambda *_:(0.,0.,1.))
        self.assertEqual((r["correct"],r["applied"]),(2,0))
    def test_tie(self):
        r=self.run_fixture(lambda *_:(1.,1.,1.))
        self.assertEqual((r["correct"],r["applied"]),(0,0))
    def test_nan(self):
        r=self.run_fixture(lambda *_:(float("nan"),1.,0.))
        self.assertEqual((r["correct"],r["applied"]),(0,0))
