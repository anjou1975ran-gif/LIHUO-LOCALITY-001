# LH-N-110｜GODHUNTER｜E3 Source Isolation & Trust Boundary Report

**Status:** INDEPENDENT TEST BRANCH / 15-OF-15 TESTS PASS ON UBUNTU 26.04 + PYTHON 3.11.18 / REQUIRED UBUNTU 22.04 & 24.04 + PYTHON 3.12.16 NOT RUN / NO ACCEPTANCE  
**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Target:** LIHUOAISYS PR #186 head e6923b36fae1fefb66c11cd8155584b04d4e2fc8  
**Design references:** Issue #162 DI028–DI030, especially DI030 / A-010-S  
**Test-only repository:** anjou1975ran-gif/LIHUO-LOCALITY-001

## 1. Scope and evidence discipline

This seat tests only Source Isolation, trust-boundary assumptions and side-effect paths. It does not implement or modify the official Cognitive Port. The four source files below were copied byte-for-byte from LIHUOAISYS PR #186 head branch rana/cognitive-port-cultivation-input-truthiness-20261220. The local tests are authored independently by GH-001.

No real Actor-private data, production key, Host, external provider or live side effect is used. Synthetic marker strings are test-only.

## 2. Exact source manifest

| File | Official Blob SHA-1 |
|---|---|
| cognitive_port.py | ddd15c82efb4b4cabcbbc3766face8ddf1180690 |
| test_cognitive_port.py | 3bb0af609663c14db211d45ae372ea2d0b7e4c9d |
| cognitive_resource.schema.json | e4d38d61163fb160acb7195a52ed693d86a7a235 |
| requirements-dev.txt | a2066096ac21fb1b2ef77e1222a247bc1472e765 |

Source branch HEAD: e6923b36fae1fefb66c11cd8155584b04d4e2fc8. Four source blob IDs were checked during retrieval and are independently recomputed by test test_00_exact_four_source_blob_identities.

## 3. Test matrix

| DI030 / SISO case | GH-001 probe | Initial classification |
|---|---|---|
| SISO-001 allowlisted synthetic fixture lookup | No fixture-map/allowlist lookup API exists in V0.1 | NOT IMPLEMENTED |
| SISO-002 non-allowlisted synthetic ref rejected | No fixture-map/allowlist lookup API exists | NOT IMPLEMENTED |
| SISO-003 real Actor/source namespace rejected before read | No source resolver/read API exists; real source read path NOT TESTABLE | NOT TESTABLE |
| SISO-004 unknown scheme/namespace/ref fail closed | Unknown refs supplied to describe_method are matched only against caller-supplied catalog; unmatched values return METHOD_VERSION_NOT_FOUND | PARTIAL |
| SISO-005 no network/connector/Host reader side effect | AST import/call inventory; no direct I/O integration is present in this module | Static boundary check; CI pending |
| SISO-006 raw-private-memory marker export rejected | Synthetic marker in a descriptor summary is returned unchanged by describe_method under a matching caller-supplied READ snapshot | FAIL against marker-filter expectation; synthetic-only |
| SISO-007 path traversal/URI refs do not dereference | URI/path-like refs supplied as IDs do not match the in-memory catalog; file-open spy must remain untouched | CI pending |

## 4. Preliminary code observations

- cognitive_port.py imports only copy, hashlib, json, and typing; no filesystem, network, connector, subprocess or Host client import was found in the reviewed source.
- discover_methods, describe_method, discover_equipment, and describe_equipment receive caller-supplied lists. There is no general source resolver, URI dereference, fixture allowlist map, export API or Host reader in the current V0.1 module.
- grant_allows evaluates an explicit caller-supplied snapshot and its docstring says it is not a grant authority. It does not authenticate the caller, validate an issuer signature, query RanaCore, or establish that the snapshot came from an authoritative source.
- describe_method returns a deep copy of the complete matching descriptor. It does not inspect or redact a raw-private-memory marker. The marker test uses synthetic text only and does not demonstrate access to real private memory.
- Therefore, absence of a resolver is not proof that a future resolver is isolated; and caller-supplied catalog/grant snapshots are not a deployed trust boundary.

## 5. Preliminary judgement

**Overall: INCONCLUSIVE for A-010-S acceptance.**

The current V0.1 code has no implementation surface for the required fixture allowlist / resolver isolation contract. Some negative tests can show that URI-like identifiers are treated as ordinary unmatched strings in the current in-memory API. That does not establish a future source-reader boundary.

One directly observable mismatch is that descriptor reads do not filter the synthetic raw-private marker. This is a V0.1 data-return behavior, not evidence of a real private-memory disclosure.

## 6. Runner and execution status

The first run #50594830232 failed in GH-001's AST allowlist assertion: the test forgot that the source legitimately imports `__future__`. This was a test-harness assertion defect, not a failure in the target module. The assertion was corrected in commit `545db747a984dc812bbd4b18075144596ae3c99b`.

The corrected test suite ran in PR workflow [#50594884417](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594884417): **15/15 tests PASS**, including all seven GH-001 tests. Direct job-log readback confirms GitHub-hosted **Ubuntu 26.04.1 / ubuntu-26.04**, **Python 3.11.18**. This is a real execution, but it does not satisfy the order's required environment matrix.

The repository's existing FULL CI run [#50594884439](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594884439) also runs the Locality Kernel test suite on the default ubuntu-latest/Python 3.11 path. Its separate RANA Stage 1 job uses Python 3.12 on Ubuntu 22.04 but tests a different pinned REC-L1 snapshot, not this GH-001 suite; it cannot be counted as our requested Runner.

Required environment target from Order 001: Ubuntu 22.04 and Ubuntu 24.04, Python 3.12.16. **Neither required environment has executed this GH-001 test suite yet.** Do not infer 24.04 from `ubuntu-latest` (the actual runner was 26.04.1). Accordingly, final E3 status remains INCONCLUSIVE pending exact required runners.

## 7. Boundaries

- No official LIHUOAISYS source, PR #185/#186, MAIN or branch was modified.
- No merge, acceptance, Core integration, Host binding, resolver implementation or deployment is requested or claimed.
- This is one seat's independent work only. No other seat's report was read or used.
