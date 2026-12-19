# RANA Stage 1 REC-L1 — Public Runner Test Fixture

This branch is a bounded public test mirror for obtaining GitHub-hosted runner evidence for the authorized RANA V2.0 CLEAN START Stage 1 REC-L1 test suite.

## Provenance

- Source repository: `anjou1975ran-gif/LIHUOAISYS` (private engineering source)
- Source branch: `rana/a-nh-clean-stage1-rec-l1-20261219`
- Source branch HEAD at mirror preparation: `61669fb79cb1ab57959d1d65576f1accc506f667`
- Stage 1 E1 source-lock inventory: `REC_L1_STAGE1_E1_SOURCE_LOCK_AND_TEST_INVENTORY_V0.2_20261219.md`
- Runtime: GitHub-hosted `ubuntu-22.04`, Python `3.12`
- Scope: exact-source compile and unit-test execution only; no Host, Provider, secrets, live effects, or Stage 2+ integration.

## Exact source blobs

| File | Expected Git blob SHA-1 |
|---|---|
| `rec_l1.py` | `81da48c2e4857f5285db0d926ba8034f29621579` |
| `rec_semantic.py` | `738964a27ca3cfc4ac1d5a4eecb14b4babaae56e` |
| `rec_journal.py` | `d8ea26855833191263679b8ef332580f379bf4a9` |
| `test_rec_l1.py` | `a4b7da87ecc828844d4da04ade00cad9fc5e63d5` |
| `test_rec_journal.py` | `06b51b6a846a8b0ddaa6e01b36b9bda8d986d319` |

The workflow verifies these exact Git blob identities before compilation. Any source change requires a new source lock and a new expected-blob set.

## Test inventory

- `test_rec_l1.py`: 83 authored `test_*` methods.
- `test_rec_journal.py`: 126 authored `test_*` methods.
- Total: 209 authored methods. This is not a pass count; actual discovery and execution totals come only from the workflow log.

## Commands

```bash
python --version
python -m py_compile rana_stage1/rec_l1.py rana_stage1/rec_semantic.py rana_stage1/rec_journal.py rana_stage1/test_rec_l1.py rana_stage1/test_rec_journal.py
python -m unittest -v rana_stage1/test_rec_l1.py rana_stage1/test_rec_journal.py
```

V0.2 corrects test fixtures after the first E2 run. It does not change the three implementation modules. This mirror is not a release, does not replace the private engineering source, and does not establish Stage 1 acceptance by itself.
