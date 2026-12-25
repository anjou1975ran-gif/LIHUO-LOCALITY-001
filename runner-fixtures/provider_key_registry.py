"""Externally pinned Provider public-key registry lifecycle.

TEST_FIXTURE_ONLY. Registry authenticity is established by an independently
distributed expected_registry_digest, not by the registry validating itself.
Only ACTIVE keys inside their validity window are accepted for new evidence.
"""
from __future__ import annotations
import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any

class ProviderKeyRegistryError(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code=code
        self.state="UNKNOWN"
        self.dispatch=False
        self.auto_resume=False

class ProviderKeyRegistry:
    REGISTRY_FIELDS={"schema_version","registry_version","generated_at","keys"}
    KEY_FIELDS={"provider","key_id","fingerprint_sha256","status","not_before","not_after"}
    REVOKED_FIELDS=KEY_FIELDS|{"revoked_at","revocation_reason"}
    STATUSES={"ACTIVE","RETIRED","REVOKED"}

    @staticmethod
    def canonical_bytes(value: dict[str, Any]) -> bytes:
        return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")

    @classmethod
    def digest(cls, registry: dict[str, Any]) -> str:
        return hashlib.sha256(cls.canonical_bytes(registry)).hexdigest()

    @staticmethod
    def _time(value: Any, field: str) -> datetime:
        if not isinstance(value,str) or not value.strip():
            raise ProviderKeyRegistryError("KEY_REGISTRY_TIME_INVALID:"+field)
        try:
            parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
        except ValueError as exc:
            raise ProviderKeyRegistryError("KEY_REGISTRY_TIME_INVALID:"+field) from exc
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ProviderKeyRegistryError("KEY_REGISTRY_TIME_MUST_BE_TIMEZONE_AWARE:"+field)
        return parsed.astimezone(timezone.utc)

    @classmethod
    def resolve(cls, registry: dict[str, Any], *,
                expected_registry_digest: str,
                provider: str, key_id: str, now: datetime,
                max_registry_age_seconds: int=86400) -> dict[str, Any]:
        if not isinstance(expected_registry_digest,str) or not expected_registry_digest.strip() or not isinstance(provider,str) or not provider.strip() or not isinstance(key_id,str) or not key_id.strip():
            raise ProviderKeyRegistryError("KEY_REGISTRY_TRUST_ANCHOR_REQUIRED")
        if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise ProviderKeyRegistryError("KEY_REGISTRY_NOW_MUST_BE_TIMEZONE_AWARE")
        if not isinstance(max_registry_age_seconds,int) or max_registry_age_seconds<=0:
            raise ProviderKeyRegistryError("KEY_REGISTRY_MAX_AGE_INVALID")
        if not isinstance(registry,dict) or set(registry)!=cls.REGISTRY_FIELDS:
            raise ProviderKeyRegistryError("KEY_REGISTRY_SCHEMA_INVALID")
        if registry.get("schema_version")!="0.1" or not isinstance(registry.get("registry_version"),str) or not registry["registry_version"].strip():
            raise ProviderKeyRegistryError("KEY_REGISTRY_VERSION_INVALID")
        actual_digest=cls.digest(registry)
        if actual_digest!=expected_registry_digest:
            raise ProviderKeyRegistryError("KEY_REGISTRY_TRUST_PIN_MISMATCH")
        current=now.astimezone(timezone.utc)
        generated=cls._time(registry.get("generated_at"),"generated_at")
        age=(current-generated).total_seconds()
        if age<0:
            raise ProviderKeyRegistryError("KEY_REGISTRY_GENERATED_IN_FUTURE")
        if age>max_registry_age_seconds:
            raise ProviderKeyRegistryError("KEY_REGISTRY_STALE")
        entries=registry.get("keys")
        if not isinstance(entries,list) or not entries:
            raise ProviderKeyRegistryError("KEY_REGISTRY_KEYS_INVALID")
        seen=set()
        active_by_provider={}
        for entry in entries:
            if not isinstance(entry,dict):
                raise ProviderKeyRegistryError("KEY_REGISTRY_ENTRY_INVALID")
            status=entry.get("status")
            expected_fields=cls.REVOKED_FIELDS if status=="REVOKED" else cls.KEY_FIELDS
            if set(entry)!=expected_fields:
                raise ProviderKeyRegistryError("KEY_REGISTRY_ENTRY_SCHEMA_INVALID")
            p=entry.get("provider"); kid=entry.get("key_id")
            if not isinstance(p,str) or not p.strip() or not isinstance(kid,str) or not kid.strip():
                raise ProviderKeyRegistryError("KEY_REGISTRY_IDENTITY_INVALID")
            identity=(p,kid)
            if identity in seen:
                raise ProviderKeyRegistryError("KEY_REGISTRY_DUPLICATE_KEY_ID")
            seen.add(identity)
            fp=entry.get("fingerprint_sha256")
            if not isinstance(fp,str) or re.fullmatch(r"[0-9a-f]{64}",fp) is None:
                raise ProviderKeyRegistryError("KEY_REGISTRY_FINGERPRINT_INVALID")
            if status not in cls.STATUSES:
                raise ProviderKeyRegistryError("KEY_REGISTRY_STATUS_INVALID")
            start=cls._time(entry.get("not_before"),"not_before")
            end=cls._time(entry.get("not_after"),"not_after")
            if start>=end:
                raise ProviderKeyRegistryError("KEY_REGISTRY_VALIDITY_WINDOW_INVALID")
            if status=="REVOKED":
                revoked=cls._time(entry.get("revoked_at"),"revoked_at")
                if revoked>end or not isinstance(entry.get("revocation_reason"),str) or not entry["revocation_reason"].strip():
                    raise ProviderKeyRegistryError("KEY_REGISTRY_REVOCATION_RECORD_INVALID")
            if status=="ACTIVE":
                active_by_provider[p]=active_by_provider.get(p,0)+1
        if any(count>1 for count in active_by_provider.values()):
            raise ProviderKeyRegistryError("KEY_REGISTRY_MULTIPLE_ACTIVE_KEYS")
        matches=[e for e in entries if e["provider"]==provider and e["key_id"]==key_id]
        if len(matches)!=1:
            raise ProviderKeyRegistryError("PROVIDER_KEY_NOT_REGISTERED")
        selected=matches[0]
        if selected["status"]=="REVOKED":
            raise ProviderKeyRegistryError("PROVIDER_KEY_REVOKED")
        if selected["status"]=="RETIRED":
            raise ProviderKeyRegistryError("PROVIDER_KEY_RETIRED")
        start=cls._time(selected["not_before"],"not_before")
        end=cls._time(selected["not_after"],"not_after")
        if current<start:
            raise ProviderKeyRegistryError("PROVIDER_KEY_NOT_YET_VALID")
        if current>=end:
            raise ProviderKeyRegistryError("PROVIDER_KEY_EXPIRED")
        return {
            "provider":provider,"key_id":key_id,
            "fingerprint_sha256":selected["fingerprint_sha256"],
            "registry_version":registry["registry_version"],
            "registry_digest":actual_digest,
            "key_status":"ACTIVE","key_lifecycle_checked":True,
            "dispatch":False,"auto_resume":False,"grant":None,
        }
