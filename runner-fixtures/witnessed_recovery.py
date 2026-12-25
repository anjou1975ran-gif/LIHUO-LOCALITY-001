"""Fixture composition; signed scope binds all recovery pins, not authority."""
from beta1_contracts import digest
from nonce_store import verify_once
from runtime_recovery import RuntimeRecovery

def recovery_scope(pins):
    return "RANACE-RECOVERY-V1:"+digest(pins)

def restore_with_witness(root, *, pins, nonce_store, anchor_store, expected_nonce, body, signature, public_pem, expected_fingerprint):
    verify_once(nonce_store,anchor_store,expected_nonce=expected_nonce,
        expected_scope=recovery_scope(pins),body=body,signature=signature,
        public_pem=public_pem,expected_fingerprint=expected_fingerprint)
    result=RuntimeRecovery.restore(root,**pins)
    result["witness_scope_verified"]=True
    return result
