# 1111 Development Increment 06 — Durable Schema and Index Integrity

**Date:** 2026-12-21  
**Repository:** LIHUO-LOCALITY-001 / isolated 1111 mirror  
**Status:** Verified prototype; no production deployment.

## Delivered

- Added SQLite `schema_meta` and explicit schema version `1`.
- New databases record the schema version on initialization.
- Unknown/future schema versions fail closed with `UNSUPPORTED_SCHEMA_VERSION`; no silent reinterpretation occurs.
- Startup ledger verification now checks the idempotency index against the actual event ledger, transaction by transaction.
- Durable append rechecks idempotency-index consistency inside its write transaction before accepting a new batch. Corrupt indexes cannot be silently extended.
- Added tests for unsupported schema version and corrupted idempotency mappings.

## Verification

- Workflow: [1111 SAVE Compiler Isolated Tests](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50742045723)
- Run ID: `50742045723`
- Tested commit: `a2889c054174f884c23ad877528a3c478126f713`
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compile: PASS
- Test suite: **68 PASS, 0 FAIL, 0 ERROR**
- Test runtime: 0.110 seconds
- Evidence artifact ID: `17412986858`
- Artifact SHA-256: `6b3109a331da550e312096189239d8a411a8fe823d3fd4f9af8b301cb8524448`
- FULL CI on same commit: PASS — [run 50742045733](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50742045733)

## Remaining boundaries

- Version 1 is now recorded, but no forward migration from a prior released schema version has yet been implemented. Unknown versions are rejected rather than guessed.
- SQLite remains single-host; backup integrity, restore drills, filesystem failure semantics, and multi-host coordination remain unverified.
- Runtime authority/precondition booleans still depend on upstream validation.
- Changes remain on the isolated 001 mirror; no canonical LIHUOAISYS production merge/deployment.

## Next increment

Specify a backup/restore contract with a consistent SQLite snapshot, a manifest containing schema version, world identity, event count, terminal hash and idempotency-index digest, and an offline restore verifier. Test valid restore, wrong-world restore, truncated backup, altered manifest, and post-restore idempotent retry. Do not claim disaster-recovery readiness until restore drills pass.
