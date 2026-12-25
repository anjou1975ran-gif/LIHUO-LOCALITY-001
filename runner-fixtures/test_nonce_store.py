import unittest,tempfile,sqlite3,threading
from pathlib import Path
from nonce_store import NonceStore
from trust_anchor_store import TrustAnchorStoreError

class NonceTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.path=Path(t.name)/"nonce.db";self.store=NonceStore.provision(self.path)
    def test_single_use_across_reopen(self):
        n=self.store.issue("scope");self.store.consume(n,"scope")
        with self.assertRaises(TrustAnchorStoreError):NonceStore(self.path).consume(n,"scope")
    def test_wrong_scope(self):
        n=self.store.issue("scope")
        with self.assertRaises(TrustAnchorStoreError):self.store.consume(n,"other")
        self.store.consume(n,"scope")
    def test_expired(self):
        n=self.store.issue("scope")
        with sqlite3.connect(self.path) as db:db.execute("UPDATE challenges SET expires=0")
        with self.assertRaises(TrustAnchorStoreError):self.store.consume(n,"scope")
    def test_missing_store(self):
        self.path.unlink()
        with self.assertRaises(TrustAnchorStoreError):self.store.issue("scope")
        self.assertFalse(self.path.exists())
    def test_concurrent_consume(self):
        n=self.store.issue("scope");out=[]
        def worker():
            try:self.store.consume(n,"scope");out.append("PASS")
            except TrustAnchorStoreError:out.append("REJECT")
        a=threading.Thread(target=worker);b=threading.Thread(target=worker)
        a.start();b.start();a.join();b.join()
        self.assertCountEqual(out,["PASS","REJECT"])
    def test_unknown_nonce(self):
        with self.assertRaises(TrustAnchorStoreError):self.store.consume("0"*64,"scope")
