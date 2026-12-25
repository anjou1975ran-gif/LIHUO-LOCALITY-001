import unittest,tempfile,threading,subprocess,sys
from pathlib import Path
from effect_gate import EffectGate,EffectGateError
class EffectGateTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.path=Path(t.name)/"effects.db";self.gate=EffectGate.provision(self.path)
    def claim(self):return self.gate.claim(operation_id="op1",idempotency_key="idem1",record_digest="d"*64)
    def test_first_claim_never_dispatches(self):
        r=self.claim();self.assertEqual(r["state"],"CLAIMED");self.assertFalse(r["dispatch"]);self.assertIsNone(r["grant"])
    def test_duplicate_operation_rejected(self):
        self.claim()
        with self.assertRaisesRegex(EffectGateError,"ALREADY_CLAIMED"):self.claim()
    def test_duplicate_idempotency_key_rejected(self):
        self.claim()
        with self.assertRaises(EffectGateError):self.gate.claim(operation_id="op2",idempotency_key="idem1",record_digest="e"*64)
    def test_atomic_outcome_transition(self):
        self.claim();r=self.gate.record_outcome("op1","CLAIMED","OUTCOME_UNKNOWN")
        self.assertEqual(r["state"],"OUTCOME_UNKNOWN");self.assertFalse(r["dispatch"])
        with self.assertRaisesRegex(EffectGateError,"STATE_CONFLICT"):self.gate.record_outcome("op1","CLAIMED","CONFIRMED_APPLIED")
    def test_unknown_never_retryable(self):
        self.claim();self.gate.record_outcome("op1","CLAIMED","OUTCOME_UNKNOWN")
        with self.assertRaises(EffectGateError):self.claim()
    def test_two_process_claim_race(self):
        code="import sys; from effect_gate import EffectGate,EffectGateError;\ntry: EffectGate(sys.argv[1]).claim(operation_id='op1',idempotency_key='idem1',record_digest='d'*64); print('PASS')\nexcept EffectGateError as e: print(e.code)"
        ps=[subprocess.Popen([sys.executable,"-c",code,str(self.path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(2)]
        out=[p.communicate(timeout=20)[0].decode().strip() for p in ps]
        self.assertCountEqual(out,["PASS","EFFECT_ALREADY_CLAIMED"])
    def test_missing_store_fails_closed(self):
        self.path.unlink()
        with self.assertRaisesRegex(EffectGateError,"UNAVAILABLE"):self.claim()
