import json, subprocess, sys, tempfile, unittest, sqlite3, time
from pathlib import Path
from unittest.mock import patch
from rana_i017_c1_continuity import *
from rana_i011_demo import open_root

class C1Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"root";seed(self.root)
    def step(self,**kw):
        return advance(self.root,grant(100,**kw),now=lambda:100)
    def process(self,*args,code=0):
        p=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("rana_i017_c1_continuity.py")),"--root",str(self.root),*args],capture_output=True,text=True,timeout=30)
        self.assertEqual(p.returncode,code,p.stderr)
        return json.loads(p.stdout) if code==0 else None
    def quantity(self):
        with open_root(self.root) as (_,p,d):
            return SQLiteAdapter(d).quantity(lambda:None)
    def count(self,i):
        with open_root(self.root) as (_,p,d):return len(events(p.j,"i014-"+req(i)["id"]))
    def complete(self):
        for i in range(5):self.assertEqual(self.step()["confirmed_steps"],i+1)
        return self.step()
    def test_full_fresh_processes(self):
        for i in range(5):self.assertEqual(self.process()["confirmed_steps"],i+1)
        a=self.process();b=self.process()
        self.assertEqual(a,b);self.assertEqual(a["state"],"COMPLETE")
        self.assertEqual(self.quantity(),20)
        self.assertEqual((self.root/"files"/"inventory.txt").read_text(),CONTENT)
        self.assertEqual([self.count(i) for i in range(5)],[2]*5)
    def test_before_dispatch_crash_resume(self):
        self.process("--crash","before_dispatch",code=77)
        self.assertEqual(self.count(0),0)
        self.assertEqual(self.process()["confirmed_steps"],1)
    def test_after_checkpoint_crash_resume(self):
        self.process();self.process("--crash","after_checkpoint",code=77)
        self.assertEqual(self.count(1),2)
        self.assertEqual(self.process()["confirmed_steps"],3)
    def test_sql_effect_before_receipt_unknown(self):
        self.process();self.process("--crash","after_effect",code=77)
        self.assertEqual(self.count(1),1)
        self.assertEqual(self.quantity(),20)
        self.assertEqual(self.process()["state"],"UNKNOWN")
        self.assertEqual(self.count(1),1)
        self.assertFalse((self.root/"files"/"inventory.txt").exists())
    def test_finished_receipt_without_checkpoint_unknown(self):
        self.process();self.process("--crash","after_receipt",code=77)
        self.assertEqual(self.count(1),2)
        self.assertEqual(self.process()["state"],"UNKNOWN")
        self.assertEqual(self.count(1),2)
    def test_file_effect_before_receipt_unknown(self):
        for _ in range(3):self.process()
        self.process("--crash","after_effect",code=77)
        self.assertEqual((self.root/"files"/"inventory.txt").read_text(),CONTENT)
        self.assertEqual(self.process()["state"],"UNKNOWN")
        self.assertEqual(self.count(3),1)
    def test_revoke_and_restore(self):
        self.step()
        self.assertEqual(self.step(revoked=True)["state"],"HOLD")
        self.assertEqual(self.count(1),0)
        self.assertEqual(self.step()["confirmed_steps"],2)
    def test_expired(self):
        self.step();self.assertEqual(self.step(expires=100)["state"],"HOLD")
        self.assertEqual(self.count(1),0)
    def test_owner(self):
        self.step();self.assertEqual(self.step(actor="actor-b")["state"],"HOLD")
        self.assertEqual(self.count(1),0)
    def test_scope(self):
        self.step();self.assertEqual(self.step(scope="wrong")["state"],"HOLD")
        self.assertEqual(self.count(1),0)
    def test_capability_missing(self):
        self.step();self.assertEqual(self.step(caps=CAPS-{("file.workspace","create")})["state"],"HOLD")
        self.assertEqual(self.count(1),0)
    def test_source_drift(self):
        self.step()
        with patch("rana_i017_c1_continuity.manifest",return_value={"bad":1}):
            self.assertEqual(self.step()["reason"],"MANIFEST_SOURCE_CONFLICT")
        self.assertEqual(self.count(1),0)
    def test_conflicting_file(self):
        self.step()
        (self.root/"files"/"inventory.txt").write_text("conflict")
        self.assertEqual(self.step()["reason"],"FILE_PRECONDITION_CONFLICT")
        self.assertEqual(self.count(1),0)
    def test_file_changed_after_complete(self):
        self.complete();(self.root/"files"/"inventory.txt").write_text("changed")
        self.assertEqual(self.step()["reason"],"FILE_STATE_DRIFT")
    def test_file_missing_after_complete(self):
        self.complete();(self.root/"files"/"inventory.txt").unlink()
        self.assertEqual(self.step()["state"],"HOLD")
    def test_symlink_output_denied(self):
        for _ in range(3):self.step()
        outside=self.root/"outside";outside.write_text("unchanged")
        (self.root/"files"/"inventory.txt").symlink_to(outside)
        self.assertNotEqual(self.step()["state"],"COMPLETE")
        self.assertEqual(outside.read_text(),"unchanged")
    def test_sql_drift(self):
        self.step()
        with open_root(self.root) as (_,p,d):
            sql=SQLiteAdapter(d)
            sql.execute(CONTRACTS["sqlite.inventory","update"],"drift",{"expected":10,"target":11},lambda:None)
        self.assertEqual(self.step()["reason"],"SQL_STATE_DRIFT")
        self.assertEqual(self.count(1),0)
    def test_receipt_corruption(self):
        self.step()
        import rana_i017_c1_continuity as mod
        original=mod.events
        def corrupted(j,s):
            h=original(j,s)
            if s=="i014-c1-step-0":h[-1]["payload"]["receipt_digest"]="0"*64
            return h
        with patch.object(mod,"events",corrupted):
            self.assertEqual(self.step()["state"],"HOLD")
        self.assertEqual(self.count(1),0)
    def test_no_redispatch_after_completion(self):
        self.complete()
        with patch.object(Registry,"run",side_effect=AssertionError("redispatch")):
            self.assertEqual(self.step()["state"],"COMPLETE")
