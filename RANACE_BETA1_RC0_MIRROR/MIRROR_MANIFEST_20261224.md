# RANACE BETA-1 RC0 Experiment Mirror Manifest

- Source repository: `anjou1975ran-gif/LIHUOAISYS`
- Source branch: `ranace/beta1-rc0-contract-integration-20261224`
- Destination repository: `anjou1975ran-gif/LIHUO-LOCALITY-001`
- Destination branch: `ranace/beta1-rc0-experiment-mirror-20261224`
- Purpose: isolated experiment only; after validation, reconcile and return accepted changes to the private source repository.
- No MAIN branch modified.
- No production Host, live grant, or external dispatch.
- User explicitly authorized this mirror for experimentation on 2026-12-24.

All nine source files below were fetched from the private source branch and independently read back from this mirror branch. Git blob SHA equality was verified for every file.

| Source file | Mirrored file | Git blob SHA |
|---|---|---|
| RC0-CANDIDATE/beta1_contracts.py | RANACE_BETA1_RC0_MIRROR/beta1_contracts.py | febe88072e01ec3cbfd0efb094c8875acd5f6439 |
| RC0-CANDIDATE/test_beta1_contracts.py | RANACE_BETA1_RC0_MIRROR/test_beta1_contracts.py | b47195bc9d8d03afecaccb072251e5f7c2ba8848 |
| runtime/ranace_runtime.py | runtime/ranace_runtime.py | 02dc6b0f2697f40dea10a49ce976d62c51f2ed08 |
| runtime/test_ranace_runtime.py | runtime/test_ranace_runtime.py | b2d199494ffe0f7234226ca12d5798300eb7e440 |
| runtime/test_beta1_integration.py | runtime/test_beta1_integration.py | f8a0fb9edbc41bb556dac080c6acbdc195f2a72f |
| runtime/ranace_cli.py | runtime/ranace_cli.py | 836c9dde4c115ff7a26cc86072aaaad5c4de39d0 |
| runtime/test_cli.py | runtime/test_cli.py | 44884fcbecd862c5a7361923d634bf161bccd8fd |
| runtime/build_package.py | runtime/build_package.py | 900c6b51114d9ca0c53ec1e324850391b4806c3f |
| runtime/README.md | runtime/README.md | 3769241ce587e2e0c2e172bbd1f60599bb35913d |

The experiment workflow verifies these exact blob IDs before compile and test. The mirror copy is not a new source of truth; LIHUOAISYS remains canonical. Record run IDs, artifacts and findings in the private project task chain when complete.


Correction: beta contract test source was fixed to import `copy`; its canonical and mirrored blob is now `9f0e4cd3b1a0b844e9de1008949443401d0fed9e`. Workflow pin updated accordingly. Earlier CI failures are retained as evidence.


## EQ-26 R0/R1 COPY correction — 2026-12-24

The canonical BETA-1 candidate adds `classify_operational_copy`: equal operational work-state projections are classified `COPY_OPERATIONAL` without requiring a causal parent/event chain. Full checkpoint hashes and metadata differences remain preserved; this does not assert SUCCESSION or FORK. The cross-layer regression includes the EQ-26 SAVE/Work Index case where only advisory `next` prose differs.

Updated pinned blobs:
- `beta1_contracts.py`: `bc6fc2993b74ae206f7bf54831294c5a6b36de2b`
- `test_beta1_contracts.py`: `892d73b6f84ea07cc66ac211c04ce7780b5f21c1`
- `runtime/test_beta1_integration.py`: `f8a0fb9edbc41bb556dac080c6acbdc195f2a72f`

Strict projection follow-up: `beta1_contracts.py` now rejects unknown top-level payload keys, unknown task fields and non-string `next` metadata. This prevents unclassified authority/state fields from being ignored by COPY projection.


## EQ25-R1 equipment fixture vendoring

The following source files are copied byte-for-byte from the canonical BETA-1 candidate branch's `RC0-CANDIDATE/equipment_fixture/` directory. Their origin is the user-supplied EQ-11 package plus EQ25-R1 patch; the original archive remains immutable and separately preserved.

| Mirrored file | Git blob |
|---|---|
| `equipment_fixture/pilot.py` | `ff44d371f337542954528ab075f945536a9e58d6` |
| `equipment_fixture/chain.py` | `ed3a0656678e469e6070407fb9a130cf75119477` |
| `equipment_fixture/l9_receipt.py` | `06cd6ddca7b96ce1f061b559efe2692e93d475ee` |
| `equipment_fixture/lamp_receipt.py` | `fb243ced7829e0ae60fef5936a6962e5a0191941` |
| `equipment_fixture/trace_receipt.py` | `247064a956f1af424d73f7aa866b1d6c48e40c8c` |
| `equipment_fixture/radar_receipt.py` | `810d55594666e574fb0a94ff4be1d0386c2de157` |
| `equipment_fixture/equipment_cycle.py` | `a031c4a05bf7e5550cdb4c3c4e2d7f34fb395e70` |
| `equipment_fixture/README.md` | `ede8b14262553761a48c11b69c9ff3281c3c9da1` |
| `runtime/test_beta1_equipment_integration.py` | `e0067bf5566c986814c04f87b4f32e86539e7150` |

The new test binds L9/O9/Trace/Radar equipment-cycle output into BETA Receipt, Checkpoint and Work Index contracts, checks post-build mutation isolation, and verifies fail-closed tamper behavior. All modules remain TEST_FIXTURE_ONLY / REFERENCE_ONLY; no native connector or live effect is present.


## Deterministic RC0 package builder pins

- `README_BETA1.md`: `4f1f9a5f7b05853db255a2bcd85d33a134590fc0`
- `build_beta1_rc0.py`: `a84aa74b66de2c439982e3791389d17a555026a0`

The experiment workflow now builds a deterministic TEST_FIXTURE_ONLY RC0 ZIP, verifies its embedded manifest, performs a clean extraction, recompiles, reruns both test suites, and executes doctor/demo in the extracted package. The resulting package ZIP and clean-extract logs are attached to the workflow artifact. Package build success is not product acceptance or release.


## Per-seat manifest and portable SAVE contracts

| File | Git blob |
|---|---|
| `beta1_seat.py` | `0d51befb3b8b138eb78f1269eeabed9545333d2c` |
| `beta1_portable.py` | `9b0c44e6b6cc595642bd14793fb798d8715f1290` |
| `test_beta1_portable.py` | `66bf80b6350da64c87a8b0b7bc6e2a1fecf737f2` |
| `build_beta1_rc0.py` | `3c87efccfd172a9fec32fe29ed03375f2e3e2ef0` |
| `README_BETA1.md` | `11dff924d26def44a2d3e34dbfb063264b8d4997` |

The RC0 package version is advanced to `0.1.1-beta1-rc0-candidate`. Contract tests now include seat-manifest scope/authority checks and Portable SAVE export/import quarantine. The clean-extract workflow runs both contract test modules.

Portable SAVE follow-up: import now validates `exported_at` and optional source-manifest digest types even when the bundle digest is recomputed. Regression test covers rehashed invalid metadata.


## BETA-1 CLI source pins

| File | Git blob |
|---|---|
| `beta1_cli.py` | `78de8b3102c06fbb7bc4448b5d723bd147c5b50c` |
| `test_beta1_cli.py` | `124e0e26436c5f1331a9c04bc8b8c422002c9845` |
| `build_beta1_rc0.py` | `623cd0c6546d8872da35cde11fb2faf341dee999` |
| `README_BETA1.md` | `162497785ad80f45deec4635c22389950c4ebfbd` |

The package is now versioned `0.1.2-beta1-rc0-candidate`. CLI regression covers version, per-seat manifest creation/readback, portable SAVE export/readback, and wrong-seat rejection. The clean-extract workflow reruns the CLI tests as part of the full package suite.


## RC0 0.1.3 NODE-512 pilot profile pins

| File | Git blob |
|---|---|
| `build_beta1_rc0.py` | `b7066b8ca665d5ff2537b5399fbe8627866f42f0` |
| `beta1_cli.py` | `78de8b3102c06fbb7bc4448b5d723bd147c5b50c` |
| `README_BETA1.md` | `ee47947718f1badaf7c29552fd7772e7b2204a9f` |
| `test_beta1_cli.py` | `56ead4474fe33915b9a6113407f6b1326866da2c` |
| `profiles/NODE-512/seat_manifest.json` | `73c356039d99dad22900c2aa22e7df39484c154e` |
| `profiles/NODE-512/bootstrap_save.json` | `91edbab195918fa614b1dbd42ece54533ccf5ed6` |
| `profiles/NODE-512/README.md` | `505c7af9c09b592b8fcbe9a4fc7907ca8bedabea` |

The pilot profile is derived from the exact EQ15 SAVE state. Its task statuses are preserved verbatim (PAR-A1-001 OPEN; ALPHA11-GATE-A ACTIVE; BASE-ROLLOUT HOLD). The new Beta checkpoint envelope records the source timestamp as UNKNOWN. The profile carries no grant, no authenticated identity and no Host binding. The new test validates the bundled manifest and SAVE in the package.
