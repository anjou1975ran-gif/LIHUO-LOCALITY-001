# Third-party PyMerkle differential test fixture

**Purpose:** isolated execution of the RFC 9162 / PyMerkle 7.0.0 differential harness.
**Status:** test-only mirror; not a product dependency or production endorsement.

## Provenance

These files are temporary public mirrors from the private LIHUOAISYS research workspace, copied with repository owner's explicit permission on 2026-12-20.

| Mirrored file | Original repository path | Original Git blob |
|---|---|---|
| `rfc9162_merkle_reference.py` | `LIHUOAISYS/1111/似伊的小酒吧/內部工作區/PCT_RFC9162_MERKLE_PROOFS_V0.1.py` | `873d03674123e09aec04ffe5014d52b5703bb096` |
| `test_pymerkle_differential.py` | `LIHUOAISYS/1111/似伊的小酒吧/內部工作區/PCT_PYMERKLE_THIRD_PARTY_DIFFERENTIAL_V0.1.py` | `d54187995729b3e5296044b73354d041e3756df1` |

The harness pins `pymerkle==7.0.0`. It uses PyMerkle private proof-layout helpers as a test adapter; this is version-coupled and must not be treated as a stable production API.

## Execution scope

- 40 tree roots
- 820 inclusion proof cases, cross-verified in both directions
- 780 consistency proof cases, cross-verified in both directions
- Tampered inclusion and consistency proof rejection

This fixture is intentionally isolated on branch `test/pymerkle-third-party-v0.1`. No product code, main branch, or production deployment is changed.

## Return plan

After test evidence is captured and reviewed, copy the final report and (if needed) corrected harness back to LIHUOAISYS, then remove this temporary public mirror in a separately reviewed cleanup step.



## Verified run

- Run: [50647328054](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50647328054) — SUCCESS.
- Run commit: `34b4a27a7b4f086248b0e7583f020f4879dc74d2`.
- Python 3.12.16; PyMerkle 7.0.0; cachetools 7.2.1.
- RFC reference suite: 22/22 PASS.
- Root comparison: 40/40 PASS.
- Inclusion cross-verification: 820/820 PASS.
- PyMerkle consistency proof to RFC verifier: 780/780 PASS.
- RFC proof to PyMerkle verifier: 419 layouts had enough proof material and passed; 361 layouts were incompatible at proof-node granularity and were not mislabeled as implementation failures.
- Tampered inclusion and consistency rejection: PASS.

This is a differential interoperability result, not a security audit or production approval. The mirrored files remain isolated on this test branch pending evidence return and a separate cleanup decision.



## V0.3 serialization and boundary run

- Run: [50649176634](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50649176634) — SUCCESS.
- Commit: `9467561fbaee4590abb3d5c44c13c4d7d0149666`.
- RFC reference suite: 23/23 PASS, including pinned seven-leaf SHA-256 fixture.
- PyMerkle differential suite: 8/8 PASS.
- Inclusion and Consistency JSON serialization/deserialization round-trips: PASS.
- Invalid hex, path length 129, unknown proof type, wrong proof subclass, and tampered metadata rejection: PASS.
- Existing differential coverage retained: 40 roots; 820 inclusion proofs; 780 PyMerkle consistency proofs accepted by RFC verifier; reverse format conversion 419 compatible / 361 incompatible layouts.

The seven-leaf digest values are project-pinned deterministic fixtures using the tree shape in RFC 9162 §2.1.5, not official digest vectors published by RFC 9162. This increment is not property-based fuzzing or a security audit.



## V0.4 property-based fuzz run

- Final run: [50649344430](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50649344430) — SUCCESS.
- Commit: `d23d4c9eeeee5cfd960ebbbacbb609b7debe2699`.
- Dependencies: `pymerkle==7.0.0`, `hypothesis==6.100.1`.
- RFC reference suite: 23/23 PASS.
- Differential / serialization / fuzz suite: 10/10 PASS.
- Hypothesis generated examples: 250 JSON-shaped deserializer payloads + 250 inclusion digest/index mutations; all passed with deterministic generation.
- Existing differential results retained: 40 roots, 820 inclusion cases, 780 PyMerkle consistency proofs accepted by RFC verifier, 419 reverse-compatible / 361 proof-layout-incompatible cases.
- An earlier run [50649335372](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50649335372) failed because the test source commit triggered before the workflow commit installed Hypothesis. The subsequent pinned-dependency run passed; the failure is retained as CI ordering evidence.

Scope remains limited: not complete fuzzing, not security audit, not production approval.



## V0.5 ConsistencyProof property mutation run

- Run: [50649651275](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50649651275) — SUCCESS.
- Commit: `d7435501385763c8a7bfdcfdc3c7ae9f09751d1d`.
- RFC reference suite: 23/23 PASS; PyMerkle differential/property suite: 12/12 PASS.
- Four deterministic Hypothesis classes: 250 deserializer payloads, 250 Inclusion digest/index mutations, 300 Consistency rule/subset/path mutations, 200 Consistency prior_size mutations (1,000 generated examples total).
- Existing root/inclusion/consistency differential results retained: 40 roots; 820 inclusion; 780 third-party consistency proofs accepted by RFC verifier; reverse conversion 419 compatible / 361 incompatible layouts.
- Earlier run [50649571327](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50649571327) hit Hypothesis filter-too-much health check due to an over-broad generated index range. Replaced with fixed valid fixture index; final run passes. Failure retained.

Fuzzing remains limited to a fixed 3→7 consistency fixture for the new ConsistencyProof mutations. Not a complete fuzzing campaign, security audit, or production approval.



## V0.6 Atheris coverage-guided fuzz run

- Workflow: [Run #50650791471](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50650791471) — both jobs SUCCESS.
- Commit: `9233cf1f8d125b0b3401392039c3e3617297d411`.
- Separate Atheris job: Python 3.11.18, Atheris 2.3.0, PyMerkle 7.0.0; 61 seconds, 25,092,787 inputs, 411,357 exec/s, libFuzzer cov=22 / ft=31, 100 new units, final corpus 9 inputs / 714 bytes, peak RSS 47 MB, zero observed crashes.
- Separate differential job remains Python 3.12.16: RFC 23/23 and PyMerkle suite 12/12 PASS.
- Artifact: [Atheris corpus and logs](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50650791471/artifacts/17375788895).
- Initial attempt [Run #50650683473](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50650683473) failed because Atheris 2.3.0 native code references Python 3.11 PRECALL opcode, removed in Python 3.12. Atheris was isolated in a Python 3.11 job; failure retained.
- Note: libFuzzer cov/ft counters are not source-code coverage percentages. This is a bounded deserializer campaign, not a full-package security audit or production approval.


## V0.7 verifier-boundary differential fuzz — initial candidate

- New target: \`fuzz/pymerkle_proof_verifier.py\`.
- Seed generation: all InclusionProof indexes for tree sizes 1..40 and all ConsistencyProof pairs for later sizes 2..40 (1,600 valid envelopes).
- Target: deserialize proof, invoke PyMerkle's public verifier with the proof's claimed parameters, and compare acceptance with the independent RFC 9162 reference verifier.
- Consistency adapter maps PyMerkle proof-node ranges into RFC SUBPROOF ranges; this adapter uses PyMerkle's private \`_consistency_path_layout\` helper and is version-coupled.
- Atheris runs in Python 3.11, separate from the Python 3.12 differential suite.
- Status at this commit: harness and workflow added; execution result pending. This is not a verified V0.7 result, complete audit, or production approval.


## V0.7 verifier negative-test expansion

### Verified on 2026-12-20

- Runner #50658310034, commit \`e569ce4ca896aa75acc9032fe67f9f9ff4f69478\`: all three jobs SUCCESS.
- RFC reference suite: 23 tests PASS.
- PyMerkle differential suite: 18 tests PASS.
- Multi-layout checks: Inclusion root tampering 820; Consistency checkpoint-root tampering 780 pairs (both roots tested); Inclusion metadata tampering 820; Consistency prior-size metadata tampering 780.
- Algorithm metadata tampering: Inclusion and Consistency explicit rejection tests PASS.
- Cross-implementation consistency: PyMerkle -> RFC 780/780; RFC -> PyMerkle 419 compatible layouts, 361 incompatible layouts (insufficient RFC proof granularity; intentionally not synthesized).
- Atheris verifier differential: 6,685,106 executions, 109,591 exec/s, 368 new units, peak RSS 51 MB; no disagreement/crash observed in this bounded run.
- Atheris deserializer: 18,770,336 executions, 307,710 exec/s, 92 new units, peak RSS 48 MB.

### Added, execution pending

- Commit \`0310482939cffd1acefd43af1343010644b70bbc\` adds 1,640 Inclusion rule/path tamper checks and 2,340 Consistency rule/subset/path tamper checks across the 1..40 multi-layout fixture set.
- These 3,980 negative checks have been committed and read back. A new GitHub Actions run has not yet been observed; do not report them as executed or PASS until a matching Runner completes.

- Follow-up commit \`f32c148a78d89fd219760f727fcd0f3ecfb92a12\` adds another 1,600 checks for Inclusion tree-size metadata (820) and Consistency later-size metadata (780). These and the preceding 3,980 rule/path/subset mutations remain pending Runner evidence.


## SQLite persistence boundary — algorithm continuity candidate

- PyMerkle 7.0.0 source review: \`SqliteTree\` creates a \`leaf(id, entry, hash)\` table; the schema does not persist the configured hash algorithm.
- Constructor accepts an \`algorithm\` argument on every reopen and validates contiguous leaf IDs, but does not compare the requested algorithm with a persisted database identity.
- Added tests in \`PyMerkleSQLitePersistenceTests\`:
  - same-algorithm reopen must preserve size, root, and stored entry;
  - different-algorithm reopen (SHA-256 database reopened as SHA-512) records whether the constructor silently accepts the configuration and returns a different interpreted root.
- Classification if reproduced: persistence/configuration-integrity defect or documented caller precondition gap; not by itself a proof-verification bypass or cryptographic collision.
- Test source commit: \`5b2d8fd84d76ffa8f12b0371010b44b93c2efcef\`.
- Runner evidence: pending.


### SQLite persistence test expansion — execution pending

- \`PyMerkleSQLitePersistenceTests\` added at commit \`5b2d8fd84d76ffa8f12b0371010b44b93c2efcef\`:
  - same-algorithm close/reopen preserves root, size and entry;
  - SHA-256 database reopened as SHA-512 is accepted and produces a different interpreted root (candidate configuration-integrity defect).
- Additional backend tests added at commit \`b3e87fd41e06f229bd1bcb2b1ff7bfa8278951fe\`:
  - failed bulk append rolls back the entire transaction;
  - append-only triggers reject UPDATE and DELETE;
  - 64 concurrent appends through 8 worker threads preserve contiguous order and RFC root.
- Runner for these tests has not yet been observed. Source commits and workflow trigger commit \`75c87841afabf7b0e53200cee6e74a9d32726471\` are recorded; do not claim execution or PASS until a matching run and logs are retrieved.


### Runner retry and source-level confirmation

- The first workflow trigger for the SQLite suite (run \`50663836338\`) was cancelled before jobs were exposed; it provides no test result.
- Reviewed pinned PyMerkle v7.0.0 source at \`pymerkle/backends/sqlite.py\`: SQLite schema stores \`id\`, \`entry\`, \`hash\`, but no algorithm identity; constructor accepts the caller-supplied algorithm on each reopen. The backend explicitly documents shared-thread use guarded by its synchronized tree lock.
- Source also confirms \`append_entries\` wraps the complete batch in a SQLite transaction, and rejects non-bytes entries during chunk hashing; the rollback test exercises this documented atomicity contract.
- Re-triggering the isolated test workflow from this README change. No result is assumed until logs are inspected.


- Harness self-review correction: concurrent append test no longer assumes thread submission order equals SQLite commit order. It now verifies all 64 unique entries are present, reads the actual persisted order, and compares the RFC 9162 root against that order. This prevents a valid scheduler interleaving from becoming a false failure.


- Added SQLite cache lifecycle test \`test_28\`: warm a 256-leaf cached subroot, verify cache hit, append leaf 257, compare root with independent RFC 9162 reference, clear cache, and verify the root remains identical.
- Source commit: \`eeebf93524877aeece5a74341ac00be5492343f6\`.
- The SQLite suite still requires a successful Actions run and inspected logs; source presence is not execution evidence.
