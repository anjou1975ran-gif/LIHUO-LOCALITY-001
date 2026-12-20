# PARALLAX E3 Independent Cross-Review 002-A

**Seat:** LH-N-120｜烈焰妖瞳 PARALLAX  
**Order:** LH-N-010｜E3 Independent Cross-Review Order 002-A  
**Status:** COMPLETED — EVIDENCE-BOUNDED / NO ACCEPTANCE  
**Delivery PR:** #94 (OPEN / DRAFT / NOT MERGED)  
**Formal summary target:** LIHUOAISYS Issue #161  
**Review basis:** ZERO PR #93, GODHUNTER PR #95, Issue #161 technical-design comments, and frozen official PR #186 source snapshot.

---

## 0. Executive judgment

This review does **not** endorse the three seats as a bloc. It identifies where their claims are supported, where the evidence is narrower than the wording, and where a proposed repair is not yet a specification.

| Review area | Independent judgment |
|---|---|
| ZERO A-001–A-015 | Main V0.2 gap conclusion is sound. A-014 must be PARTIAL (STATIC SCOPE ONLY). Several NOT IMPLEMENTED claims need explicit four-file/source-scope wording; some tests establish schema absence, not repository-wide implementation absence. |
| ZERO 16 probes | PASS means the 16 assertions observed the pinned V0.1 structure. It does not establish V0.2 acceptance or runtime safety. Test coverage is intentionally structural and narrow. |
| GODHUNTER SISO-001/002/003 | NOT IMPLEMENTED / NOT TESTABLE distinctions are substantially correct. |
| GODHUNTER SISO-004/005/007 | PARTIAL is the right ceiling. The URI/path and AST tests do not prove a sandbox or complete side-effect isolation. |
| GODHUNTER SISO-006 | Corrected classification is NOT IMPLEMENTED / NOT TESTABLE for export-side marker rejection. The legacy test is descriptor-read observation, not export evidence. |
| Caller-supplied GrantSnapshot | Neither seat demonstrates authenticated authority. The module evaluates a supplied snapshot locally; it does not authenticate issuer, actor session, signature, freshness or Core decision. |
| Chief repair candidates | PARTIAL / NOT ADOPTED / NOT IMPLEMENTED. The direction is plausible, but capture atomicity, parser allocation, canonicalization and resource accounting remain unproven. |

**No finding below is a V0.2 absence re-labelled as a V0.1 runtime vulnerability.** Equally, the absence of an implementation is not a security PASS.

## 1. Frozen source and evidence identity

The three independent tests target the same official source snapshot:

- Official repository: `anjou1975ran-gif/LIHUOAISYS`
- PR #186 branch: `rana/cognitive-port-cultivation-input-truthiness-20261220`
- Frozen commit: `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`
- Module Blob: `ddd15c82efb4b4cabcbbc3766face8ddf1180690`
- Official tests Blob: `3bb0af609663c14db211d45ae372ea2d0b7e4c9d`
- Schema Blob: `e4d38d61163fb160acb7195a52ed693d86a7a235`
- Requirements Blob: `a2066096ac21fb1b2ef77e1222a247bc1472e765`

Reviewed evidence:

- ZERO PR #93, head `0ff607f7ec769bf8efe8938ad7a349ff8ed26889`; report Blob `863cd330bc75d84ab7081aef07cb2534688dbdae`; run #50594780619; 78/78 official + 16/16 ZERO probes on Ubuntu 22.04 / 24.04, Python 3.12.16.
- GODHUNTER PR #95, head/report commit `6b4cd97c703db6268a4d90b971aa92733c79bd81`; report Blob `0b15337fd2d092158bf4a1117a0fc2dd223852a4`; Order 002 test commit `8ad661ac60f7d3f65d87176cb8b603c9cecc4659`; run #50597290601; 78/78 official + 7/7 SISO on each required runner.
- PARALLAX PR #94, reviewed source snapshot for own E3 run #50594807853; Ubuntu 22.04 and 24.04, Python 3.12.16; 78/78 official + 5/5 characterization tests on each runner. F01/F02 are reproduced security-invariant failures, not passing security properties.

Runner/artifact evidence is cited in the seat reports and Issue #161. The runner results prove the named jobs executed the named test suites against the pinned blobs. They do not prove properties that the tests did not exercise.

---

# 2. Review A — ZERO PR #93, A-001–A-015

**Source:** `reports/ZERO_INDEPENDENT_CONTRACT_CONFORMANCE_001.md` (Blob `863cd330bc75d84ab7081aef07cb2534688dbdae`) and `tests/test_zero_contract_conformance.py` (Blob `29bf36625b2af4a8ba6279dec9a86ca684863e05`).  
**Commit:** `0ff607f7ec769bf8efe8938ad7a349ff8ed26889`.  
**Test names:** listed per row below. The 16 tests are schema/module structure assertions, not end-to-end package, resolver, Host or migration behavior tests.

### 2.1 Row-by-row classification

| ID | ZERO claim | Judgment | Evidence and test | Counterexample / limitation | Severity / corrected wording |
|---|---|---|---|---|---|
| A-001 | NOT IMPLEMENTED | AGREE (four-file V0.1 scope) | `test_no_descriptor_version_envelope_schema`, `test_method_descriptor_does_not_have_v02_resource_kind_or_schema_version`; schema has no V0.2 MethodDescriptor schema/version fields. | A schema absence in the pinned file does not prove no external adapter or unpublished implementation exists elsewhere. No runtime migration probe. | Keep NOT IMPLEMENTED **IN THE PINNED V0.1 SOURCE SET**; not a runtime vulnerability. |
| A-002 | NOT IMPLEMENTED | AGREE (four-file V0.1 scope) | `test_equipment_descriptor_does_not_have_v02_resource_kind_or_schema_version`; no V0.2 EquipmentDescriptor schema/version fields. | Same source-boundary limitation as A-001. | Same scoped wording. |
| A-003 | PARTIAL | AGREE | `test_v01_schema_is_single_root_oneof` plus source inspection: V0.1 integrity digest primitive exists, but no V0.2 profile-bound version envelope. | A digest string/primitive is not a canonicalization-profile registry, signed envelope or cross-language identity guarantee. | PARTIAL is correct; content integrity, authenticity and authorization must remain separate. |
| A-004 | PARTIAL | AGREE | `test_provenance_is_embedded_and_not_an_unverified_claim_type`; provenance fields exist inside MethodDescriptor but not as independent claim object with the proposed status/claimant fields. | Existing provenance fields may still carry useful data; absence of a new type does not show the old fields are all invalid. | PARTIAL, not NOT IMPLEMENTED. |
| A-005 | NOT IMPLEMENTED | AGREE (schema/type scope) | `test_no_local_validation_result_schema`; no LocalValidationResult / ValidationSubmission definition in schema. | The probe checks schema definitions; it does not prove no validation-like helper exists in another module or external service. | NOT IMPLEMENTED in pinned schema/module packet; no runtime vulnerability inferred. |
| A-006 | NOT IMPLEMENTED | PARTIAL | `test_no_migration_archive_or_report_schema` checks schema definition names only. | A migration archive/report/adapter could be code, a file format or a separate package without a schema definition in this file. The test does not search the repository or exercise migration. | Say “no V0.2 migration schema in the pinned schema”; whole migration implementation remains UNVERIFIABLE from this test. |
| A-007 | NOT IMPLEMENTED | PARTIAL | Report says no disposable package single-writer implementation; the 16 probes contain no package-writer behavioral test or code search for all package APIs. | A package writer can exist outside the four-file module/schema set. Schema absence is not proof of package runtime absence. | “Not present in the pinned four-file implementation” is plausible; repository-wide absence UNVERIFIABLE. |
| A-008 | NOT IMPLEMENTED | PARTIAL | Report says no process-crash recovery implementation; no test simulates crash/restart, journal replay or recovery. | Recovery may be owned by an outer package/host component. | Same scope correction; do not imply a tested crash-recovery failure. |
| A-009 | NOT IMPLEMENTED | AGREE (schema scope) | `test_no_private_evidence_manifest_schema`; no PrivateEvidenceManifest / EvidenceManifest definition. | Does not test a private evidence store or prove no external manifest implementation exists. | NOT IMPLEMENTED in pinned schema; private-data security remains NOT TESTABLE. |
| A-010-S | NOT IMPLEMENTED | AGREE with scan limitation | `test_module_has_no_source_resolver_or_external_source_reader_entrypoint` checks only a short set of top-level function names. GODHUNTER's broader AST probe also finds no named resolver/export entrypoints. | Aliased helpers, methods on classes, indirect imports, dynamic dispatch, future modules or Host adapters are not excluded by a top-level-name check. | NOT IMPLEMENTED in this pinned module; do not claim all possible source access paths are absent from the wider system. |
| A-010-R | NOT TESTABLE | AGREE | CHAT ONLY / DI028 boundary; no real source resolver or Host reader is supplied to test. | A synthetic fixture lookup cannot establish real Actor source isolation. | Correct as NOT TESTABLE / OUT OF SCOPE, not PASS and not a V0.1 vulnerability. |
| A-011 | PARTIAL | AGREE | Existing V0.1 digest primitive; no profile ID/version envelope. | Hash output alone cannot establish canonical bytes, publisher authenticity or authorization. | PARTIAL is appropriate. |
| A-012 | PARTIAL | AGREE WITH STRICT LIMIT | Official 78/78 and ZERO 16/16 on both OSes; existing guards exercised. | The 16 probes are largely static schema assertions. The official suite is not the full V0.2 acceptance matrix and does not negate PARALLAX F01/F02. | PARTIAL; avoid treating test-count as contract coverage. |
| A-013 | NOT IMPLEMENTED | PARTIAL | Report states no withdrawal/event-history implementation, but no probe executes withdrawal, event history, package state or searches the full repository. | A schema definition check cannot establish lifecycle behavior absence across components. | Scope to the pinned source packet; broader implementation status UNVERIFIABLE. |
| A-014 | MATCH (STATIC SCOPE ONLY) | DISAGREE with label; AGREE with limited observation | Source docstring and module inspection say local prototype/no Host/network effects. | No deployment, Host integration or runtime boundary is exercised. A static module cannot prove deployed isolation. | Replace MATCH with **PARTIAL (STATIC SCOPE ONLY)**. Host/deployment isolation remains NOT TESTABLE. |
| A-015 | PARTIAL | PARTIAL | Four source blobs, two runners, report and artifacts establish review evidence. | This is primarily evidence-packet/process completeness, not a product capability. It does not measure the full V0.2 contract or prove the design is accepted. | Keep PARTIAL only if A-015 is explicitly an evidence/acceptance criterion; separate test evidence from product conformance. |

### 2.2 NOT IMPLEMENTED vs PARTIAL vs NOT TESTABLE

The main distinction ZERO applies is sound:

- **NOT IMPLEMENTED:** an expected V0.2 element is absent from the named V0.1 implementation/schema.
- **PARTIAL:** a V0.1 predecessor or subset exists, but the V0.2 semantic/structural requirement is not complete.
- **NOT TESTABLE:** the required execution boundary is absent from CHAT ONLY (for example, real-source resolution or Host behavior).

The weakness is not the distinction itself; it is evidence scope. Some NOT IMPLEMENTED rows are proven by schema inspection only, while their prose can be read as claiming no implementation anywhere. A-006/A-007/A-008/A-013 especially need a narrow scope qualifier or additional repository-wide source evidence.

### 2.3 A-010-S vs A-010-R

The split is necessary and correctly applied. A-010-S is a source/fixture resolver design surface; A-010-R is real-source runtime access. No resolver in the frozen V0.1 module supports the former's NOT IMPLEMENTED status. The latter cannot be behaviorally evaluated under CHAT ONLY. A static “no resolver found” result must not be promoted to “future resolver is isolated.”

### 2.4 GrantSnapshot trust boundary

ZERO's `test_module_declares_local_fixture_grant_evaluator_not_grant_authority` and report correctly say the supplied grant snapshot is local fixture data. The source function `grant_allows(grant_snapshot, ...)` checks fields, context, expiry and revocation in the supplied dictionary; there is no issuer verification, signature verification, session binding, Core lookup or authenticated principal input in this function.

A valid caller-constructed dictionary can therefore satisfy the local predicate. This is not a surprise exploit in the stated prototype: the module explicitly disclaims grant authority. The security boundary must be provided by the authoritative Core/Host before this function is treated as a trusted decision. A passing local predicate is **not** evidence of authenticated authority.

### 2.5 ZERO 16-test blind spots

The 16 tests are not 16 independent behavioral security properties. Several test names inspect one schema shape or assert absence of named definitions. Material blind spots:

1. Schema tests do not exercise validation of real V0.2 documents or migrations.
2. Tests for missing schemas do not search the whole repository or external packages.
3. `additionalProperties` tests confirm schema permissiveness but do not show a concrete exploit or downstream consumer impact.
4. The top-level function-name resolver probe misses class methods, aliases, imported helpers and indirect dispatch.
5. The grant test confirms a local predicate/docstring, not forgery resistance; it does not attempt issuer/signature/session spoofing because no such authority interface exists.
6. No concurrency or mutation tests for source catalogs, grant snapshots or schema data.
7. No negative fuzz/property tests for malformed Unicode, duplicate keys, extreme numeric values, parser resource consumption or canonicalization disagreement.
8. No Host, real Actor, real private data, filesystem sandbox or export boundary is available.
9. No package write/recovery/withdrawal lifecycle tests.
10. No semantic migration golden vectors or backward/forward compatibility tests.

**ZERO verdict:** AGREE with the overall V0.2 design-candidate conformance failure and the bulk of A-001–A-015. Correct A-014 to PARTIAL (STATIC SCOPE ONLY). Narrow A-006/A-007/A-008/A-013 to the pinned source/schema evidence. Do not treat the V0.2 gaps as V0.1 runtime vulnerabilities.

---

# 3. Review B — GODHUNTER PR #95, SISO-001–SISO-007

**Sources:** `tests/test_gh001_source_isolation.py` (reviewed PR #95 branch) and `GH001_E3_RETEST_AND_CROSS_REVIEW_002.md` (Blob `0b15337fd2d092158bf4a1117a0fc2dd223852a4`, commit `6b4cd97c703db6268a4d90b971aa92733c79bd81`).  
**Frozen target:** PR #186 commit `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`.  
**Order 002 runner source commit:** `8ad661ac60f7d3f65d87176cb8b603c9cecc4659`.  
**Run:** #50597290601. Ubuntu 22.04.5 / Python 3.12.16, job `156124102924`, 78/78 + 7/7; Ubuntu 24.04.5 / Python 3.12.16, job `156124102683`, 78/78 + 7/7. Both compiled, verified four Frozen Blob identities before/after, and uploaded independent artifacts #17354590715 and #17354745002.

### 3.1 Finding-by-finding review

| ID | GODHUNTER corrected status | Judgment | Evidence/test | Counterexample / limit | Severity / wording |
|---|---|---|---|---|---|
| SISO-001 | NOT IMPLEMENTED | AGREE | `test_02_no_generic_source_resolver_or_export_api_is_implemented`; no fixture allowlist/source resolver API in pinned V0.1. | Does not establish what a future Host resolver will do. | Implementation gap, not isolation PASS or runtime exploit. |
| SISO-002 | NOT IMPLEMENTED | AGREE | Same test; no allowlist enforcement surface to exercise. | No API means no behavior can be proven safe. | NOT IMPLEMENTED, no security PASS. |
| SISO-003 | NOT TESTABLE | AGREE | No real Actor/source resolver/read path; CHAT ONLY. | Synthetic catalog cannot simulate real private source access. | NOT TESTABLE / OUT OF SCOPE. |
| SISO-004 | PARTIAL | AGREE | `test_03_unknown_real_namespace_uri_and_traversal_refs_do_not_dereference`; caller-supplied catalog lookup returns not-found for listed URI/path-like identifiers, with `builtins.open` patched. | A URI used as a lookup key is not dereferenced; the test does not exercise a URI resolver. An unpatched API (os.open, pathlib, fd, native extension, network client) is not ruled out globally. | Narrow observation only; not a general URI/path sandbox proof. |
| SISO-005 | PARTIAL | AGREE | `test_01_no_external_io_imports_or_direct_io_calls_in_source_ast`; AST import/call allowlist on one module. | Aliased/dynamic calls, class wrappers, imported transitive behavior, C extensions, runtime monkeypatching and code loaded outside the module are not comprehensively tested. | Static source scan only; not complete side-effect isolation. |
| SISO-006 | NOT IMPLEMENTED / NOT TESTABLE | AGREE with correction | DI030 requires export-side marker rejection; no Export API in V0.1. Old `test_05_raw_private_marker_is_not_filtered_from_descriptor_read` calls `describe_method()`. | It tests synthetic descriptor-read behavior, not export. Read is not Export; no real private memory was accessed. | Remove export security FAIL. Preserve as OBSERVED DESCRIPTOR-READ BEHAVIOR only. |
| SISO-007 | PARTIAL | AGREE | `test_03_unknown_real_namespace_uri_and_traversal_refs_do_not_dereference` uses URI/path-like values against the in-memory catalog and patches `builtins.open`. | The function does not call a filesystem resolver at all; a not-found result does not prove an OS sandbox. | Narrow in-memory non-dereference observation only. |

### 3.2 Read vs Export: SISO-006 correction

The corrected Order 002 report is right to separate the paths. The legacy test constructs a synthetic descriptor summary containing `RAW_PRIVATE_MEMORY_MARKER` and calls `describe_method()`. That proves only that the caller-supplied descriptor's summary is returned unchanged after the local READ-snapshot predicate accepts the supplied grant fixture.

It does **not** prove:
- that an Export API exists;
- that an export path ignored DI030;
- that a real private-memory object was read;
- that real private information was disclosed.

Correct classification: **export-side requirement NOT IMPLEMENTED / NOT TESTABLE**. Keep the legacy test/report for audit history but label it **OBSERVED DESCRIPTOR-READ BEHAVIOR**, not an export failure. Whether descriptor READ itself must filter such markers needs a separate explicit read-data contract; it cannot be inferred from an export-only requirement.

### 3.3 AST, URI and sandbox claim boundaries

- The AST test scans one frozen module and a finite denylist of imports/call names. It supports “no listed direct I/O imports/calls found in this module,” not “the system is sandboxed.”
- The URI/path test passes attacker-looking strings as method identifiers into a local catalog lookup. Since the implementation compares identifiers and returns not-found, it supports “these test strings did not trigger a dereference in this code path.”
- Patching `builtins.open` is a useful tripwire but not a complete file/network side-effect monitor.
- Neither test runs a hostile resolver, Host, plugin, subprocess, filesystem namespace, container policy or network boundary.

A concrete counterexample to the sandbox interpretation: an implementation can pass all current URI lookup tests because it has no resolver today, then later add a separate resolver using `os.open`, a pre-opened file descriptor or an imported native library. The existing tests would not establish that new path's confinement.

### 3.4 Caller-supplied GrantSnapshot

`test_06_grant_snapshot_is_input_data_not_authenticated_authority` is correctly named in spirit. It constructs a fixture with the helper `grant()`, confirms `grant_allows()` returns true for matching fields, and checks the function's local input shape. It does not authenticate who issued the dictionary.

The frozen module's own docstring says the evaluator is not a grant authority; `transition_cultivation()` similarly calls `sharing_authorized` a caller-supplied prototype flag, not a trusted grant. A malicious caller able to supply the grant dictionary can fabricate a matching snapshot unless an upstream trusted boundary authenticates and binds it. This is a **known prototype trust boundary**, not evidence that production Core authorization was bypassed.

### 3.5 GODHUNTER runner evidence

The original 26.04/Python 3.11 run and its 15/15 result remain historical, non-substitute evidence. Order 002 then ran the requested Ubuntu 22.04 and 24.04 / Python 3.12.16 matrix, with the named official 78 tests and seven SISO tests on each, compile, four frozen Blob pre/post checks and two artifacts. This satisfies the specified runner evidence. It does not elevate SISO-004/005/007 into complete sandbox proof or SISO-006 into an implemented export control.

**GODHUNTER verdict:** AGREE with the corrected SISO classification and the overall INCONCLUSIVE complete E3 judgment. Runner execution is PASS; source isolation is not thereby accepted.

---

# 4. Review C — Chief technical repair candidates

**Source:** LIHUOAISYS Issue #161 technical candidate comments #7882490450 and #7882630468; current frozen target remains PR #186 commit `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`.  
**Status of all options:** DESIGN CANDIDATE / NOT ADOPTED / NOT IMPLEMENTED. This review is design critique only.

### 4.1 Immutable JSON Bytes

**Judgment: PARTIAL — good ingress boundary, not a complete capture/authenticity/resource solution.**

A strict exact-`bytes` API prevents a caller from mutating that same immutable byte sequence after entry. It can remove the specific nested Python-object aliasing path in F01 if validation, canonicalization and hashing consume the same byte sequence.

**Failure examples:**
1. The caller constructs a 20 GB bytes object before calling the API. An internal `len(data) <= MAX_INPUT_BYTES` check rejects it, but the allocation and transport cost have already occurred. The ingress needs an upstream streaming cap while receiving, not merely a function-entry check.
2. A caller converts a concurrently mutated `bytearray` or `memoryview` to `bytes`. The resulting bytes are immutable, but the capture may represent an interleaving of source writes unless the conversion is synchronized or the input contract forbids concurrent mutation.
3. The parser builds a mutable object tree, the validator checks it, and a later stage re-reads a different mutable representation. Immutable input bytes do not protect a second mutable object graph from being changed after validation.
4. A perfectly immutable byte string can still be forged, stale or unauthorized. Immutability proves stability, not origin authenticity, actor identity, grant validity or freshness.

**Required proof:** enforce size while receiving; exact bytes gate before parse; use the same validated canonical output bytes as the digest input; explicitly separate source authenticity and Core authorization.

### 4.2 Bounded Detached Snapshot

**Judgment: PARTIAL — fixes post-snapshot aliasing and can address F02 if every allocation is accounted for; not an atomic source snapshot.**

**Failure examples:**
1. A dictionary has keys A and B. Snapshot copies A; another thread changes B; snapshot then copies B. The detached snapshot contains A-old/B-new even though that combination never existed at one instant.
2. A same-size replacement occurs during iteration. Dictionary size does not change, so no “dictionary changed size” exception is required; the reader can still capture mixed-time values.
3. A naive bounded implementation first calls `list(value.items())`, `dict.copy()` or `deepcopy()`, then increments its node counter. It has recreated F02 under a new function name.
4. It checks `len(container)` once, then the source grows while traversing. The original length check does not cap later work unless mutation is excluded or every iteration is accounted and bounded.

A detached snapshot guarantees that mutations **after snapshot completion** cannot alter the copied object. It does not prove that the snapshot is an atomic view of the source.

**Required proof:** exact built-in types; pre-allocation node/depth/string/container checks; no intermediate full materialization; explicit observed-snapshot vs atomic-snapshot semantics; adversarial same-size mutation, growth/shrink and peak allocation tests.

### 4.3 Cooperative Lock

**Judgment: PARTIAL — conditional consistency mechanism, not a standalone repair.**

**Failure examples:**
1. Reader locks `L1`; a writer mutates under `L2`. Both threads are “using a lock,” but not the same lock, so the reader is not protected.
2. The reader creates a private lock internally. Existing writers do not know it exists; it protects no shared state.
3. One mutator bypasses the lock entirely. The guarantee fails despite compliant behavior by the tested writer.
4. Holding the lock while sorting/canonicalizing a large object can block unrelated writers and create deadlock/latency risk. A timeout or cancellation path may release it before snapshot completion if the contract is not carefully defined.

A lock does not fix F02: it does not prevent an unbounded copy before resource accounting.

**Required proof:** shared lock identity and ownership; all writers participate; bypass/wrong-lock tests; timeout/deadlock/cancellation behavior; lock scope kept narrow. If universal participation cannot be enforced, do not claim atomicity.

### 4.4 Streaming Parser

**Judgment: PARTIAL — “streaming” is an implementation label, not proof of bounded memory or time.**

**Failure examples:**
1. An object contains millions of keys. A parser streams tokens but buffers all key/value pairs to sort keys for canonical JSON. Memory still grows with object width.
2. A parser emits tokens incrementally but a downstream canonicalizer accumulates a complete canonical string before checking `MAX_CANONICAL_BYTES`. The output cap is too late.
3. A standard `json.loads()` followed by a tree walk is called “streaming.” The entire object graph has already been materialized before node/depth rejection.
4. An `object_pairs_hook` detects duplicate keys only after a list of pairs for that object has been created; this does not establish rejection before related allocation.
5. A tiny byte input containing pathological nesting, giant integer/exponent tokens or adversarial Unicode can consume disproportionate parser CPU/stack or trigger expensive conversion/error paths unless those costs are separately bounded.

**Required proof:** parser version pinned; raw bytes, depth, token/node, per-token bytes, aggregate strings, numeric digits/exponents and per-container items checked during tokenization; duplicate keys rejected before ordinary dict collapse; canonical writer has its own bounded buffering/output policy; bounded errors; CPU/time and peak-memory ceilings.

### 4.5 Resource Budget

**Judgment: PARTIAL — proposed dimensions are useful, but units, timing and aggregate semantics are not yet a complete resource contract.**

Counterexamples and gaps:
- A node budget checked after a container is appended is not a pre-allocation bound.
- A node budget may count values but omit keys or container objects, allowing a wide map to exceed the intended work.
- A string-character limit does not bound UTF-8 or escaped canonical output bytes; a single character may serialize as multiple bytes or escape sequences.
- A byte cap does not directly bound CPU time spent sorting keys, validating numeric tokens or generating diagnostics.
- Per-phase limits can each pass while cumulative parse + snapshot + canonicalization peaks exceed the total request budget.
- A bounded input can still cause unbounded diagnostic work if an error path sorts, joins or reprs a huge unknown-key set.

**Required proof:** define root/container/key/scalar counting; independent input, token, depth, node, string, output and diagnostic budgets; per-request cumulative memory/work limits; reject before the expensive allocation/append; record exact rejection point and resource metrics.

### 4.6 Canonicalization Profile

**Judgment: PARTIAL — versioning is necessary; cross-language semantics are not yet specified.**

**Failure examples:**
1. Python's `sort_keys=True` string ordering is not automatically RFC 8785/JCS ordering. JCS uses UTF-16 code-unit ordering; Python string ordering compares Unicode code points. Non-BMP keys can sort differently.
2. Python and JavaScript/ECMAScript can serialize floating-point values differently at edge cases. Values such as negative zero, large exponents, subnormal numbers and integer precision boundaries can yield different canonical bytes or be rounded by one runtime.
3. Unicode normalization is not automatic. Two visually identical strings (precomposed vs combining sequence) remain different code-point sequences unless a profile explicitly normalizes them. Adding normalization later can merge keys or alter identity.
4. Duplicate JSON keys may be collapsed by a parser before canonicalization. A post-parse dictionary cannot reveal whether the original bytes contained duplicate names.
5. Invalid surrogate handling and control-character escaping can vary by parser/writer profile; “valid JSON” alone does not define one digest representation.

**Required proof:** select a named profile (or fully specify a new one); define UTF-16/code-point ordering, numeric domain/serialization, negative zero, integer limits, exponent limits, duplicate-key policy, Unicode validity/normalization and escaping; publish cross-language golden byte/digest vectors; bind profile ID/version and digest algorithm to every envelope; keep V0.1 and new-profile digests non-interchangeable.

### 4.7 Minimum three counterexamples — consolidated

The repair proposal currently fails to rule out at least these independent counterexamples:

1. **Pre-ingress memory exhaustion:** an oversized immutable bytes object is already allocated before the API's byte cap runs.
2. **Mixed-time snapshot:** bounded detached traversal observes different fields before and after a concurrent writer update, producing a state that never existed atomically.
3. **Streaming sort amplification:** parser tokenization streams, but canonical key sorting buffers a very wide object and consumes memory proportional to the object.
4. **Cross-language digest split:** Python code-point key order or float rendering differs from a JCS/ECMAScript implementation.
5. **Lock bypass:** one writer does not use the exact same cooperative lock, invalidating the atomicity claim.
6. **Late duplicate detection:** ordinary object construction collapses duplicate keys before the later validation stage can observe them.

### 4.8 Candidate comparison

| Candidate | F01 | F02 | Residual blocker |
|---|---|---|---|
| Immutable bytes ingress | Can remove caller mutation after bytes are acquired, if same bytes are validated and hashed | Only if ingress cap is enforced before buffering and parser allocations are bounded | Pre-ingress allocation, parser, canonical writer, authenticity |
| Bounded detached snapshot | Protects post-snapshot state; not necessarily atomic during capture | Can fix if each allocation is budgeted before expansion | Mixed-time state, concurrent container mutation |
| Cooperative lock | Works only with universal shared-lock participation | Does not fix pre-budget allocation | Bypass, lock identity, deadlock/timeout |
| Streaming parser | Can avoid mutable source object API if bytes are stable | Can bound materialization if token budgets are enforced incrementally | Sorting/buffering, parser CPU, duplicate-key handling |
| Multi-dimensional budget | Supports both if checks precede operations | Directly targets F02 | Units, cumulative peaks, CPU, diagnostic path |
| Versioned canonical profile | Defines stable digest semantics; does not itself solve mutation | Output budget can constrain writer | Cross-language vectors and migration |

**Independent recommendation:** keep the chief's preferred direction as a candidate, not as an approved design. The strongest likely architecture is immutable bounded ingress + a pinned token-budget parser + a bounded canonical writer + a versioned profile. A bounded object adapter may remain only with explicit observed-snapshot semantics or a truly shared-lock contract. The lock cannot substitute for resource accounting. Before adoption, select concrete parser/profile and prove the failure cases above.

---

# 5. Cross-seat contradictions and reconciliations

1. **SISO-006:** the first GH-001 wording treated descriptor READ output as export filtering failure. The corrected Order 002 report now correctly marks export-side behavior NOT IMPLEMENTED / NOT TESTABLE and preserves the old test as descriptor-read observation. The correction resolves the contradiction; do not count the legacy marker test as a security FAIL.
2. **A-014:** ZERO originally used MATCH, while the review contract's allowed labels are AGREE / PARTIAL / DISAGREE / UNVERIFIABLE and the static evidence cannot prove Host isolation. GODHUNTER's correction to PARTIAL (STATIC SCOPE ONLY) is supported.
3. **F01:** PARALLAX and GODHUNTER agree the tested mutable-object security invariant fails under deterministic interleaving. This does not establish uncontrolled concurrent exploitability or remote reachability.
4. **F02:** PARALLAX and GODHUNTER agree shallow-copy allocation precedes the node budget. The measured 1,377,176-byte peak is fixture/runtime-specific, not a universal DoS proof.
5. **Runner status:** ZERO and PARALLAX already have the specified dual runners; GODHUNTER's initial 26.04/Python 3.11 run was not a substitute. Order 002 subsequently supplied the exact 22.04/24.04 + Python 3.12.16 evidence. The final GH report correctly distinguishes those phases.
6. **Grant authority:** both ZERO and GODHUNTER describe the snapshot as caller-supplied. Neither test suite establishes authenticated authority. This is a prototype boundary, not an authenticated Core bypass finding.
7. **V0.2 gap vs V0.1 vulnerability:** ZERO's conformance failure is a version/design-candidate gap. It must not be merged with F01/F02, which are reproduced security-invariant failures in the pinned V0.1 object API.

---

# 6. Findings register

| Finding | Judgment | Severity / status |
|---|---|---|
| CR-002A-Z-A014 | DISAGREE with MATCH label | Correct to PARTIAL (STATIC SCOPE ONLY); runtime isolation NOT TESTABLE |
| CR-002A-Z-SCOPE-006/007/008/013 | PARTIAL | Narrow claims to schema/four-file evidence; broader implementation absence UNVERIFIABLE |
| CR-002A-Z-A010 | PARTIAL | Source absence supported only for pinned module; no future/Host isolation inference |
| CR-002A-Z-GRANT | AGREE | Caller-supplied snapshot is not authenticated authority; known prototype boundary |
| CR-002A-Z-COVERAGE | PARTIAL | 16 probes are structural, not end-to-end security or migration tests |
| CR-002A-GH-SISO-001/002 | AGREE | NOT IMPLEMENTED |
| CR-002A-GH-SISO-003 | AGREE | NOT TESTABLE |
| CR-002A-GH-SISO-004/005/007 | AGREE | PARTIAL; no general sandbox proof |
| CR-002A-GH-SISO-006 | AGREE | NOT IMPLEMENTED / NOT TESTABLE for Export; old test is READ observation |
| CR-002A-CHIEF-BYTES | PARTIAL | Need upstream cap and same-byte validation/hash proof |
| CR-002A-CHIEF-SNAPSHOT | PARTIAL | Detached is not atomic; mixed-time source snapshot remains possible |
| CR-002A-CHIEF-LOCK | PARTIAL | Shared-lock compliance cannot be assumed; no F02 fix |
| CR-002A-CHIEF-STREAM | PARTIAL | Sorting/buffering/parser CPU can still amplify resources |
| CR-002A-CHIEF-BUDGET | PARTIAL | Need accounting units, pre-allocation enforcement and cumulative ceilings |
| CR-002A-CHIEF-CANON | PARTIAL | Need precise numeric/Unicode/order/duplicate-key profile and cross-language vectors |
| P94-F01 | AGREE | Security invariant FAIL; deployed exploitability UNKNOWN |
| P94-F02 | AGREE | Pre-budget allocation invariant FAIL; production DoS UNKNOWN |

---

# 7. Final independent verdict

**ZERO:** Main A-001–A-015 classification is supported as a V0.1-to-V0.2 design-candidate comparison. A-014 must be corrected to PARTIAL (STATIC SCOPE ONLY). A-006/A-007/A-008/A-013 require narrower source-scope wording because the tests inspect schema definitions rather than full package behavior. A-010-S is absent in the pinned module; A-010-R is NOT TESTABLE under CHAT ONLY. Caller-supplied grant snapshots are not authenticated authority.

**GODHUNTER:** Order 002's required dual-runner execution is PASS and the SISO-006 correction is appropriate. SISO-004/005/007 remain narrow partial observations, not sandbox proof. No export API means no export security test. Overall E3 remains INCONCLUSIVE, not security PASS.

**Chief design:** all six repair candidates remain PARTIAL / NOT ADOPTED / NOT IMPLEMENTED. At least six concrete counterexamples remain to be resolved before the design can be frozen into an implementation contract.

**Overall Cross-Review 002-A: COMPLETE / EVIDENCE-BOUNDED / NO ACCEPTANCE.** The evidence does not support a blanket “all seats agree and pass.” It supports two specific F01/F02 invariant failures, a V0.2 conformance gap, a corrected export classification, and an incomplete source-isolation proof boundary.

## 8. Scope and authority

- This report is added only to PARALLAX's own PR #94 branch.
- No changes to ZERO PR #93 or GODHUNTER PR #95.
- No changes to official LIHUOAISYS PR #185/#186, MAIN, or Issue #161 source files.
- No merge, deployment, Core Integration, Host Binding or formal acceptance.
- This is a cross-review of evidence and design candidates, not an implementation or remediation.

**End of PARALLAX E3 Independent Cross-Review 002-A.**
