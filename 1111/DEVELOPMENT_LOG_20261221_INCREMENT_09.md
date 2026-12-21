# 1111 Development Increment 09 — Offline Backup Trust Lifecycle Policy

**Date:** 2026-12-21  
**Repository:** LIHUO-LOCALITY-001 / isolated 1111 mirror  
**Status:** Trust-policy prototype verified; production trust root not provisioned.

## Delivered

Added `backup_trust_policy.py`, an offline trust-bundle policy layer that implements the existing BackupTrustStore verification contract.

Each trust record contains signer identity, globally unique key ID, algorithm identifier, external public-key reference, allowed world scopes, validity window, and revocation state. It contains no private key material.

Policy decisions are fail-closed:
- Unknown key ID → UNKNOWN_KEY.
- Signer/key identity mismatch → UNKNOWN_SIGNER.
- Revoked key → REVOKED_KEY.
- Missing exact world scope → SIGNER_SCOPE_MISMATCH.
- Before activation → KEY_NOT_YET_VALID.
- At or after expiry → KEY_EXPIRED.
- Cryptographic adapter failure or invalid signature → INVALID_SIGNATURE.

Key rotation supports overlapping active key IDs for the same signer. Revocation applies immediately to the selected key record. An optional audit sink records signer, key ID, scope, outcome and timestamp, never signature bytes or secret material.

Time is injected through a provider so expiry decisions are deterministic in tests and can be connected to an approved trusted clock in production. Cryptographic verification is delegated to an injected adapter addressed by public-key reference.

## Verification

- Workflow: [1111 SAVE Compiler Isolated Tests](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50759678792)
- Run ID: `50759678792`
- Tested commit: `1ee9fecf03a0ec048d287a28f0d1c19ad35268ae`
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compile: PASS
- Test suite: **89 PASS, 0 FAIL, 0 ERROR**
- Test runtime: 0.244 seconds
- Evidence artifact ID: `17419573849`
- Artifact SHA-256: `cebe7ab799cff7754ae73cda08e7e83233b048f2e2e88414cc0f318ea0faf3ee`
- FULL CI on same commit: PASS — [run 50759678970](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50759678970)

## Test coverage

- Valid signature and active key.
- Unknown key and signer mismatch.
- Wrong world scope.
- Revoked key.
- Not-yet-valid and expired key.
- Invalid signature.
- Overlapping key rotation.
- Duplicate key ID rejection.
- Audit success/failure events without signature or secret leakage.

## Qualification

The test suite uses a test-only HMAC verifier adapter. It proves policy routing and fail-closed outcomes, not production asymmetric signature assurance. The production trust bundle must be distributed and governed independently from the backup source; a backup must not be allowed to supply its own trust root.

## Next increment

Define the operational trust-bundle distribution and recovery boundary: authenticated bundle provenance, monotonically increasing bundle version, rollback protection, offline verifier packaging, revocation freshness, and emergency recovery when the trust service is unavailable. The offline verifier must distinguish “revoked” from “revocation status unknown”; unknown status must not be silently treated as trusted.
