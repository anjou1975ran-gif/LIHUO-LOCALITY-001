# REC-L1 Stage 1｜E1 Exact Source Lock & Test Inventory V0.2

- Date: 2026-12-19
- Stage 0 frozen root: `b7a895d36dac32ec1a97b3d7fb79e91b2c5d3106`
- Source branch: `rana/a-nh-clean-stage1-rec-l1-20261219`
- Branch HEAD before this lock commit: `61669fb79cb1ab57959d1d65576f1accc506f667`
- Evidence class: E1 source identity and test inventory only.
- E2 runtime execution: first exact-source run completed with 209 tests; failures were identified and test-fixture corrections are now reflected in this lock. A clean rerun is pending.
- E3 independent acceptance: NOT RUN.

## 1. Exact source and test blobs

The three implementation modules are unchanged from V0.1. Two test modules were corrected following the first Python 3.12 execution to make their fixtures consistent with the intended schema and type contracts.

| File | Git blob SHA-1 | Bytes |
|---|---|---:|
| `rec_l1.py` | `81da48c2e4857f5285db0d926ba8034f29621579` | 19,688 |
| `rec_semantic.py` | `738964a27ca3cfc4ac1d5a4eecb14b4babaae56e` | 25,743 |
| `rec_journal.py` | `d8ea26855833191263679b8ef332580f379bf4a9` | 40,418 |
| `test_rec_l1.py` | `a4b7da87ecc828844d4da04ade00cad9fc5e63d5` | updated |
| `test_rec_journal.py` | `06b51b6a846a8b0ddaa6e01b36b9bda8d986d319` | updated |

These are Git blob IDs, not SHA-256 digests. The public test workflow checks each expected blob ID against the checked-out commit before compilation.

## 2. Test method inventory

| Test module | Authored test methods |
|---|---:|
| `test_rec_l1.py` | 83 |
| `test_rec_journal.py` | 126 |
| **Total** | **209** |

This is a count of authored methods, not discovered tests, executed tests, or passed tests.

## 3. First E2 observation and fixture corrections

The first public GitHub-hosted execution established:
- Ubuntu 22.04 Runner allocated.
- Python 3.12.16 started.
- All five V0.1 source blobs matched.
- Compilation passed.
- 209 tests were discovered and executed.
- Initial result: 16 failures and 5 errors.

Corrections in V0.2:
- Journal tamper tests now restore the canonical update-protection trigger after controlled test-only data mutation, so read-time corruption checks run against a schema-valid Journal.
- Audit sink fixtures now provide the required `detail_json` column and use explicit insert columns.
- Concurrent initialization fixture now matches the declared audit sink schema.
- Bounded JSON tests use exact built-in list values, preserving the implementation's deliberate rejection of container subclasses while testing node-budget short-circuiting.
- Bundle-size test payloads use JSON-escaped control characters to exercise encoded-byte limits independently of the aggregate UTF-8 string preflight.

No implementation module was changed in these fixture corrections.

## 4. Reproducible commands

Run from `理火工程部/RANA/A-NH-CLEAN` using Python 3.12:

```bash
python --version
python -m py_compile rec_l1.py rec_semantic.py rec_journal.py test_rec_l1.py test_rec_journal.py
python -m unittest -v test_rec_l1.py test_rec_journal.py
```

Record actual `git rev-parse HEAD`, all five blob IDs, stdout/stderr, exit code, OS/runtime version, and exact test summary.

## 5. Evidence and scope

- E0 static review: available through Static Audit 039.
- E1 source lock and inventory: V0.2.
- E2 compile + test execution: clean rerun pending; first execution evidence retained separately.
- E3 independent review/replay: NOT RUN.
- Stage 1: AUTHORIZED / IN PROGRESS; acceptance PENDING.
- Stage 2–5: NOT AUTHORIZED.
- No Host, Provider, production key, self-hosted Runner, or live effect is introduced.
- MAIN, Stage 0 frozen root, and AB-002 Frozen HEAD remain unchanged.

No Stage 1 exit or test pass is claimed by this inventory.
