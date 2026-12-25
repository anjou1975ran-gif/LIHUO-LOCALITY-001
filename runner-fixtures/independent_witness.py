"""Independent witness comparison primitive; no witness transport or authority."""
from trust_anchor_store import TrustAnchorStoreError, TrustAnchorStore

def verify_current_anchor(store, *, witness):
    if not isinstance(witness,dict) or set(witness)!={"epoch","digest","root_fingerprint"}:
        raise TrustAnchorStoreError("WITNESS_UNAVAILABLE_OR_INVALID")
    if type(witness["epoch"]) is not int or witness["epoch"]<0 or not all(TrustAnchorStore._valid_hex(witness[k]) for k in ("digest","root_fingerprint")):
        raise TrustAnchorStoreError("WITNESS_UNAVAILABLE_OR_INVALID")
    current=store.read()
    if any(current[k]!=witness[k] for k in witness):
        raise TrustAnchorStoreError("WITNESS_ANCHOR_MISMATCH")
    return {"state":"MATCHED_QUARANTINED","dispatch":False,"auto_resume":False,"grant":None}
