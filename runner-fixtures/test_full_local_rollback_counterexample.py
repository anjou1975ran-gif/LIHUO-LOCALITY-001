"""A02/A03 adversarial counterexample: restoring all local trust DBs defeats local freshness."""
import tempfile, shutil, base64, hashlib, unittest
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from trust_anchor_store import TrustAnchorStore
from nonce_store import NonceStore, verify_once
from effect_gate import EffectGate
from signed_witness import signing_bytes

class FullLocalRollbackCounterexample(unittest.TestCase):
    def test_full_local_snapshot_rollback_replays_old_signed_witness_and_effect_claim(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ap, np, ep = root/"anchor.db", root/"nonce.db", root/"effect.db"
            anchor = TrustAnchorStore(ap)
            anchor.initialize(bootstrap_epoch=0, bootstrap_digest="0"*64,
                expected_bootstrap_digest="0"*64, root_fingerprint="a"*64,
                expected_root_fingerprint="a"*64)
            nonce = NonceStore.provision(np)
            effects = EffectGate.provision(ep)
            nonce_value = nonce.issue("scope-A")
            private = Ed25519PrivateKey.generate()
            public = private.public_key()
            pem = public.public_bytes(serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo).decode()
            fp = hashlib.sha256(public.public_bytes(serialization.Encoding.Raw,
                serialization.PublicFormat.Raw)).hexdigest()
            body = {"nonce":nonce_value,"scope":"scope-A","anchor":{
                "epoch":0,"digest":"0"*64,"root_fingerprint":"a"*64}}
            signature = base64.b64encode(private.sign(signing_bytes(body))).decode()
            backups = [root/"anchor.old", root/"nonce.old", root/"effect.old"]
            for src, dst in zip((ap,np,ep), backups):
                shutil.copyfile(src,dst)

            verify_once(nonce,anchor,expected_nonce=nonce_value,expected_scope="scope-A",
                body=body,signature=signature,public_pem=pem,expected_fingerprint=fp)
            anchor.advance(expected_epoch=0,expected_digest="0"*64,
                expected_root_fingerprint="a"*64,next_epoch=1,next_digest="1"*64)
            effects.claim(operation_id="op-1",idempotency_key="idem-1",record_digest="b"*64)

            for dst, src in zip((ap,np,ep), backups):
                shutil.copyfile(src,dst)
            stale = TrustAnchorStore(ap)
            stale_nonce = NonceStore(np)
            stale_effects = EffectGate(ep)
            accepted = verify_once(stale_nonce,stale,expected_nonce=nonce_value,
                expected_scope="scope-A",body=body,signature=signature,
                public_pem=pem,expected_fingerprint=fp)
            self.assertEqual(accepted["state"],"MATCHED_QUARANTINED")
            reclaimed = stale_effects.claim(operation_id="op-1",idempotency_key="idem-1",
                record_digest="b"*64)
            self.assertEqual(reclaimed["state"],"CLAIMED")
            self.assertFalse(reclaimed["dispatch"])
