"""Provider evidence trust boundary using Ed25519.

TEST_FIXTURE_ONLY. The provider signing private key is never part of this
module or repository. Verification requires an independently pinned public
key fingerprint and provider key ID.
"""
from __future__ import annotations
import base64
import hashlib
import json
from typing import Any
from datetime import datetime
from provider_key_registry import ProviderKeyRegistry
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

class ProviderEvidenceError(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code=code
        self.state="UNKNOWN"
        self.dispatch=False
        self.auto_resume=False

class ProviderEvidenceVerifier:
    REQUIRED_FIELDS={
        "schema_version","provider","provider_key_id","operation_id",
        "idempotency_key","provider_operation_ref","outcome",
        "observed_at","evidence_ref","query_nonce","signature_b64",
    }
    OUTCOMES={"CONFIRMED_NOT_APPLIED","CONFIRMED_APPLIED","OUTCOME_UNKNOWN"}

    @staticmethod
    def signing_bytes(record: dict[str, Any]) -> bytes:
        unsigned={k:v for k,v in record.items() if k!="signature_b64"}
        return json.dumps(unsigned,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

    @classmethod
    def verify(cls, record: dict[str, Any], *,
               expected_record_digest: str,
               expected_provider: str,
               expected_provider_key_id: str,
               expected_public_key_fingerprint: str,
               trusted_public_key_pem: str,
               expected_operation_id: str,
               expected_idempotency_key: str,
               expected_provider_operation_ref: str,
               expected_query_nonce: str) -> dict[str, Any]:
        pins=(expected_record_digest,expected_provider,expected_provider_key_id,
              expected_public_key_fingerprint,trusted_public_key_pem,
              expected_operation_id,expected_idempotency_key,
              expected_provider_operation_ref,expected_query_nonce)
        if not all(isinstance(v,str) and v.strip() for v in pins):
            raise ProviderEvidenceError("PROVIDER_TRUST_ANCHOR_REQUIRED")
        if not isinstance(record,dict) or set(record)!=cls.REQUIRED_FIELDS:
            raise ProviderEvidenceError("PROVIDER_EVIDENCE_SCHEMA_INVALID")
        if hashlib.sha256(cls.signing_bytes(record)+b"\x00"+record["signature_b64"].encode("ascii")).hexdigest()!=expected_record_digest:
            raise ProviderEvidenceError("PROVIDER_EVIDENCE_DIGEST_MISMATCH")
        if record.get("schema_version")!="0.1":
            raise ProviderEvidenceError("PROVIDER_EVIDENCE_VERSION_UNSUPPORTED")
        bindings=(("provider",expected_provider),("provider_key_id",expected_provider_key_id),
                  ("operation_id",expected_operation_id),("idempotency_key",expected_idempotency_key),
                  ("provider_operation_ref",expected_provider_operation_ref),("query_nonce",expected_query_nonce))
        for field,expected in bindings:
            if record.get(field)!=expected:
                raise ProviderEvidenceError("PROVIDER_EVIDENCE_BINDING_MISMATCH:"+field)
        if record.get("outcome") not in cls.OUTCOMES:
            raise ProviderEvidenceError("PROVIDER_EVIDENCE_OUTCOME_INVALID")
        for field in ("observed_at","evidence_ref","query_nonce"):
            if not isinstance(record.get(field),str) or not record[field].strip():
                raise ProviderEvidenceError("PROVIDER_EVIDENCE_FIELD_MISSING:"+field)
        try:
            public_key=serialization.load_pem_public_key(trusted_public_key_pem.encode("ascii"))
        except Exception as exc:
            raise ProviderEvidenceError("PROVIDER_PUBLIC_KEY_INVALID") from exc
        if not isinstance(public_key,Ed25519PublicKey):
            raise ProviderEvidenceError("PROVIDER_PUBLIC_KEY_TYPE_INVALID")
        raw_public=public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw)
        fingerprint=hashlib.sha256(raw_public).hexdigest()
        if fingerprint!=expected_public_key_fingerprint:
            raise ProviderEvidenceError("PROVIDER_PUBLIC_KEY_PIN_MISMATCH")
        try:
            signature=base64.b64decode(record["signature_b64"],validate=True)
            public_key.verify(signature,cls.signing_bytes(record))
        except Exception as exc:
            raise ProviderEvidenceError("PROVIDER_SIGNATURE_INVALID") from exc
        outcome=record["outcome"]
        return {
            "state":outcome,"provider_authenticated":True,
            "provider":expected_provider,"provider_key_id":expected_provider_key_id,
            "public_key_fingerprint":fingerprint,
            "operation_id":expected_operation_id,
            "idempotency_key":expected_idempotency_key,
            "provider_operation_ref":expected_provider_operation_ref,
            "query_nonce":expected_query_nonce,
            "retry_permitted_after_fresh_authorization":outcome=="CONFIRMED_NOT_APPLIED",
            "effect_already_applied":outcome=="CONFIRMED_APPLIED",
            "hold_for_reconciliation":outcome=="OUTCOME_UNKNOWN",
            "dispatch":False,"auto_resume":False,"grant":None,
            "authority_status":"NOT_ESTABLISHED_BY_PROVIDER_EVIDENCE",
        }

    @classmethod
    def verify_with_registry(cls, record: dict[str, Any], *,
               registry: dict[str, Any],
               expected_registry_digest: str,
               trusted_public_key_pem: str,
               now: datetime,
               expected_record_digest: str,
               expected_provider: str,
               expected_provider_key_id: str,
               expected_operation_id: str,
               expected_idempotency_key: str,
               expected_provider_operation_ref: str,
               expected_query_nonce: str) -> dict[str, Any]:
        key=ProviderKeyRegistry.resolve(
            registry,expected_registry_digest=expected_registry_digest,
            provider=expected_provider,key_id=expected_provider_key_id,now=now)
        result=cls.verify(
            record,expected_record_digest=expected_record_digest,
            expected_provider=expected_provider,
            expected_provider_key_id=expected_provider_key_id,
            expected_public_key_fingerprint=key["fingerprint_sha256"],
            trusted_public_key_pem=trusted_public_key_pem,
            expected_operation_id=expected_operation_id,
            expected_idempotency_key=expected_idempotency_key,
            expected_provider_operation_ref=expected_provider_operation_ref,
            expected_query_nonce=expected_query_nonce)
        result["provider_key_lifecycle_checked"]=True
        result["provider_key_registry_version"]=key["registry_version"]
        result["provider_key_registry_digest"]=key["registry_digest"]
        return result
