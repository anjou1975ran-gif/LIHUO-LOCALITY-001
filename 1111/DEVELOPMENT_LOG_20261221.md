# 1111 Runtime / SAVE Isolated Development Log

**Date:** 2026-12-21  
**Test host:** LIHUO-LOCALITY-001 GitHub-hosted runner  
**Scope:** Isolated mirror only; no production merge into LIHUOAISYS.

## Increment completed

1. Mirrored the 1111 runtime modules and their tests into `1111/` on LIHUO-LOCALITY-001.
2. Added an isolated GitHub Actions workflow that compiles all mirrored Python modules and discovers all `test_*.py` tests.
3. Hardened the isolated SAVE compiler:
   - Reject duplicate source references.
   - Reject a selected source set when one selected evidence record explicitly invalidates another selected reference.
   - Require a correction record to carry at least one explicit invalidation target.
   - Require source and cutoff world-time fields; document the lexical sortable-clock requirement.
   - Include those invalidation targets in the correction artifact rather than emitting an empty list.
4. Fixed an integration defect in the isolated DAIL adapter: `GroundingReview` now preserves `actor_id` from its `PathCandidate`, which RANACE already reads to verify contract actor identity.
5. Added regression coverage for these cases.

## Verified result

- Workflow: [1111 SAVE Compiler Isolated Tests](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50737339161)
- Run ID: `50737503177`
- Tested commit: `52efec667ac76315722a476ef801b1cbbc21424c`
- Environment: Ubuntu 22.04, Python 3.12.16
- Compile: PASS
- Discovered suite: **45 tests, 45 PASS, 0 FAIL, 0 ERROR**
- Runtime: 0.004 seconds for test execution
- Artifact: `1111-runtime-integration-test-evidence`
- Artifact ID: `17409984364`
- Artifact SHA-256: `ec1bd240c6d31ca0625e5373d236c3afe62e5fcbe0588028dadcc03e73c51c42`

## Important boundaries / remaining work

- These are isolated mirror changes on LIHUO-LOCALITY-001. The canonical LIHUOAISYS source files have not been modified or merged.
- The current World Runtime is explicitly an in-memory prototype; a COMMITTED result is not proof of durable persistence.
- SAVE compilation still accepts caller-supplied `SourceEvidence`; there is not yet a verified adapter that extracts authoritative, route-scoped evidence from the World Runtime ledger. End-to-end SAVE/RESTORE against a durable event store remains unverified.
- `world_time` ordering currently relies on caller-supplied lexically sortable values. Empty values now HOLD, but a canonical timestamp/clock contract and format validation are still needed before mixed timestamp formats can be accepted safely.
- The separate pre-existing Fireseed Return Station workflow on 001 fails because its configured path `fireseed/return-home/station.test.mjs` is absent from that repository snapshot. This is independent of the 1111 suite; the 1111 suite and FULL CI passed on the same tested commit.

## Next engineering increment

Design and test a narrow, provenance-preserving adapter from World Runtime events to SAVE source evidence. Do not infer route, owner, world time, knowledge holder, or authorization when the ledger does not provide them. Missing fields must remain UNKNOWN/HOLD. After that, specify a durable storage boundary and recovery tests; do not label the in-memory prototype production-ready.
