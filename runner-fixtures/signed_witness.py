"""Challenge-bound signed witness verification; fixture only."""
import json, hashlib, base64, re
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from independent_witness import verify_current_anchor
from trust_anchor_store import TrustAnchorStoreError

def signing_bytes(body):
    return b"RANACE-WITNESS-V1\x00"+json.dumps(body,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def verify_signed_witness(store, *, body, signature, public_pem, expected_fingerprint, expected_nonce, expected_scope):
    try:
        if not isinstance(body,dict) or set(body)!={"nonce","scope","anchor"}:
            raise ValueError()
        if not isinstance(expected_nonce,str) or not re.fullmatch("[0-9a-f]{64}",expected_nonce) or body["nonce"]!=expected_nonce:
            raise ValueError()
        if not isinstance(expected_scope,str) or not expected_scope or body["scope"]!=expected_scope:
            raise ValueError()
        key=serialization.load_pem_public_key(public_pem.encode("ascii"))
        if not isinstance(key,Ed25519PublicKey):
            raise ValueError()
        raw=key.public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
        if hashlib.sha256(raw).hexdigest()!=expected_fingerprint:
            raise ValueError()
        key.verify(base64.b64decode(signature,validate=True),signing_bytes(body))
    except Exception as exc:
        raise TrustAnchorStoreError("SIGNED_WITNESS_INVALID") from exc
    return verify_current_anchor(store,witness=body["anchor"])
