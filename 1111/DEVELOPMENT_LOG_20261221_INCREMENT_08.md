# 1111 Development Increment 08 — Authenticated Backup Manifest Boundary

**Date:** 2026-12-21  
**Repository:** LIHUO-LOCALITY-001 / isolated 1111 mirror  
**Status:** Pluggable authentication interface and test doubles verified; production signing not configured.

## Delivered

- Added `backup_auth.py` with explicit `BackupSigner` and `BackupTrustStore` protocols.
- No private key, signing algorithm, or production trust root is embedded in the repository.
- `create_backup(..., signer=...)` can attach signer identity, key ID, world-specific scope, and signature to the integrity manifest.
- Signature input is the canonical integrity manifest including its manifest SHA-256. Authentication metadata is stored separately from the signed payload.
- `restore_backup(..., trust_store=..., require_authenticated=...)` verifies the manifest checksum and then asks the injected trust store to authenticate signer, key, scope, payload and signature before restoring.
- Signed backup + missing trust store fails closed.
- Authenticated restore can require signatures; unsigned backups are rejected when `require_authenticated=True`.
- Signer scope is bound to `world_backup:<world_id>`; a signer lacking that scope cannot create an authenticated backup, and restore rejects a mismatched scope.
- Recognized trust failures include invalid signature, unknown key, unknown signer and scope mismatch.

## Verification

- Workflow: [1111 SAVE Compiler Isolated Tests](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50759440364)
- Run ID: `50759440364`
- Tested commit: `122c234d49014381a30c7ceda1024c7362e7b778`
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compile: PASS
- Test suite: **78 PASS, 0 FAIL, 0 ERROR**
- Test runtime: 1.856 seconds
- Evidence artifact ID: `17419103448`
- Artifact SHA-256: `7d3f419134757bdc923b130a84c5e35ef204da881352baa7710f2b5e6a4d8331`
- FULL CI on same commit: PASS — [run 50759440514](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50759440514)

## Authentication test coverage

- Unsigned backup rejected when authentication is mandatory.
- Valid signed backup restored with a trusted key.
- Invalid signature rejected.
- Unknown key rejected.
- Wrong signer scope rejected.
- Signed backup rejected when trust store is unavailable.

## Important qualification

Tests use a test-only HMAC adapter to exercise the signer/trust-store contract. This is not a production digital-signature implementation and its embedded test secret is not a production key. The repository contains only interfaces; a production adapter must use an approved asymmetric signature/KMS/HSM service, protected key custody, signer identity governance, key rotation/revocation, and an independently provisioned trust store.

The workflow test proves interface behavior, not real-world identity assurance. Current backups remain **test-authenticated** only when the test adapter is used; unsigned backups remain checksum-verified, not authenticated.

## Next increment

Define the production trust lifecycle contract: signer enrollment, key ID uniqueness, allowed world scopes, revocation, rotation overlap, expiry, audit trail, and offline verification bundle. Add a production adapter only after selecting an external KMS/HSM and algorithm. Do not generate or commit private keys, and do not promote test HMAC fixtures as deployable security.
