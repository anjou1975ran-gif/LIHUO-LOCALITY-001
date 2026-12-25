"""Fault injection against synthetic anchor databases only."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from trust_anchor_store import TrustAnchorStore, TrustAnchorStoreError

ROOT="a"*64
BOOT="0"*64
class AnchorFaultTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"anchor.db"
        self.store=TrustAnchorStore(self.path)
        self.store.initialize(bootstrap_epoch=0,bootstrap_digest=BOOT,
            expected_bootstrap_digest=BOOT,root_fingerprint=ROOT,expected_root_fingerprint=ROOT)
    def child(self, code, *args):
        return subprocess.Popen([sys.executable,"-c",code,str(self.path),*args],
            cwd=Path(__file__).resolve().parent,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    def test_abrupt_exit_before_commit(self):
        p=self.child("import sqlite3,sys,os; d=sqlite3.connect(sys.argv[1]); d.execute('BEGIN IMMEDIATE'); d.execute('UPDATE trust_anchor SET epoch=1'); os._exit(17)")
        p.communicate(timeout=20)
        self.assertEqual(p.returncode,17)
        self.assertEqual(self.store.read()["epoch"],0)
    def test_abrupt_exit_after_commit(self):
        p=self.child("import sqlite3,sys,os; d=sqlite3.connect(sys.argv[1]); d.execute('BEGIN IMMEDIATE'); d.execute('UPDATE trust_anchor SET epoch=1,digest=?',('1'*64,)); d.commit(); os._exit(18)")
        p.communicate(timeout=20)
        self.assertEqual(p.returncode,18)
        self.assertEqual(self.store.read()["digest"],"1"*64)
    def test_independent_process_writers(self):
        code="""import sys
from trust_anchor_store import TrustAnchorStore,TrustAnchorStoreError
try:
    TrustAnchorStore(sys.argv[1]).advance(expected_epoch=0,expected_digest='0'*64,expected_root_fingerprint='a'*64,next_epoch=1,next_digest=sys.argv[2]*64)
    print('PASS')
except TrustAnchorStoreError as e:
    print(e.code)
"""
        a=self.child(code,"1"); b=self.child(code,"2")
        outputs=[p.communicate(timeout=30)[0].decode().strip() for p in (a,b)]
        self.assertCountEqual(outputs,["PASS","ANCHOR_STALE_COMPARE_AND_SWAP"])
    def test_valid_database_rollback_is_not_detected_by_sqlite(self):
        backup=self.path.with_suffix(".bak")
        shutil.copyfile(self.path,backup)
        self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,next_epoch=1,next_digest="1"*64)
        shutil.copyfile(backup,self.path)
        self.assertEqual(TrustAnchorStore(self.path).read()["epoch"],0)
    def test_missing_database_has_no_automatic_anchor(self):
        self.path.unlink()
        with self.assertRaises(TrustAnchorStoreError) as cm:
            TrustAnchorStore(self.path).read()
        self.assertEqual(cm.exception.state,"UNKNOWN")
        self.assertFalse(cm.exception.dispatch)
        self.assertFalse(cm.exception.auto_resume)
    def test_corrupt_database_fails_closed(self):
        self.path.write_bytes(b"invalid sqlite")
        with self.assertRaises(TrustAnchorStoreError) as cm:
            TrustAnchorStore(self.path).read()
        self.assertEqual(cm.exception.state,"UNKNOWN")
        self.assertFalse(cm.exception.dispatch)
