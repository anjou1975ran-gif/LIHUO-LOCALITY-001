# GH001_REPAIR_CONTRACT_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Task:** Independent Security Boundary & Test Oracle Audit  
**Baseline:** LIHUOAISYS Issue #161｜Repair Contract V0.1 comment 7882887132; Chief technical pre-review comments 7882932884 / 7882938664  
**Test repository:** anjou1975ran-gif/LIHUO-LOCALITY-001  
**Branch:** gh001/repair-contract-oracle-review-20261220  
**Status:** SOURCE-LEVEL PROBES EXECUTED / DUAL RUNNER PASS / NO ACCEPTANCE

---

## 1. Executive conclusion

**Seat conclusion: PARTIALLY VERIFIED; Repair Contract V0.1 is not yet machine-acceptance complete.**

The required independent test execution completed on Ubuntu 22.04.5 and 24.04.5, both with CPython 3.12.16. Each runner verified eight official Git blobs (four for PR #185 and four for PR #186) before and after testing, compiled both snapshots and the GH-001 probe, ran the official V0.1 suite against both snapshots, and ran nine GH-001 oracle probes.

Principal findings:

1. **F01 reproduced:** validation observes a nested value, then serializer/hash can observe a changed value through a shared nested reference.
2. **F02 reproduced:** compute_integrity_ref() makes a top-level shallow copy before the depth/node/string validator runs.
3. **G6 diagnostic amplification confirmed:** unknown-field handling constructs a set, sorts all unknown keys, and joins the complete diagnostic before raising.
4. **G7 boundary confirmed:** a caller-created GrantSnapshot can satisfy the local evaluator; the module explicitly says this evaluator is not a grant authority. A caller-supplied sharing_authorized=True can likewise satisfy the prototype cultivation transition. These results must never be treated as authenticated authority.
5. **PR #186 truthiness correction confirmed for the two targeted cases:** hostile __bool__ behavior reproduced on PR #185 and did not execute on PR #186. This is narrow regression evidence, not a universal special-method safety proof.
6. **Ingress/parser/profile guarantees are absent or incomplete:** there is no immutable JSON-bytes ingress, upstream body cap, raw JSON parser, parser allocation bound, canonical output cap, formal canonical profile ID/version envelope, or profile migration implementation in the tested source.

The tests passing means the probes reproduced the expected observations. It does not mean the observed security properties passed.

## 2. Frozen Source manifest and evidence

### 2.1 Official source snapshots

The two exact source heads are distinct and were both included in this audit.

| Snapshot | Official PR head commit | cognitive_port.py |
|---|---|---|
| PR #185 | ff71fa29809a0f67c8cbbf5ab56d7e4ee1b310f4 | 948d2c1d7aa6acf74bd587593e6171fc5ae81549 |
| PR #186 | e6923b36fae1fefb66c11cd8155584b04d4e2fc8 | ddd15c82efb4b4cabcbbc3766face8ddf1180690 |

The exact four-blob manifests are:

| File | PR #185 Blob | PR #186 Blob |
|---|---|---|
| cognitive_port.py | 948d2c1d7aa6acf74bd587593e6171fc5ae81549 | ddd15c82efb4b4cabcbbc3766face8ddf1180690 |
| test_cognitive_port.py | c5e491b9ca0f6d664e9c5c66606ed6c305d6e773 | 3bb0af609663c14db211d45ae372ea2d0b7e4c9d |
| cognitive_resource.schema.json | e4d38d61163fb160acb7195a52ed693d86a7a235 | e4d38d61163fb160acb7195a52ed693d86a7a235 |
| requirements-dev.txt | a2066096ac21fb1b2ef77e1222a247bc1472e765 | a2066096ac21fb1b2ef77e1222a247bc1472e765 |

The eight exact source files were retrieved from the named official PR heads and mirrored byte-for-byte into this independent test branch. CI calculated Git Blob SHA-1 over the mirrored bytes; all eight matched the manifest before and after the test run. The official LIHUOAISYS repository and PR #185/#186 were not written to.

### 2.2 Dual Runner evidence

**Workflow Run:** [#50599809142](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50599809142)

| Environment | Official PR #185 suite | Official PR #186 suite | GH-001 probes | Compile | Eight Blob pre/post |
|---|---:|---:|---:|---|---|
| Ubuntu 22.04.5 / Python 3.12.16 | 78/78 PASS | 78/78 PASS | 9/9 PASS | PASS | PASS |
| Ubuntu 24.04.5 / Python 3.12.16 | 78/78 PASS | 78/78 PASS | 9/9 PASS | PASS | PASS |

Each runner executed 165 test cases as counted by the three suites (78 + 78 + 9). The nine GH-001 unittest methods iterate over both frozen snapshots where applicable. A passing GH-001 probe records the expected reproduction or boundary observation; it is not a security-property PASS.

- Ubuntu 22.04 Job: 156131924244; Artifact: [17355356894](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50599809142/artifacts/17355356894).
- Ubuntu 24.04 Job: 156131924058; Artifact: [17355351914](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50599809142/artifacts/17355351914).

The first CI attempt to fetch official upstream PR refs directly from an unauthenticated runner failed with “could not read Username”. That attempt did not execute the tests and is retained as setup failure history. The workflow was corrected to use exact-byte mirrors retrieved through the authorized GitHub source-read connection, then verify official blob identities in each runner. The successful run above is the evidence used for the results.

## 3. G1–G7 seat assessment

| Guarantee | Seat assessment | Basis and boundary |
|---|---|---|
| G1｜Ingress Identity & Capture | **PARTIAL** | Tested API accepts an exact Python dict, not exact immutable JSON bytes. No upstream request/body capture or ingress byte cap exists in this source. Type rejection of non-dict input is source-testable; upstream capture is HOST-DEPENDENT and NOT TESTABLE in this CHAT/SOURCE-only run. |
| G2｜Parse Bounds | **PARTIAL** | Object-tree walker enforces depth 64, node 100,000 and aggregate string code points 1,000,000. No raw JSON parser, raw token byte budget, parser allocation bound, numeric digit/exponent budget or parser-level duplicate-key gate is present. |
| G3｜Canonical Output Bounds | **PARTIAL** | json.dumps(... sort_keys=True ...) is used, but the full serialized string and UTF-8 bytes are materialized before hashing. No MAX_CANONICAL_BYTES, pre-sort key-materialization budget, or sort work bound is present. |
| G4｜Canonicalization Semantics | **CONTRACT AMBIGUOUS / PARTIAL** | Implementation has a Python json.dumps behavior, not an identified cross-runtime profile. The contract says not to assume it is RFC 8785/JCS, but the JCS-vs-LIHUO profile decision, number domain, Unicode ordering/validity, negative-zero behavior and golden vectors remain open. |
| G5｜Object Adapter Semantics | **CONTRACT VIOLATED** | compute_integrity_ref() makes a shallow top-level copy; nested dict/list objects remain shared. There is no bounded detached snapshot or atomic source snapshot. F01 and F02 were reproduced. |
| G6｜Bounded Diagnostics & Work | **PARTIAL / DESIGN GAP** | _required_fields() creates an unexpected-key set; _unknown_fields_code() sorts and joins all exact-string unknown keys. No field-count, key-byte, diagnostic-item, diagnostic-byte or function-level CPU budget bounds this path. |
| G7｜Digest / Trust Separation | **PARTIAL** | Source comments correctly state that a digest does not authenticate author/provenance/authority, and grant_allows() says it is not a grant authority. But caller-supplied grant snapshots and sharing_authorized flags are accepted by the prototype. No authenticated Core/Host grant issuer or real authority path is exercised. |

## 4. Direct findings and reproducible counterexamples

### GH-RC-F01｜Validation and digest do not necessarily consume the same nested state

**Classification:** REPRODUCED / SOURCE-ONLY / CONTRACT VIOLATED for the tested mutable-object path.

**Setup**
- Input: {"nested": {"value": "validated-value"}}.
- Instrument _validate_canonical_json_tree() to record the nested value it validates.
- Interpose at the json.dumps() boundary and mutate the original nested dictionary to "mutated-after-validation".

**Observation**
- Validation saw validated-value.
- The shallow top-level canonical copy retained the same nested dictionary reference.
- Serialization and SHA-256 then consumed the changed value.
- The resulting digest matched the mutated serialized bytes, not the value observed by validation.

**Oracle:** exact immutable/canonical representation validated must be the exact bytes hashed. This oracle fails on both PR #185 and PR #186.

**Limits:** deterministic in-process interleaving. It proves the mutable-object API permits a validation/hash state split under this controlled schedule. It does not by itself prove remote reachability or a production concurrent exploit.

### GH-RC-F02｜Top-level copy precedes the resource validator

**Classification:** REPRODUCED / SOURCE-ONLY / CONTRACT VIOLATED for the budget-before-allocation invariant.

**Setup**
- Input: a prebuilt exact dict with 8,000 members.
- Instrument _validate_canonical_json_tree() to record the object identity and member count it receives; collect tracemalloc as supporting evidence.

**Observation**
- Validator receives a different top-level dict object from the caller's descriptor.
- The full top-level comprehension has therefore already materialized the shallow copy before depth/node/string budgets begin.
- The 8,000-member copy exists at the first validator event.

**Oracle:** any budget intended to limit top-level copy allocation must be checked before that copy, or the API must change its ownership/ingress contract.

**Limits:** fixture was already allocated by the caller before the function began. This test does not measure upstream input construction or claim a production DoS. Object identity and source operation order are the primary evidence; tracemalloc is supporting measurement only.

### GH-RC-G6｜Unknown-field diagnostics have unbounded-in-proportion sorting/joining

**Classification:** CONFIRMED source observation / REPRODUCED test instrumentation / DESIGN GAP.

**Setup**
- Call _required_fields() with one required key and 2,500 exact-string unexpected keys.
- Instrument builtins.sorted to record the collection size.

**Observation**
- value.keys() - required materializes an unexpected-key set.
- _unknown_fields_code() sorts all 2,500 keys.
- It joins the full list into the exception message before raising.
- No G6 diagnostic budget is checked before these operations.

**Oracle:** function must reject or summarize within a bounded item/key/output budget before full sorting and joining. A final truncated string would not prove bounded intermediate work.

**Limits:** source-level function test. Caller already constructed the dict. Remote reachability and service-level CPU/memory exhaustion remain UNKNOWN.

### GH-RC-G7A｜Caller-supplied GrantSnapshot can satisfy the local evaluator

**Classification:** CONFIRMED / SOURCE-ONLY / NOT AUTHENTICATED AUTHORITY.

A fabricated exact dict containing the required actor, resource, action, domain, scope, destination, expiry and revoked fields returns True from grant_allows() when all caller-supplied values match the requested context.

This is consistent with the module docstring and function docstring: the module does not issue grants or authenticate Actors; the evaluator evaluates an explicit snapshot and is **not a grant authority**.

**Oracle:** a test using a caller-supplied GrantSnapshot can prove only local predicate behavior. It cannot prove issuer authenticity, grant provenance, current Core state, revocation propagation, or actual authority.

### GH-RC-G7B｜Caller-supplied sharing flag can satisfy prototype transition

**Classification:** CONFIRMED / SOURCE-ONLY / NOT AUTHENTICATED AUTHORITY.

transition_cultivation() returns SHAREABLE_WITH_AUTHORIZATION when supplied with sharing_authorized=True, non-empty evidence references and a reviewer reference. The function docstring explicitly calls the flag a caller-supplied prototype flag, not a trusted grant.

This is not evidence of a real authorization bypass in a deployed system; it is evidence that the prototype function must not be used as an authority decision point.

### GH-RC-13｜Truthiness-before-type-validation comparison

**Classification:** PR #185 REPRODUCED; PR #186 VERIFIED FIX FOR THE TWO TESTED CASES.

Two adversarial objects were used:
- ExplosiveList.__bool__() raises if called.
- ExplosiveReviewer.__bool__() raises if called.

On PR #185, evidence_refs or [] calls the list subclass's __bool__ before _string_list() rejects its type. With an exact evidence list and hostile reviewer object, not reviewer_ref calls the reviewer's __bool__ before _text() rejects it.

On PR #186:
- None is distinguished explicitly; non-None evidence is passed directly to _string_list().
- reviewer_ref is None replaces truthiness evaluation; _text() performs the type check.
- Both hostile objects are rejected with PortError and neither __bool__ executes.

**Limits:** proves only these two code paths and these two special-method entry points. It does not prove all methods, future call paths or transitive dependencies are free of caller-controlled behavior.

## 5. Source Isolation and HOST / SOURCE / CHAT evidence boundary

### 5.1 What this run establishes

- Both exact source snapshots were mirrored into the independent test repository.
- Eight Git Blob SHA-1 identities were checked before and after test execution on both runners.
- Source module import roots are limited to __future__, copy, hashlib, json, and typing.
- Static import scan found no direct socket, subprocess, requests, urllib, http, or ftplib imports.
- Module docstring states that it does not authenticate Actors, issue grants, access private memories, invoke methods/equipment, or perform network/Host side effects.
- No Core Integration, Host Binding, live Host or third-party system was invoked.

### 5.2 What this run does not establish

- Static import scanning is not proof against transitive import behavior, dynamic loading, future source changes, or malicious runtime bindings.
- A source module's absence of direct network imports is not a Host sandbox certification.
- A caller-supplied fixture is not a real Actor, authenticated Grant, authoritative revocation record or private source.
- Runner Python process does not prove any production Host or IPC ingress behavior.
- tracemalloc is not a complete RSS, native allocator, kernel or deployment memory bound.
- Two Ubuntu runner passes are execution evidence, not product security acceptance.

### 5.3 Evidence levels

| Claim | Evidence class | Result |
|---|---|---|
| Frozen blob identity | L0 direct runner output | VERIFIED |
| Official regression suites | L1 executed tests | VERIFIED as test execution only |
| GH-001 oracle probes | L1 executed deterministic source probes | VERIFIED as reproduction/observation only |
| F01/F02/G6 security interpretation | L2 inference from source + tests | Supported within stated limits |
| Production exploitability / Host isolation | L3 / HOST-DEPENDENT | UNKNOWN / NOT TESTABLE |

## 6. RC-01–RC-15 oracle audit

The classification below concerns the current PR #185/#186 source and required evidence layer, not a claim that the future Repair Contract has already been implemented.

| RC | Current source status | Required oracle / what must be observed | Evidence layer |
|---|---|---|---|
| RC-01 exact input type / upstream cap | **NOT IMPLEMENTED** for immutable bytes ingress; dict-only API is source-observed | Exact type gate and upstream byte cap must be observed before decode/copy; capture both API-entry and upstream receipt points | SOURCE-TESTABLE for current type rejection; HOST-DEPENDENT for upstream capture |
| RC-02 mutable buffer capture | **NOT IMPLEMENTED** | Either reject mutable buffers before copying, or record bounded stable capture contract and deterministic mutation schedule | SOURCE-TESTABLE if adapter exists; otherwise NOT TESTABLE |
| RC-03 duplicate keys | **NOT IMPLEMENTED / NOT TESTABLE** | Feed raw JSON containing duplicate keys and observe rejection before object acceptance; a Python dict fixture cannot test this because duplicate keys may already be discarded | Requires raw parser; current source NOT TESTABLE |
| RC-04 token/depth/node/string/numeric limits | **PARTIAL** | Record each budget counter and exact check event before token/object expansion or numeric conversion; distinguish decoded chars from raw token bytes | SOURCE-TESTABLE for existing tree depth/node/string checks; parser/token/numeric portions NOT IMPLEMENTED |
| RC-05 parser allocation | **NOT TESTABLE** | Instrument parser allocation/tokenization and record peak memory, rejection point and parser version; hooks after pair allocation are not token-level early rejection | Parser implementation absent |
| RC-06 canonical output cap | **NOT IMPLEMENTED** | Writer must reject before appending the segment that exceeds the byte cap; show no complete oversized output buffer was created | SOURCE-TESTABLE once bounded writer exists |
| RC-07 key-order buffer | **NOT IMPLEMENTED** as a resource bound | Instrument member count, key materialization, sort-buffer size, comparisons/CPU and rejection before unbounded ordering work | SOURCE-TESTABLE once ordering budget exists |
| RC-08 numeric/Unicode vectors | **PARTIAL / NOT TESTABLE cross-runtime** | Golden vectors must include raw input, profile, canonical bytes and digest; run same vectors under independently implemented runtimes | Current Python behavior source-testable; cross-runtime claim NOT TESTABLE here |
| RC-09 post-validation mutation | **CONTRACT VIOLATED / REPRODUCED** | Record exact immutable canonical bytes validated and exact bytes passed to hash; compare identity and content, not only final digest stability | SOURCE-TESTABLE; F01 reproduced |
| RC-10 during-snapshot mutation | **CONTRACT VIOLATED / REPRODUCED** for mutable nested object API | Deterministically interleave a writer during capture; distinguish detached snapshot integrity from atomic source snapshot; test shared-lock and bypass-writer cases if lock semantics are selected | SOURCE-TESTABLE deterministic interleaving; real multi-process/Host semantics HOST-DEPENDENT |
| RC-11 pre-budget allocation | **CONTRACT VIOLATED / REPRODUCED** | Instrument copy/materialization event and prove budget decision occurs before it; tracemalloc/RSS only supplement operation-order evidence | SOURCE-TESTABLE; F02 reproduced |
| RC-12 diagnostic amplification | **DESIGN GAP / REPRODUCED** | Observe unknown-key set size, sort input size, diagnostic items/bytes, CPU and peak allocation; bounded accumulation must precede sort/join | SOURCE-TESTABLE; current full sort/join observed |
| RC-13 hostile special methods | **PARTIAL** | Spy on __bool__, __repr__, __str__, __iter__, key __hash__/__eq__ and prove no prohibited hook runs before rejection | SOURCE-TESTABLE; two PR #185 paths fixed in PR #186 |
| RC-14 frozen-source integrity | **PASS for tested manifests and runners** | Verify all eight blobs before and after each runner, record commit IDs and artifact/job mapping | VERIFIED by this run |
| RC-15 profile migration | **NOT IMPLEMENTED** | Envelope must bind non-reusable profile ID/version, digest algorithm, canonical byte length and digest with unambiguous framing; unknown profile must be unverifiable | SOURCE-TESTABLE once envelope/migration code exists |

## 7. T0–T3 refusal-order audit

For this report:
- **T0** = function/API receives the supplied input.
- **T1** = relevant budget or type decision is complete.
- **T2** = first operation that can cause the resource or side effect the budget is intended to constrain.
- **T3** = output, exception or digest is returned.

| Path | T0 | T1 | T2 | T3 | Ordering conclusion |
|---|---|---|---|---|---|
| compute_integrity_ref() top-level copy | Function entry | Depth/node/string checks occur only inside _validate_canonical_json_tree() | Top-level dict comprehension occurs before validator | Serialize/hash or exception | **T2 precedes T1** for tree budgets; F02 |
| Nested mutation path | Function entry | Nested tree validation observes current object | json.dumps() later reads shared nested object | Digest of later state | No stable validated-to-hash representation; F01 |
| _required_fields() unexpected keys | Schema validation entry | No field-count/key-byte/diagnostic budget observed | keys() - required, sorted(), join() | Exception string | No T1 budget precedes diagnostic work; G6 |
| PR #185 cultivation evidence | Transition entry | Exact-list type check is intended in _string_list() | evidence_refs or [] truthiness | Error / transition | Hostile __bool__ runs before type rejection |
| PR #186 cultivation evidence | Transition entry | None distinction and _string_list() exact-list type gate | No hostile truthiness on evidence input | Stable PortError | The two tested cases now reject before hostile truthiness |
| grant_allows() | Evaluator entry | Checks caller-supplied exact-context dict fields | Compares caller-supplied values | Boolean result | This is a local predicate, not authenticated authority |

**Oracle rule:** seeing an exception at T3 is not evidence that T1 preceded T2. Seeing a low tracemalloc peak is not proof that no copy happened. A passing Runner job is not proof that the contract's resource/security invariant passed.

## 8. Minimum next test plan for Repair Contract V0.2

This is a proposed test plan, not an implementation authorization.

1. **Ingress:** exact bytes-only path, upstream body cap and capture event instrumentation; test bytearray/memoryview/subclass rejection and mutable-source capture races if an adapter remains.
2. **Parser:** pin implementation/version; instrument raw token length, decoded string size, number digits/exponents, depth, nodes, duplicate-key detection and allocation points.
3. **Canonical writer:** cap each append; separately bound object member count, key bytes, sort buffers, comparisons and diagnostic output. Do not claim constant-memory sorting unless demonstrated.
4. **Snapshot:** either remove object ingress or formally choose detached observed snapshot vs atomic source snapshot. If shared locking is selected, test correct lock, bypass writer, wrong lock, lock timeout and mixed-time reads.
5. **Digest binding:** expose immutable canonical bytes as the only input to validation and hash; record a representation identity or byte fixture and assert exact equality at both consumers.
6. **Trust:** use authenticated issuer/authority fixtures only when a real trusted boundary is in scope. Keep fabricated GrantSnapshot tests as negative controls proving local predicate behavior is not issuer authentication.
7. **Diagnostics:** first-N bounded accumulation, fixed short codes, no full unknown-key sort/join; measure output bytes, operation counts, CPU and memory with clear measurement boundaries.
8. **Profiles:** select JCS or a LIHUO profile by the responsible authority; freeze number/Unicode/key ordering semantics, envelope framing, profile registry/immutability and migration behavior. Add cross-language golden vectors only after the profile is selected.
9. **Runner evidence:** preserve the eight-blob pre/post manifest, exact OS/Python, official regression logs, GH-001 probes, job IDs and artifacts.

## 9. Final seat classifications

| Item | Seat judgment |
|---|---|
| G1 | PARTIAL |
| G2 | PARTIAL |
| G3 | PARTIAL |
| G4 | CONTRACT AMBIGUOUS / PARTIAL |
| G5 | CONTRACT VIOLATED for current mutable-object API |
| G6 | PARTIAL / DESIGN GAP |
| G7 | PARTIAL; prototype snapshot is not authenticated authority |
| F01 | REPRODUCED; validated state can differ from hashed state |
| F02 | REPRODUCED; shallow copy precedes tree budgets |
| G6 diagnostic amplification | CONFIRMED source observation / REPRODUCED |
| PR #185 hostile truthiness | REPRODUCED |
| PR #186 targeted truthiness correction | VERIFIED for two tested cases |
| Dual Runner and exact source identity | PASS for this test run |
| HOST isolation / production reachability | UNKNOWN / NOT TESTABLE |
| Repair Contract V0.1 acceptance | NOT ACCEPTED by this seat |

**Overall seat result: PARTIALLY VERIFIED.** The test infrastructure and exact-source evidence passed; several Repair Contract guarantees remain absent or violated. This report does not accept Repair Contract V0.1, authorize source changes, or certify deployment security.

## 10. Authority and scope compliance

- Only the GH-001 independent test branch and its report/test workflow in LIHUO-LOCALITY-001 were created/modified.
- LIHUOAISYS MAIN was read-only.
- Official PR #185 and #186 were read-only; no official source was changed.
- No PR was merged.
- No Core Integration, Host Binding, real Host, private source access, external invocation or third-party side effect was performed.
- No PARALLAX or ZERO unsubmitted report was read or used as this seat's evidence.
- No formal acceptance or deployment is claimed.

**End of GH-001 independent report.**
