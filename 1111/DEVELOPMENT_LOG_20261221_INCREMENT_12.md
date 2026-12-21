# 1111 Development Increment 12 — Backup Trust and SQLite Snapshot Threat Model

**Date:** 2026-12-21  
**Repository:** LIHUO-LOCALITY-001 / isolated 1111 mirror  
**Status:** THREAT MODEL REVIEW + TWO FAIL-CLOSED FIXES VERIFIED  
**Commit under test:** d0aebe62deb110fce79b670fb43bdbb7d712d3d1  
**Environment:** Ubuntu 22.04 / Python 3.12.16  
**Scope:** Backup signer, authenticated trust-bundle distribution, offline trust policy, SQLite backup/restore, event ledger and idempotency index.

---

## 1. Executive result

The review found two concrete validation gaps and proved both with negative tests before fixing them.

1. **Trust-bundle record validation occurred too late / incompletely.** A correctly bootstrap-signed envelope could carry malformed key records. The loader advanced the anti-rollback version before the later BackupTrustBundle constructor rejected some records. This could strand the trust channel at a higher version and deny later valid recovery.
2. **Authenticated SQLite restore accepted unknown database objects.** A signed backup could be modified after creation by adding an extra table, trigger, or column while leaving the logical ledger and signed manifest unchanged. Restore verified the manifest and event ledger but did not reject those extra SQLite objects.

Both gaps now have explicit fail-closed controls and regression tests.

**Final verification:** 119/119 SAVE Compiler Isolated Tests PASS; FULL CI SUCCESS; Locality Kernel SUCCESS; Fireseed Return Station 12/12 PASS. This is still an isolated prototype, not production cryptographic assurance.

## 2. Threat model

### Protected assets

- World identity and initial state.
- Ordered event ledger and event hash chain.
- Idempotency index and transaction-to-event mapping.
- Backup manifest, world scope, signer/key identity and signature.
- Trust bundle provenance, validity, version high-water mark, key rotation and revocation.
- Restore destination integrity and the rule that invalid snapshots never become active worlds.

### Adversary capabilities considered

- Modify a backup SQLite file after it has been signed.
- Add tables, columns, triggers, views or user-defined indexes.
- Supply malformed but correctly bootstrap-signed trust-bundle records.
- Replay an old trust bundle or present an expired bundle.
- Present an unknown, revoked, expired, not-yet-valid or wrong-scope backup key.
- Cause the trust service, version store, time source or verifier to fail.
- Possess a backup writer credential or signing key.
- Compromise the bootstrap root or the local anti-rollback store.

### Explicitly out of scope for this prototype

- Production KMS/HSM compromise resistance.
- Production asymmetric signature algorithm validation.
- Hardware-backed anti-rollback storage.
- Trusted time infrastructure.
- Semantic truth of the game-world events themselves.
- Host deployment, key provisioning and operational recovery drills.

## 3. Finding A — Trust record validation before anti-rollback acceptance

### Pre-fix evidence

Added six negative tests. Before the fix, the 112-test suite reported six failures:

- Empty signer identity accepted.
- Invalid key validity window accepted.
- Empty scope list accepted.
- A string was converted into a tuple of individual characters and accepted.
- Boolean True was accepted as an integer epoch.
- String "false" was accepted as a truthy revocation flag.

The loader could accept the signed envelope and advance the version store before a later trust-policy construction rejected the malformed record.

### Fix

- TrustKeyRecord.__post_init__ now validates non-empty identity, tuple scope shape, non-empty unique scope values, exact integer validity epochs, a valid time window, and an exact boolean revocation flag.
- load_authenticated_trust_bundle validates bootstrap signer identity, envelope integer types, each record's identity, JSON list scopes, validity epochs and revocation flag before calling accept_bundle.
- Boolean values are not accepted as integers.
- The current high-water value must be a non-negative exact integer; malformed version-store state fails closed.
- The accepted trust records and version still depend on the external accept_bundle implementation honoring its atomicity contract.

### Added regression tests

- Invalid record identity.
- Invalid record validity window.
- Empty scope list.
- String scope instead of a JSON list.
- Boolean key epoch.
- Non-boolean revocation flag.
- Boolean trust-bundle version.
- Boolean trust-bundle issuance time.
- Empty bootstrap signer identity.
- Invalid version-store state.

## 4. Finding B — SQLite snapshot schema injection

### Pre-fix evidence

Added three signed-backup restore attacks. Before the fix, all three were accepted by the restore path:

1. Add an attacker-controlled table and row.
2. Add an attacker-controlled trigger on the event table.
3. Add an unexpected column to the event table.

The logical event hash chain, idempotency index and signed backup manifest remained valid because those extra SQLite objects were outside the manifest's logical projection.

### Fix

Added _schema_validation_errors to SQLiteLedgerStore and invoked it before source snapshot verification, before backup restore reads the manifest, and during ledger replay.

The verifier now checks:

- Required table set and optional backup-manifest table.
- No unknown tables, triggers, views or user-defined indexes.
- Exact column names and order.
- Exact declared column types.
- Primary-key layout.
- Unique-index column sets.
- Foreign-key relationships.
- NOT NULL layout.
- A backup restore must contain the backup-manifest table.

Unexpected objects and schema drift are rejected before restore publication. The existing staged restore and atomic destination publication remain in place.

### Added regression tests

- Unexpected table rejection.
- Unexpected trigger rejection.
- Extra ledger column rejection.

## 5. Security invariants

1. A trust bundle is not accepted until bootstrap signature, envelope format, identity, validity, monotonic version and every key record have passed validation.
2. Malformed trust records cannot advance the anti-rollback high-water mark.
3. A trust-bundle version and its records must be accepted atomically by the production version store.
4. Unknown, revoked, expired, not-yet-valid or wrong-scope keys never authenticate a backup.
5. An expired trust bundle produces TRUST_STATUS_UNKNOWN; it is not silently treated as current trust.
6. A restore must match the expected world, supported schema, manifest, event chain, idempotency index, signer identity, key identity, scope and signature.
7. Unknown SQLite objects and schema drift are rejected before a restored database is published.
8. Restore never overwrites an existing destination.
9. Runtime state is not published before durable persistence succeeds.
10. A signature proves that a trusted signer authenticated the signed manifest; it does not prove that the signed world events are semantically true.

## 6. Residual risks and production gates

| Risk | Current prototype state | Required production control |
|---|---|---|
| Backup signer / crypto | Test-only HMAC | External KMS/HSM with approved asymmetric algorithm |
| Bootstrap root | Test-only HMAC verifier | Independently provisioned root, dual control or threshold signing, audited rotation |
| Anti-rollback store | In-memory test store | Durable rollback-resistant high-water store; atomic records + version commit |
| Time source | Injected test clock | Trusted time source and explicit stale/offline policy |
| Unsigned restore default | require_authenticated=False remains API default for compatibility | Production wrapper must always set require_authenticated=True; unsigned restore requires explicit test/legacy policy |
| Signer compromise | Signature can be valid for maliciously authored data | Separate writer and signer roles, scoped credentials, approval policy, restore review and audit |
| Bootstrap root compromise | Root can authorize malicious trust records | Out-of-band recovery root, threshold approval and emergency root rotation |
| Semantic event truth | Hash chain and signature only prove integrity/authorship | Source provenance and domain-level validation before accepting world state |
| Repeated restore to new destinations | Same backup can create separate copies | Operational restore lineage / world ownership registry to prevent accidental forks |
| Filesystem power-loss durability | SQLite snapshot is checkpointed and staged; directory/file fsync durability not yet proven | Platform-specific fsync and crash-recovery test |
| SQLite schema evolution | Strict schema V1 allowlist now enforced | Versioned migrations with explicit allowlist and migration tests |

The default unsigned-restore compatibility behavior is not accepted as a production policy. The production entry point must force authentication on.

## 7. Verification

- Commit: d0aebe62deb110fce79b670fb43bdbb7d712d3d1
- SAVE Compiler Isolated Tests: **119 PASS, 0 FAIL, 0 ERROR**
- FULL CI: SUCCESS
- Locality Kernel: SUCCESS
- Fireseed Return Station: **12/12 PASS**
- Environment: Ubuntu 22.04 / Python 3.12.16
- Evidence artifact: 17426503159

### Test sequence

- Pre-fix trust-record tests: 112 tests, 6 expected failures proving malformed records were accepted.
- Post-fix trust-record tests: 116 tests PASS.
- Pre-fix SQLite schema-injection tests: 119 tests, 3 expected failures proving extra objects were accepted.
- Post-fix schema allowlist tests: 119 tests PASS.

## 8. Qualification

The review and fixes improve prototype fail-closed behavior. They do not establish production signature security, a production trust root, a durable anti-rollback store, trusted time, Host deployment or semantic truth of saved events.

**Next increment:** design the production trust-root and anti-rollback deployment contract without procuring services: signer/bootstrap separation, recovery root, durable high-water interface, trusted-time contract, authenticated-restore wrapper, and crash-safe publication tests. Keep all work in LIHUO-LOCALITY-001; no new spending and no formal MAIN changes.
