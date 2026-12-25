"""Durable trust anchor store CAS and failure tests."""
import os
import tempfile
import threading
import unittest
from pathlib import Path
from trust_anchor_store import TrustAnchorStore,TrustAnchorStoreError

ROOT="a"*64
BOOT="0"*64
NEXT1="1"*64
NEXT2="2"*64

class TrustAnchorStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"anchor.sqlite3"
        self.store=TrustAnchorStore(self.path)
        self.store.initialize(bootstrap_epoch=0,bootstrap_digest=BOOT,
            expected_bootstrap_digest=BOOT,root_fingerprint=ROOT,expected_root_fingerprint=ROOT)
    def tearDown(self):self.tmp.cleanup()
    def test_bootstrap_anchor_is_persisted_and_readable(self):
        r=self.store.read()
        self.assertEqual(r["epoch"],0);self.assertEqual(r["digest"],BOOT)
        self.assertTrue(r["persistent"]);self.assertTrue(r["integrity_checked"])
    def test_atomic_anchor_advance(self):
        r=self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,
            next_epoch=1,next_digest=NEXT1)
        self.assertEqual((r["epoch"],r["digest"]),(1,NEXT1))
    def test_stale_writer_cannot_overwrite_new_anchor(self):
        self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,
            next_epoch=1,next_digest=NEXT1)
        with self.assertRaisesRegex(TrustAnchorStoreError,"STALE_COMPARE_AND_SWAP"):
            self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,
                next_epoch=1,next_digest=NEXT2)
        self.assertEqual(self.store.read()["digest"],NEXT1)
    def test_concurrent_competing_writers_have_one_winner(self):
        barrier=threading.Barrier(2);results=[]
        def writer(digest):
            barrier.wait()
            try:
                self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,
                    next_epoch=1,next_digest=digest)
                results.append("PASS")
            except TrustAnchorStoreError as exc:results.append(exc.code)
        a=threading.Thread(target=writer,args=(NEXT1,));b=threading.Thread(target=writer,args=(NEXT2,))
        a.start();b.start();a.join();b.join()
        self.assertEqual(results.count("PASS"),1)
        self.assertEqual(results.count("ANCHOR_STALE_COMPARE_AND_SWAP"),1)
        self.assertEqual(self.store.read()["epoch"],1)
    def test_wrong_bootstrap_digest_rejected(self):
        other=TrustAnchorStore(Path(self.tmp.name)/"other.sqlite3")
        with self.assertRaisesRegex(TrustAnchorStoreError,"BOOTSTRAP_TRUST_PIN_MISMATCH"):
            other.initialize(bootstrap_epoch=0,bootstrap_digest=BOOT,
                expected_bootstrap_digest=NEXT1,root_fingerprint=ROOT,expected_root_fingerprint=ROOT)
    def test_wrong_root_fingerprint_rejected(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"BOOTSTRAP_TRUST_PIN_MISMATCH"):
            self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint="b"*64,
                next_epoch=1,next_digest=NEXT1)
    def test_epoch_must_be_exact_successor(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"ADVANCE_INPUT_INVALID"):
            self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,
                next_epoch=2,next_digest=NEXT1)
    def test_uncommitted_sqlite_write_rolls_back_on_connection_close(self):
        db=self.store._connect()
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE trust_anchor SET epoch=1,digest=? WHERE singleton=1",(NEXT1,))
        db.close()
        r=self.store.read()
        self.assertEqual((r["epoch"],r["digest"]),(0,BOOT))
    def test_reopen_preserves_anchor(self):
        self.store.advance(expected_epoch=0,expected_digest=BOOT,expected_root_fingerprint=ROOT,
            next_epoch=1,next_digest=NEXT1)
        reopened=TrustAnchorStore(self.path)
        self.assertEqual(reopened.read()["digest"],NEXT1)
    def test_corrupted_store_fails_closed(self):
        self.path.write_bytes(b"not a sqlite database")
        with self.assertRaisesRegex(TrustAnchorStoreError,"INITIALIZATION_FAILED|UNREADABLE"):
            TrustAnchorStore(self.path)
    def test_reinitialization_with_different_anchor_is_rejected(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"ALREADY_INITIALIZED"):
            self.store.initialize(bootstrap_epoch=0,bootstrap_digest=NEXT1,
                expected_bootstrap_digest=NEXT1,root_fingerprint=ROOT,expected_root_fingerprint=ROOT)
if __name__=="__main__":unittest.main(verbosity=2)
