"""A04 fixture: current anchor commits to a single eligible recovery pin set.
Separate recovery anchor domain; not the provider registry anchor.
"""
from beta1_contracts import digest
from trust_anchor_store import TrustAnchorStoreError
from witnessed_recovery import restore_with_witness

def eligibility_digest(pins):
    return digest({"domain":"RANACE-RECOVERY-ELIGIBILITY-V1","pins":pins})

def restore_current(root, *, pins, anchor_store, body, **kwargs):
    pins=dict(pins)
    anchor=anchor_store.read()
    if anchor["digest"] != eligibility_digest(pins):
        raise TrustAnchorStoreError("RECOVERY_NOT_CURRENTLY_ELIGIBLE")
    if not isinstance(body,dict) or body.get("anchor") != {k:anchor[k] for k in ("epoch","digest","root_fingerprint")}:
        raise TrustAnchorStoreError("RECOVERY_ANCHOR_MISMATCH")
    result=restore_with_witness(root,pins=pins,anchor_store=anchor_store,body=body,**kwargs)
    if anchor_store.read()!=anchor:
        raise TrustAnchorStoreError("RECOVERY_ANCHOR_CHANGED")
    result["eligibility_anchor_matched"]=True
    return result
