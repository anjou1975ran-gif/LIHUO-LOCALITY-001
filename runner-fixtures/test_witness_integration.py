import unittest, base64, threading
import test_signed_witness as signed
from nonce_store import NonceStore, verify_once
from signed_witness import signing_bytes
from trust_anchor_store import TrustAnchorStoreError

class WitnessIntegrationTests(unittest.TestCase):
    def setUp(self):
        signed.SignedWitnessTests.setUp(self)
        self.nonces=NonceStore.provision(self.path.with_name("nonce.db"))
        self.nonce=self.nonces.issue("fixture-512")
        self.body["nonce"]=self.nonce
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
    def verify(self,**overrides):
        args=dict(body=self.body,signature=self.sig,public_pem=self.pem,expected_fingerprint=self.fp,expected_nonce=self.nonce,expected_scope="fixture-512")
        args.update(overrides)
        return verify_once(self.nonces,self.store,**args)
    def test_valid_then_replay(self):
        r=self.verify()
        self.assertEqual(r["state"],"MATCHED_QUARANTINED")
        self.assertFalse(r["dispatch"]);self.assertFalse(r["auto_resume"]);self.assertIsNone(r["grant"])
        self.nonces=NonceStore(self.nonces.path)
        with self.assertRaisesRegex(TrustAnchorStoreError,"NONCE_NOT_CURRENT_OR_USED"):self.verify()
    def test_invalid_signature_burns_challenge(self):
        with self.assertRaisesRegex(TrustAnchorStoreError,"SIGNED_WITNESS_INVALID"):self.verify(signature="invalid")
        with self.assertRaisesRegex(TrustAnchorStoreError,"NONCE_NOT_CURRENT_OR_USED"):self.verify()
    def test_signed_current_witness_detects_local_rollback(self):
        import shutil
        backup=self.path.with_suffix(".bak")
        shutil.copyfile(self.path,backup)
        self.store.advance(expected_epoch=0,expected_digest="0"*64,expected_root_fingerprint="a"*64,next_epoch=1,next_digest="1"*64)
        self.body["anchor"].update(epoch=1,digest="1"*64)
        self.sig=base64.b64encode(self.key.sign(signing_bytes(self.body))).decode()
        shutil.copyfile(backup,self.path)
        with self.assertRaisesRegex(TrustAnchorStoreError,"WITNESS_ANCHOR_MISMATCH"):self.verify()
    def test_concurrent_signed_response(self):
        out=[]
        def worker():
            try:self.verify();out.append("PASS")
            except TrustAnchorStoreError as e:out.append(e.code)
        a=threading.Thread(target=worker);b=threading.Thread(target=worker)
        a.start();b.start();a.join();b.join()
        self.assertCountEqual(out,["PASS","NONCE_NOT_CURRENT_OR_USED"])
    def test_missing_anchor_burns_challenge(self):
        self.path.unlink()
        with self.assertRaises(TrustAnchorStoreError):self.verify()
        with self.assertRaisesRegex(TrustAnchorStoreError,"NONCE_NOT_CURRENT_OR_USED"):self.verify()
