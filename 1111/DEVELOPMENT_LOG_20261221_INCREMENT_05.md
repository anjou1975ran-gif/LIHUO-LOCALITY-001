# 1111 Development Increment 05 — Durable World Runtime Commit Boundary

**Date:** 2026-12-21  
**Repository:** LIHUO-LOCALITY-001 / isolated 1111 mirror  
**Status:** Integrated prototype; not production deployment.

## Delivered

WorldRuntime now accepts an optional durable ledger store. When configured:

1. Startup initializes or verifies the world's immutable initial state.
2. Startup verifies the persisted hash chain and restores events, world version, transaction index, and idempotency index.
3. A transaction is validated and its complete event batch is constructed in memory but is not published.
4. SQLite atomically appends the batch and idempotency record.
5. Only after an APPENDED confirmation does WorldRuntime publish the events and update its in-memory indexes.

If append raises or the store returns HOLD/REJECTED, the in-memory projection remains unchanged. An idempotent response from another runtime instance triggers a verified refresh from durable storage.

## Failure and recovery tests

- Durable append success followed by restart restores world state and idempotency.
- Simulated disk failure before durable append leaves memory unchanged.
- Store rejection leaves memory unchanged.
- Ambiguous outcome: SQLite commits but acknowledgement is lost. The first runtime returns HOLD and does not publish memory; a new runtime restores the committed transaction and an identical retry is IDEMPOTENT_REPLAY, with no duplicate event.
- Two runtime instances opened at the same version: after one commits, the other submitting the same transaction receives IDEMPOTENT_REPLAY and refreshes its local state from the durable ledger.

## Verification

- Workflow: [1111 SAVE Compiler Isolated Tests](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50741830827)
- Run ID: `50741830827`
- Tested commit: `f0848dc6a6a7d57bfbad4849871010e25b0daaa6`
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compile: PASS
- Test suite: **66 PASS, 0 FAIL, 0 ERROR**
- Test runtime: 0.110 seconds
- Evidence artifact ID: `17413020351`
- Artifact SHA-256: `0858f2a0e4e6d716df2a2bb2eaa285dba5388d6d02b5b9983e430037147b684f`
- FULL CI on same commit: PASS — [run 50741830967](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50741830967)

## Remaining boundaries

- The integration is opt-in through the `ledger_store` constructor argument. Runtime instances created without it remain in-memory prototypes.
- SQLite is a single-host storage mechanism. Multi-host consensus, distributed leases, network partitions, and backup/restore policy are not implemented.
- The current storage schema stores event and idempotency records but does not yet define schema migration/versioning.
- Authority and precondition booleans are still supplied to WorldTransaction by upstream code; this increment does not independently verify their provenance.
- No canonical LIHUOAISYS production merge or deployment has occurred.

## Next increment

Add explicit storage schema versioning and migration policy; validate the durable idempotency index as part of ledger verification; define recovery/backup behavior; and test process termination at transaction boundaries. Then run a longer randomized fault-injection suite. Keep production status withheld until the operational boundary is independently reviewed.
