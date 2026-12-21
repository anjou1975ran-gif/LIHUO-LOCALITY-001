# 1111 Development Increment 07 — Verified Backup and Restore

**Date:** 2026-12-21  
**Repository:** LIHUO-LOCALITY-001 / isolated 1111 mirror  
**Status:** Verified backup/restore prototype; not disaster-recovery certification.

## Delivered

- Added a consistent SQLite online backup using SQLite's backup API.
- Backup contains the full database snapshot plus an embedded manifest.
- Manifest binds:
  - backup format and schema version;
  - world identity;
  - event count;
  - terminal event hash (or initial-state anchor for an empty ledger);
  - initial-state SHA-256;
  - idempotency-index SHA-256;
  - manifest SHA-256.
- Restore refuses an existing destination, checks expected world identity, manifest integrity, supported schema version, event-chain integrity, idempotency index, event count and content-derived manifest values before copying the backup into a new database.
- Restored database is re-opened and verified before success is returned.

## Verification

- Workflow: [1111 SAVE Compiler Isolated Tests](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50742262549)
- Run ID: `50742262549`
- Tested commit: `b6f065bef43ef7561ed35aa37790679cf3ad99f5`
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compile: PASS
- Test suite: **72 PASS, 0 FAIL, 0 ERROR**
- Test runtime: 0.120 seconds
- Evidence artifact ID: `17412088485`
- Artifact SHA-256: `f8592df40847967f161f244fb04ecae1f6de2fc4b371e30f2b9a8d522849e3a9`
- FULL CI on same commit: PASS — [run 50742262485](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50742262485)

## Test coverage

- Valid backup and restore.
- Post-restore state replay and idempotent retry without duplicate event.
- Wrong-world restore rejection.
- Altered manifest rejection.
- Truncated SQLite backup rejection.
- Existing prior ledger and idempotency integrity tests remain passing.

## Explicit limitations

- The manifest is a consistency/tamper-detection checksum, not a digital signature. A privileged attacker able to rewrite both the database and manifest can recompute the hashes.
- No off-host backup transfer, encryption-at-rest, key management, retention policy, scheduled backups, or restore-time objective is established.
- The test uses local temporary files and does not prove power-loss behavior, storage-device durability, or operational disaster recovery.
- No production merge or deployment.

## Next increment

Add an optional signed backup manifest boundary with explicit signer identity, key ID, signature verification interface and fail-closed behavior when trust material is unavailable. Do not embed private signing keys in the repository. Test unsigned, invalid signature, unknown key, wrong signer scope, and valid signature. Until an external key-management authority is connected, the system must label backups checksum-verified, not authenticated.
