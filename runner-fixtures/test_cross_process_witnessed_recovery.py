import json, subprocess, sys, base64, tempfile
from pathlib import Path
import test_witnessed_recovery as base
from current_recovery import eligibility_digest
from witnessed_recovery import recovery_scope
from signed_witness import signing_bytes
from trust_anchor_store import TrustAnchorStore

CHILD = r"""
import json,sys
from pathlib import Path
from trust_anchor_store import TrustAnchorStore
from nonce_store import NonceStore
from current_recovery import restore_current
x=json.loads(Path(sys.argv[1]).read_text())
r=restore_current(x['bundle'],pins=x['pins'],nonce_store=NonceStore(x['nonce_db']),
 anchor_store=TrustAnchorStore(x['anchor_db']),expected_nonce=x['nonce'],
 body=x['body'],signature=x['signature'],public_pem=x['public_pem'],
 expected_fingerprint=x['fingerprint'])
print(json.dumps({'state':r['state'],'dispatch':r['dispatch'],'auto_resume':r['auto_resume'],'grant':r['grant']}))
"""

class CrossProcessWitnessedRecovery(base.WitnessedRecoveryTests):
    def test_actual_subprocess_recovery_then_replay_rejected(self):
        d=eligibility_digest(self.pins)
        self.store.advance(expected_epoch=0,expected_digest="0"*64,expected_root_fingerprint="a"*64,next_epoch=1,next_digest=d)
        anchor={k:self.store.read()[k] for k in ("epoch","digest","root_fingerprint")}
        scope=recovery_scope(self.pins)
        nonce=self.nonces.issue(scope)
        body={"nonce":nonce,"scope":scope,"anchor":anchor}
        sig=base64.b64encode(self.key.sign(signing_bytes(body))).decode()
        payload={"bundle":str(self.bundle),"pins":self.pins,"nonce_db":str(self.nonces.path),
          "anchor_db":str(self.store.path),"nonce":nonce,"body":body,"signature":sig,
          "public_pem":self.pem,"fingerprint":self.fp}
        arg=self.path.parent/"child.json";arg.write_text(json.dumps(payload))
        p=subprocess.run([sys.executable,"-c",CHILD,str(arg)],capture_output=True,text=True,timeout=30)
        self.assertEqual(p.returncode,0,p.stderr)
        out=json.loads(p.stdout.strip().splitlines()[-1])
        self.assertEqual(out["state"],"RECOVERED_QUARANTINED")
        self.assertFalse(out["dispatch"]);self.assertFalse(out["auto_resume"]);self.assertIsNone(out["grant"])
        q=subprocess.run([sys.executable,"-c",CHILD,str(arg)],capture_output=True,text=True,timeout=30)
        self.assertNotEqual(q.returncode,0)
