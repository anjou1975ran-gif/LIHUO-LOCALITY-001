import unittest
from grant_registry_052 import GrantRegistry
from emission_gate_052 import authorize_at_emission
from test_grant_registry_052 import fixture
from social_disclosure_052 import Decision

class EmissionGate052Tests(unittest.TestCase):
    def test_01_cached_allow_cannot_emit_after_revocation(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        cached=reg.evaluate(r); self.assertEqual(cached.decision,Decision.ALLOW)
        reg.revoke(g.grant_id,2)
        result=authorize_at_emission(reg,r,cached.speakable_text)
        self.assertEqual(result.decision,Decision.HOLD)
    def test_02_live_allow_can_emit_exact_authorized_text(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        cached=reg.evaluate(r)
        result=authorize_at_emission(reg,r,cached.speakable_text)
        self.assertEqual(result.decision,Decision.ALLOW)
    def test_03_emission_gate_rejects_appended_text(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        result=authorize_at_emission(reg,r,"private fact plus extra")
        self.assertEqual(result.decision,Decision.HOLD)
    def test_04_emission_gate_does_not_trust_stale_allow(self):
        r,g=fixture(); reg=GrantRegistry(); reg.register(g)
        reg.revoke(g.grant_id,2)
        result=authorize_at_emission(reg,r,"private fact")
        self.assertEqual(result.reason_code,"UPSTREAM_DISCLOSURE_NOT_ALLOWED")

if __name__=="__main__": unittest.main(verbosity=2)
