"""Provider key registry lifecycle tests using synthetic public-key fingerprints."""
import hashlib
import unittest
from datetime import datetime,timezone,timedelta
from provider_key_registry import ProviderKeyRegistry,ProviderKeyRegistryError

NOW=datetime(2026,12,25,17,0,0,tzinfo=timezone.utc)
def entry(key_id="key-02",status="ACTIVE",fp="a"*64,provider="fixture-provider"):
    item={"provider":provider,"key_id":key_id,"fingerprint_sha256":fp,"status":status,
          "not_before":"2026-12-25T00:00:00Z","not_after":"2027-12-25T00:00:00Z"}
    if status=="REVOKED":
        item.update({"revoked_at":"2026-12-25T16:00:00Z","revocation_reason":"fixture compromise"})
    return item
def registry(keys=None,generated="2026-12-25T16:30:00Z"):
    return {"schema_version":"0.1","registry_version":"fixture-v2","generated_at":generated,
            "keys":keys if keys is not None else [entry()]}

class ProviderKeyRegistryTests(unittest.TestCase):
    def resolve(self,r=None,**kwargs):
        r=r or registry()
        args={"expected_registry_digest":ProviderKeyRegistry.digest(r),"provider":"fixture-provider",
              "key_id":"key-02","now":NOW,"max_registry_age_seconds":3600}
        args.update(kwargs)
        return ProviderKeyRegistry.resolve(r,**args)
    def test_active_key_resolves_from_pinned_registry(self):
        r=self.resolve()
        self.assertEqual(r["key_status"],"ACTIVE")
        self.assertTrue(r["key_lifecycle_checked"])
        self.assertFalse(r["dispatch"]);self.assertFalse(r["auto_resume"]);self.assertIsNone(r["grant"])
    def test_registry_digest_mismatch_fails_closed(self):
        with self.assertRaisesRegex(ProviderKeyRegistryError,"TRUST_PIN_MISMATCH"):
            self.resolve(expected_registry_digest="0"*64)
    def test_missing_external_registry_pin_fails_closed(self):
        with self.assertRaisesRegex(ProviderKeyRegistryError,"TRUST_ANCHOR_REQUIRED"):
            self.resolve(expected_registry_digest="")
    def test_unknown_key_is_rejected(self):
        with self.assertRaisesRegex(ProviderKeyRegistryError,"NOT_REGISTERED"):
            self.resolve(key_id="missing")
    def test_wrong_provider_is_rejected(self):
        with self.assertRaisesRegex(ProviderKeyRegistryError,"NOT_REGISTERED"):
            self.resolve(provider="other-provider")
    def test_revoked_key_is_rejected(self):
        r=registry([entry(status="REVOKED")])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"KEY_REVOKED"):self.resolve(r)
    def test_retired_old_key_is_rejected_after_rotation(self):
        r=registry([entry(status="RETIRED",key_id="key-01",fp="1"*64),entry(key_id="key-02",fp="2"*64)])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"KEY_RETIRED"):
            self.resolve(r,key_id="key-01")
    def test_new_active_key_is_selected_after_rotation(self):
        r=registry([entry(status="RETIRED",key_id="key-01",fp="1"*64),entry(key_id="key-02",fp="2"*64)])
        result=self.resolve(r,key_id="key-02")
        self.assertEqual(result["fingerprint_sha256"],"2"*64)
    def test_key_not_yet_valid_is_rejected(self):
        r=registry([{"provider":"fixture-provider","key_id":"key-02","fingerprint_sha256":"a"*64,
          "status":"ACTIVE","not_before":"2026-12-26T00:00:00Z","not_after":"2027-12-25T00:00:00Z"}])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"NOT_YET_VALID"):self.resolve(r)
    def test_expired_key_is_rejected(self):
        r=registry([{"provider":"fixture-provider","key_id":"key-02","fingerprint_sha256":"a"*64,
          "status":"ACTIVE","not_before":"2025-01-01T00:00:00Z","not_after":"2026-12-25T16:00:00Z"}])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"KEY_EXPIRED"):self.resolve(r)
    def test_stale_registry_is_rejected(self):
        r=registry(generated="2026-12-24T00:00:00Z")
        with self.assertRaisesRegex(ProviderKeyRegistryError,"REGISTRY_STALE"):self.resolve(r)
    def test_future_registry_is_rejected(self):
        r=registry(generated="2026-12-25T18:00:00Z")
        with self.assertRaisesRegex(ProviderKeyRegistryError,"GENERATED_IN_FUTURE"):self.resolve(r)
    def test_duplicate_provider_key_id_is_rejected(self):
        r=registry([entry(),entry(fp="b"*64)])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"DUPLICATE_KEY_ID"):self.resolve(r)
    def test_multiple_active_keys_for_provider_are_rejected(self):
        r=registry([entry(),entry(key_id="key-03",fp="b"*64)])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"MULTIPLE_ACTIVE_KEYS"):self.resolve(r)
    def test_revoked_entry_requires_reason_and_time(self):
        r=registry([{"provider":"fixture-provider","key_id":"key-02","fingerprint_sha256":"a"*64,
          "status":"REVOKED","not_before":"2026-12-25T00:00:00Z","not_after":"2027-12-25T00:00:00Z",
          "revoked_at":"2026-12-25T16:00:00Z","revocation_reason":""}])
        with self.assertRaisesRegex(ProviderKeyRegistryError,"ENTRY_SCHEMA_INVALID|REVOCATION_RECORD_INVALID"):self.resolve(r)
    def test_timezone_naive_now_is_rejected(self):
        with self.assertRaisesRegex(ProviderKeyRegistryError,"TIMEZONE_AWARE"):
            self.resolve(now=datetime(2026,12,25,17,0,0))
if __name__=="__main__":unittest.main(verbosity=2)
