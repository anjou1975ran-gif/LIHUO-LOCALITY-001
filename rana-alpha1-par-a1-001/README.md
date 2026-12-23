# RANACE ALPHA-1 minimal runtime skeleton

Version: `0.1.2-alpha1-candidate`  
Mode: `TEST_FIXTURE_ONLY`  
Dependencies: Python standard library only.  
Minimum Python: 3.12.

This is the first executable generic local runtime skeleton. It is not a live Host integration or production package.

## Included

- Actor-scoped profile (fixture identity only)
- Tri-state grant provider seam (`ALLOW` / `DENY` / `UNKNOWN`)
- Immutable seven-operation local capability registry
- Bounded `TaskEnvelope` proposal validation and one-step-per-invocation workflow progression
- Durable task STOP, with cross-process SQLite gate serialization against synchronous dispatch
- SQLite inventory and bounded File Workspace adapters
- Fixed Python statistics/scale functions; no arbitrary code execution
- SQLite append-only event ledger with hash-chain verification
- Admission-before-dispatch, request-ID conflict detection, UNKNOWN on admitted/incomplete, and no redispatch
- Independent adapter readback and evidence report
- `doctor`, `capabilities` and synthetic `demo` CLI commands
- Deterministic ZIP package builder and embedded SHA-256 manifest

## Explicitly absent

- Live Host identity or production grant issuer
- Network, GitHub, Web, API or MCP adapters
- Shell, arbitrary Python, dynamic imports or dynamic tool registration
- Background scheduler, daemon, cross-seat service or live multi-Actor handoff
- Live Host identity, production grants, and cross-seat arbitration

## Run

```bash
python -m unittest -v
python ranace_cli.py --root ./ranace-fixture doctor
python ranace_cli.py capabilities
python ranace_cli.py --root ./ranace-fixture demo
python build_package.py
```

All test data is synthetic. Do not reuse fixture grants or fixture Host binding as production credentials.


CI: `.github/workflows/ranace-alpha1-fixture-ci.yml` validates this fixture on Python 3.12 and 3.13, including cross-process STOP and ledger integrity tests.

## PAR-A1-001 candidate hardening (NOT DISTRIBUTED)

- Task-bound requests now require an existing TaskEnvelope and must match an exact proposed step and confirmed preceding steps. Missing Task requests are rejected before any admission or effect.
- Synthetic one-off primitives require an explicit `FIXTURE_DIRECT` execution_mode and an explicitly enabled fixture coordinator; generic coordinators deny direct primitives by default.
- A `FIXTURE_DIRECT` request cannot impersonate an existing Task. Explicit synthetic fixture direct is not an actor identity, production grant, or authorization to act on real-world services.
- The original 0.1.1-alpha1 is frozen. This 0.1.2-alpha1-candidate is solely a regression candidate pending independent external 001 replay and authority review.
