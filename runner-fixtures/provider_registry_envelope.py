"""Signed Provider registry snapshot envelope with caller-held anti-rollback anchor.

TEST_FIXTURE_ONLY. The caller must persist last_accepted_epoch and
last_accepted_digest in storage independent of the replaceable registry file.
"""
from __future__ import annotations
import base64
import hashlib
import json
from typing import Any
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from provider_key_registry import ProviderKeyRegistry

class ProviderRegistryEnvelopeError(ValueError):
    def __init__(self,code:str):
        super().__init__(code)
        self.code=code
        self.state="UNKNOWN"
        self.dispatch=False
        self.auto_resume=False

class ProviderRegistryEnvelope:
    FIELDS={"schema_version","epoch","previous_digest","registry","signature_b64"}
    ZERO_DIGEST="0"*64

    @staticmethod
    def signing_bytes(envelope:dict[str,Any])->bytes:
        unsigned={k:v for k,v in envelope.items() if k!="signature_b64"}
        return json.dumps(unsigned,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

    @classmethod
    def verify(cls,envelope:dict[str,Any],*,trusted_root_public_key_pem:str,
               expected_root_fingerprint:str,last_accepted_epoch:int,
               last_accepted_digest:str)->dict[str,Any]:
        if not isinstance(trusted_root_public_key_pem,str) or not trusted_root_public_key_pem.strip() or not isinstance(expected_root_fingerprint,str) or not expected_root_fingerprint.strip():
            raise ProviderRegistryEnvelopeError("REGISTRY_ROOT_TRUST_ANCHOR_REQUIRED")
        if not isinstance(last_accepted_epoch,int) or last_accepted_epoch<0 or not isinstance(last_accepted_digest,str) or len(last_accepted_digest)!=64:
            raise ProviderRegistryEnvelopeError("REGISTRY_ANTI_ROLLBACK_ANCHOR_INVALID")
        if not isinstance(envelope,dict) or set(envelope)!=cls.FIELDS:
            raise ProviderRegistryEnvelopeError("REGISTRY_ENVELOPE_SCHEMA_INVALID")
        if envelope.get("schema_version")!="0.1" or not isinstance(envelope.get("epoch"),int) or envelope["epoch"]<1:
            raise ProviderRegistryEnvelopeError("REGISTRY_ENVELOPE_VERSION_OR_EPOCH_INVALID")
        if envelope["epoch"]!=last_accepted_epoch+1:
            raise ProviderRegistryEnvelopeError("REGISTRY_EPOCH_NOT_SUCCESSOR")
        if envelope.get("previous_digest")!=last_accepted_digest:
            raise ProviderRegistryEnvelopeError("REGISTRY_PREVIOUS_DIGEST_MISMATCH")
        registry=envelope.get("registry")
        if not isinstance(registry,dict):
            raise ProviderRegistryEnvelopeError("REGISTRY_PAYLOAD_INVALID")
        try:
            root=serialization.load_pem_public_key(trusted_root_public_key_pem.encode("ascii"))
        except Exception as exc:
            raise ProviderRegistryEnvelopeError("REGISTRY_ROOT_PUBLIC_KEY_INVALID") from exc
        if not isinstance(root,Ed25519PublicKey):
            raise ProviderRegistryEnvelopeError("REGISTRY_ROOT_PUBLIC_KEY_TYPE_INVALID")
        raw=root.public_bytes(encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw)
        fingerprint=hashlib.sha256(raw).hexdigest()
        if fingerprint!=expected_root_fingerprint:
            raise ProviderRegistryEnvelopeError("REGISTRY_ROOT_FINGERPRINT_MISMATCH")
        try:
            signature=base64.b64decode(envelope["signature_b64"],validate=True)
            root.verify(signature,cls.signing_bytes(envelope))
        except Exception as exc:
            raise ProviderRegistryEnvelopeError("REGISTRY_ROOT_SIGNATURE_INVALID") from exc
        registry_digest=ProviderKeyRegistry.digest(registry)
        envelope_digest=hashlib.sha256(cls.signing_bytes(envelope)+b"\\x00"+envelope["signature_b64"].encode("ascii")).hexdigest()
        return {"registry":registry,"registry_digest":registry_digest,
                "epoch":envelope["epoch"],"envelope_digest":envelope_digest,
                "root_fingerprint":fingerprint,"root_signature_valid":True,
                "anti_rollback_checked":True,"next_anchor_epoch":envelope["epoch"],
                "next_anchor_digest":envelope_digest,
                "dispatch":False,"auto_resume":False,"grant":None}
