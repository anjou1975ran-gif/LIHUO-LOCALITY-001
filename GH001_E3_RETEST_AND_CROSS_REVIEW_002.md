# GH001_E3_RETEST_AND_CROSS_REVIEW_002

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Order:** LH-N-010｜Independent E3 Retest & Cross-Review Order 002  
**Status:** DUAL RUNNER PASS / CROSS-REVIEW COMPLETE / NO ACCEPTANCE  
**Target PR:** #95 (Draft; not merged)  
**Frozen target:** LIHUAISYS PR #186 head `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`  
**Test branch at execution:** `gh001/e3-source-isolation-trust-boundary-20261220`  
**Test commit used by Order 002 runners:** `8ad661ac60f7d3f65d87176cb8b603c9cecc4659`

---

## 1. Executive result

Order 002's specified runner evidence is now complete. Both required GitHub-hosted environments ran the official V0.1 suite and all seven GH-001 SISO tests against the four exact frozen source blobs.

| Required runner | Actual OS image | Python | Official V0.1 | GH-001 SISO | Compile | Frozen blobs before/after |
|---|---|---:|---:|---:|---|---|
| Ubuntu 22.04 | Ubuntu 22.04.5 LTS / ubuntu-22.04 | 3.12.16 | 78/78 PASS | 7/7 PASS | PASS | PASS |
| Ubuntu 24.04 | Ubuntu 24.04.5 LTS / ubuntu-24.04 | 3.12.16 | 78/78 PASS | 7/7 PASS | PASS | PASS |

Each runner completed 85 tests (78 official + 7 GH-001), and uploaded its own artifact. The workflow is [Run #50597290601](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601).

This is a **test-suite execution PASS**, not a declaration that every SISO security property passes. The source-level gaps remain separately classified below.

## 2. Exact dual-runner evidence

### 2.1 Ubuntu 22.04 / Python 3.12.16

- Workflow Run: [#50597290601](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601)
- Job ID: `156124102924`
- Actual OS: Ubuntu 22.04.5 LTS; runner image `ubuntu-22.04`
- Python: CPython 3.12.16
- Official V0.1 regression: 78 tests, all PASS
- GH-001 SISO: 7 tests, all PASS
- Compile: PASS
- Four frozen Git Blob SHA-1 values: all matched before execution and after execution; pre/post evidence files were diff-identical.
- Artifact: [17354590715 — Ubuntu 22.04 / Python 3.12.16](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601/artifacts/17354590715)

### 2.2 Ubuntu 24.04 / Python 3.12.16

- Workflow Run: [#50597290601](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601)
- Job ID: `156124102683`
- Actual OS: Ubuntu 24.04.5 LTS; runner image `ubuntu-24.04`
- Python: CPython 3.12.16
- Official V0.1 regression: 78 tests, all PASS
- GH-001 SISO: 7 tests, all PASS
- Compile: PASS
- Four frozen Git Blob SHA-1 values: all matched before execution and after execution; pre/post evidence files were diff-identical.
- Artifact: [17354745002 — Ubuntu 24.04 / Python 3.12.16](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601/artifacts/17354745002)

### 2.3 Frozen source manifest

The two GH-001 jobs independently checked these four Git Blob SHA-1 values before and after test execution:

| Frozen file | Expected and observed Git Blob SHA-1 |
|---|---|
| `rana_cognitive_port/cognitive_port.py` | `ddd15c82efb4b4cabcbbc3766face8ddf1180690` |
| `rana_cognitive_port/test_cognitive_port.py` | `3bb0af609663c14db211d45ae372ea2d0b7e4c9d` |
| `rana_cognitive_port/cognitive_resource.schema.json` | `e4d38d61163fb160acb7195a52ed693d86a7a235` |
| `rana_cognitive_port/requirements-dev.txt` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` |

The source commit remained the pinned PR #186 head. The runner checked the staged Git object identity, not a mutable filename or an unverified version label.

### 2.4 Earlier history retained

The first GH-001 test run on the prior default workflow (#50594830232) failed because the test harness's AST allowlist omitted the legal `__future__` import. That test assertion was corrected in commit `545db747a984dc812bbd4b18075144596ae3c99b`, and the earlier 15/15 rerun on Ubuntu 26.04 / Python 3.11.18 was recorded as a different, non-substitute environment. Neither earlier result is used to satisfy the present dual-runner requirement. Original test file and original report are preserved.

---

## 3. SISO-006 formal classification correction

**Correction status: APPLIED IN THIS REPORT; original test and historical report preserved unchanged.**

### 3.1 Corrected classification

| Item | Correct status | Reason |
|---|---|---|
| SISO-006 export-side raw-private marker rejection | **NOT IMPLEMENTED / NOT TESTABLE** | The pinned V0.1 module has no export API or export execution path to exercise. |
| Existing test `test_05_raw_private_marker_is_not_filtered_from_descriptor_read` | **OBSERVED DESCRIPTOR-READ BEHAVIOR** | It calls `describe_method()`, not an Export API. It demonstrates that the caller-supplied synthetic descriptor summary is returned unchanged. |

### 3.2 Interpretation

The old report's wording that treated this marker observation as an export/filter security FAIL exceeded the tested code path. DI030's export-side requirement cannot be evaluated by calling a descriptor-read function when no export implementation exists.

- Read is not Export.
- The test used a synthetic marker only.
- No real Actor private memory was accessed.
- No real private-memory disclosure is established.
- The old test and historical report remain available as historical evidence; this correction supersedes only the SISO-006 classification.

No security PASS is inferred from the absence of an Export API. Absence means the export requirement is not implemented and the export behavior is not testable in this V0.1 snapshot.

---

## 4. Independent cross-review — PARALLAX PR #94

**Reviewed source:** [PR #94](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/94), its independent report, characterization tests, workflow, and recorded two-runner evidence.  
**PARALLAX run:** [#50594807853](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853)  
**Job IDs:** Ubuntu 22.04 `156116367885`; Ubuntu 24.04 `156116367740`.

### 4.1 F01 — validation/serialization TOCTOU

**Seat assessment: PARTIAL reproduction scope; security invariant FAIL.**

What the test establishes:

1. `compute_integrity_ref()` creates a shallow top-level dictionary.
2. Nested objects remain shared references.
3. The function validates the nested object tree.
4. The test interposes at the `json.dumps()` boundary and mutates the nested dictionary after validation but before serialization.
5. The serializer then observes the modified nested value.

This is a valid deterministic reproduction of a validation-to-serialization TOCTOU window for mutable nested references. The security invariant — that the bytes hashed are the same logical tree that passed validation — is violated under the controlled interleaving.

Limits and UNKNOWN:

- This is not a real concurrent-thread race captured from uncontrolled scheduling. It is a deterministic boundary interposition.
- The test does not establish remote reachability, attacker control of a shared reference, or a practical cross-thread exploit path in a deployed product.
- It does not establish that every caller can arrange the required interleaving.
- A stronger regression assertion should capture the exact serialized bytes/digest and compare them with the post-validation mutation, rather than rely only on the returned digest prefix and the mutated value length.

**Finding GH-CROSS-P94-F01:** security invariant **FAIL** for the tested mutable-object API; actual concurrent exploitability **NOT TESTABLE** from this test alone.

### 4.2 F02 — allocation before resource budget rejection

**Seat assessment: FAIL for budget-before-copy invariant; PARTIAL for general DoS inference.**

The source order confirms that the top-level dictionary comprehension is performed before `_validate_canonical_json_tree()` applies the node limit. The test builds a 30,000-entry dictionary, starts tracemalloc after the fixture already exists, then calls the function with a node budget of 8. It observes a 1,377,176-byte traced peak before rejection.

This supports the claim that the node budget does not bound the initial top-level copy.

Limits and UNKNOWN:

- The fixture is built before tracemalloc starts; the measurement is not the total memory cost of receiving/building the hostile input.
- The observed peak is specific to the test fixture and runtime; it is not a universal bytes-per-entry formula.
- The test does not establish remote input reachability, repeated-request amplification, service-level exhaustion, or a practical denial-of-service incident.
- The code-order evidence is stronger than the particular peak threshold: copy precedes node validation.

**Finding GH-CROSS-P94-F02:** pre-budget allocation invariant **FAIL**; generalized production DoS impact **NOT TESTABLE** from this evidence.

### 4.3 Increment 019 hostile-input tests

**Seat assessment: PASS for the exact tested cases only.**

The five characterization tests comprise F01, F02 and three hostile-input cases. The hostile-input cases demonstrate that the listed exact-list and reviewer validation paths reject the tested hostile `__bool__` objects without executing their truthiness methods, and that the listed adjacent evidence types fail closed.

Do not generalize this to every Python object, every callback path, or every future API. The report's narrow interpretation is appropriate.

### 4.4 PARALLAX runner evidence

The report records official suite 78/78 on both required platforms and five PARALLAX characterization tests executed on each. The Actions job records show both matrix jobs completed successfully. Artifacts were independently confirmed:

- [Ubuntu 22.04 artifact 17352964238](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853/artifacts/17352964238)
- [Ubuntu 24.04 artifact 17352922861](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853/artifacts/17352922861)

**Cross-review conclusion:** agree with PARALLAX's F01/F02 security-property FAIL findings, subject to the reachability and exploitability limits above. The characterization test passing means the defect was reproduced, not that the security property passed.

---

## 5. Independent cross-review — ZERO PR #93

**Reviewed source:** [PR #93](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/93), report, 16 structural tests, workflow, and recorded runner evidence.  
**ZERO run:** [#50594780619](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594780619)  
**Job IDs:** Ubuntu 22.04 `156116283635`; Ubuntu 24.04 `156116283463`.

### 5.1 A-001–A-015 row-by-row review

| ID | ZERO classification | GH-001 review |
|---|---|---|
| A-001 | NOT IMPLEMENTED | **AGREE.** No V0.2 MethodDescriptor schema in the pinned four-file source set. |
| A-002 | NOT IMPLEMENTED | **AGREE.** No V0.2 EquipmentDescriptor schema in the pinned source set. |
| A-003 | PARTIAL | **AGREE.** V0.1 digest primitive exists; V0.2 profile/version envelope is absent. |
| A-004 | PARTIAL | **AGREE.** Provenance fields exist, but not as the proposed independent unverified-claim model. |
| A-005 | NOT IMPLEMENTED | **AGREE.** No distinct LocalValidationResult schema/type. |
| A-006 | NOT IMPLEMENTED | **AGREE.** No migration archive/report/adapter schema in the pinned source set. |
| A-007 | NOT IMPLEMENTED | **AGREE.** No disposable package single-writer implementation in the pinned source set. |
| A-008 | NOT IMPLEMENTED | **AGREE.** No package crash-recovery implementation in the pinned source set. |
| A-009 | NOT IMPLEMENTED | **AGREE.** No PrivateEvidenceManifest schema/implementation. |
| A-010-S | NOT IMPLEMENTED | **AGREE.** No fixture-only resolver/allowlist implementation. |
| A-010-R | NOT TESTABLE | **AGREE.** Real-source read is outside CHAT ONLY scope. |
| A-011 | PARTIAL | **AGREE.** Local V0.1 digest exists; V0.2 canonicalization profile and envelope remain absent. |
| A-012 | PARTIAL | **AGREE WITH LIMIT.** Baseline tests and existing guards passed; this does not establish the entire A-012 contract or E3 hostile-input safety. |
| A-013 | NOT IMPLEMENTED | **AGREE.** No disposable-package withdrawal/event-history implementation. |
| A-014 | MATCH (STATIC SCOPE ONLY) | **CORRECTION REQUIRED.** “MATCH” is not one of the permitted result labels and static source inspection cannot prove deployed Host isolation. Use **PARTIAL (STATIC SCOPE ONLY)** for the source-level match; deployed/runtime isolation remains **NOT TESTABLE**. |
| A-015 | PARTIAL | **AGREE WITH LIMIT.** ZERO's evidence packet supports the scope of its review; it is not full V0.2 acceptance. |

### 5.2 Structural test and evidence limits

ZERO's 16/16 audit tests passing on both runners means the structural assertions correctly observed the pinned V0.1 schema/module. It does not mean V0.2 conformance passed.

Specific observations:

- The schema's nested objects that omit `additionalProperties: false` are open by JSON Schema default; the tests correctly identify this structural property.
- Provenance is embedded and does not expose the proposed independent `claim_status` / `claimant_ref` fields.
- The module explicitly describes its grant evaluator as a local snapshot evaluator, not a grant authority.
- No source resolver entrypoint was found in the scanned top-level function definitions. This is a static source observation, not a dynamic proof against indirect calls, monkeypatching, or future code.
- Test name `test_v02_forbidden_method_authority_fields_are_not_rejected_as_a_named_policy` is potentially confusing: its assertion demonstrates that V0.1 still requires the named fields. Rename or clarify the description in a future test-only revision; do not change ZERO's branch under this order.

### 5.3 ZERO runner evidence

Both runner jobs completed successfully, with 78/78 official regression and 16/16 structural audit according to the report. Artifact records were independently confirmed:

- [Ubuntu 22.04 artifact 17353625079](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594780619/artifacts/17353625079)
- [Ubuntu 24.04 artifact 17352869545](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594780619/artifacts/17352869545)

**Cross-review conclusion:** ZERO's main classifications are well-supported. A-014 requires vocabulary and scope correction as described. The overall “FAIL TO CONFORM TO V0.2 DESIGN CANDIDATE” is a design-conformance judgment, not a statement that every V0.1 runtime operation is vulnerable.

---

## 6. Independent technical review — Chief repair candidates

**Reviewed material:** latest Issue #161 technical candidate comments on Immutable JSON Bytes, Bounded Detached Snapshot, Cooperative Lock, Streaming Parser, Resource Budget, and Canonicalization Profile. These remain **DESIGN CANDIDATE / NOT ADOPTED / NOT IMPLEMENTED**. This review does not approve implementation or change engineering authority.

### 6.1 Immutable JSON Bytes

**Assessment: PARTIAL — preferred canonical ingress, but immutability is not source authenticity or capture atomicity.**

Strengths:
- Exact built-in immutable `bytes` removes post-entry mutation of the byte sequence.
- A raw-byte length check before parsing avoids parser work on over-limit input.
- It removes the nested mutable-reference TOCTOU path demonstrated by F01, provided the exact bytes are the sole input to validation, canonicalization and hashing.

Risks / required clarifications:
1. A byte cap inside the function cannot recover memory already spent constructing a huge bytes object. A streaming upstream reader must enforce the cap while receiving, before unbounded buffering.
2. If an adapter converts a mutable bytearray/memoryview into bytes while another actor mutates the source, the capture itself needs a documented synchronization contract. Do not infer an atomic source snapshot merely because the resulting bytes are immutable.
3. Exact `bytes` says nothing about who supplied the bytes, whether the caller is authorized, or whether the bytes are fresh. Identity, grant and provenance remain separate Core responsibilities.
4. Parsing bytes into a mutable Python object and then validating one view while hashing another reintroduces a TOCTOU risk. The implementation must hash the exact validated canonical output, not re-read mutable source state.

Required tests: reject bytes subclasses and mutable buffers on the strict path; cap length before parser invocation; test adapter conversion under concurrent mutation; prove digest input equals the validated canonical byte sequence.

### 6.2 Bounded Detached Snapshot

**Assessment: PARTIAL — useful compatibility adapter, not a general atomic snapshot.**

Strengths:
- Exact built-in container checks reduce attacker-controlled subclass hooks.
- Incremental detached copying with pre-allocation accounting can avoid the current top-level shallow-copy-before-budget defect.
- Once the detached snapshot is complete, subsequent validation and hashing can operate on a stable private copy.

Risks / required clarifications:
1. Exact built-in dict/list remain mutable. Another thread may change values during traversal. A dict size change may raise during iteration, while same-size value replacement can yield a mixed-time snapshot.
2. A detached snapshot guarantees post-snapshot independence, not that all captured fields coexisted at one source instant.
3. Check container size, node budget, string budget and depth before appending or allocating the next detached item. A single upfront `len()` check is insufficient if the source can mutate concurrently.
4. Avoid hidden unbounded materialization such as `list(dict.items())`, `dict.copy()`, `deepcopy()`, or full-stack expansion before counters are checked.
5. The API must explicitly say whether it returns an “observed detached snapshot” or an atomic source snapshot. Those are different contracts.

Required tests: post-snapshot mutation, during-snapshot mutation, concurrent same-size value replacement, container growth/shrink, budget exhaustion at each nesting level, and peak-allocation measurements.

### 6.3 Cooperative Lock

**Assessment: PARTIAL — can support atomicity only as a shared caller contract; does not fix F02.**

- A lock is useful only if the caller and every writer/mutator use the same lock for the entire snapshot interval.
- A new private lock created inside the reader protects nothing against writers that do not share it.
- GIL, exact built-in types, or ordinary deepcopy are not substitutes for the shared lock contract.
- The system must define lock ownership, lock ordering, timeout/deadlock behavior, cancellation, and what happens when a writer bypasses the protocol.
- Holding a shared lock while parsing/canonicalizing/hashing a large object can increase contention. Prefer creating immutable bytes under a narrow shared critical section, then parsing outside the lock.

Required tests: same-lock writer/read coordination, bypassing writer, wrong-lock writer, timeout/deadlock path, and mutation attempted during the protected interval.

### 6.4 Streaming Parser

**Assessment: PARTIAL — appropriate if token budgets are enforced before materialization; “streaming” alone is not a guarantee.**

Required properties:
- Enforce raw bytes, nesting depth, token count, aggregate string characters, individual token bytes, numeric digit/exponent bounds, and per-container item counts during tokenization.
- Detect duplicate object keys before a normal dict overwrites them.
- Reject invalid Unicode/surrogates and non-finite numbers according to a versioned profile.
- Stop immediately when a budget is exceeded; do not build the full object tree first and only then walk it.
- Pin parser package/version and include adversarial parser regression vectors.

Potential hidden gap:
- A standard `json.loads()` followed by a tree walk is not token-streaming budget enforcement. An `object_pairs_hook` may detect duplicates but receives an already materialized list of pairs; that does not prove the duplicate was rejected before all related allocation.
- Even a streaming parser may need to buffer object members for canonical key ordering. Sorting keys and emitting canonical JSON can recreate substantial memory use. The canonical writer must have its own bounded buffering/output budget.
- Parser exceptions and diagnostics must be bounded and must not echo entire attacker-controlled tokens.

Required tests: duplicate keys at every depth, giant numeric tokens, deeply nested arrays/objects, very wide objects, malformed Unicode, truncated streams, and memory/time ceilings at the exact rejection point.

### 6.5 Resource Budget

**Assessment: PARTIAL — the proposed dimensions are good; operational semantics and accounting order remain to be frozen.**

Keep budgets distinct:
- `MAX_INPUT_BYTES`: checked while receiving or before parse.
- `MAX_DEPTH`: checked before descending/materializing the next node.
- `MAX_NODES`: define whether root, container, key, and scalar value each count.
- `MAX_STRING_CHARS`: define Unicode code-point counting and whether keys and values share one aggregate budget.
- `MAX_TOKEN_BYTES`: bound long string/number tokens before materialization.
- `MAX_CANONICAL_BYTES`: checked before each writer append, not after constructing a complete output buffer.
- `MAX_DIAGNOSTIC_BYTES`: bound error text and avoid attacker-controlled `repr`, sorting, or joining of huge key sets.

Additional gaps:
- Define per-request and cumulative budgets across parse, snapshot, canonicalization, and digest phases.
- Define CPU/time or work-unit limits; node count alone does not bound all parser or sorting costs.
- Define integer digits, float exponent and conversion costs.
- Record observed input bytes, token/node counts, peak memory, elapsed time, and exact rejection point in tests.
- Ensure an exception path does not allocate an unbounded diagnostic while reporting that a budget was exceeded.

A budget checked after the expensive operation does not constrain that operation. This is the central F02 lesson.

### 6.6 Canonicalization Profile

**Assessment: PARTIAL — versioned profile is necessary; profile semantics must be explicit before adoption.**

- V0.1's `json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)` behavior must not be silently relabelled RFC 8785/JCS.
- A new profile needs a unique ID/version, frozen parser/canonicalizer behavior, and cross-platform golden vectors.
- Specify duplicate-key policy, object-key ordering, integer limits, floating-point domain/format, exponent bounds, `-0` / `-0.0`, NaN/Infinity, Unicode validity, surrogate handling, escaping, and whether any normalization occurs.
- Do not silently Unicode-normalize strings or keys; normalization can change identity and create collisions unless expressly specified.
- If adopting RFC 8785/JCS, test its exact UTF-16 key ordering and ECMAScript-compatible number serialization; Python's default JSON sort/number formatting must not be assumed equivalent.
- Bind the canonicalization profile ID/version and digest algorithm to the envelope. A V0.1 digest and a new-profile digest must never be compared as if they were produced under the same rules.
- Unknown profile IDs must be rejected or marked unverifiable; migration must preserve the original profile identity.

### 6.7 Integrated repair direction and residual unknowns

The strongest current direction is:
1. Immutable bounded bytes as the authoritative canonical ingress.
2. A pinned parser that enforces token/resource limits before materializing unbounded structures.
3. A bounded canonical writer with a separately enforced output cap.
4. A versioned canonicalization profile with golden vectors.
5. Object API retained only as a constrained adapter, with explicit observed-snapshot semantics or a genuinely shared cooperative-lock contract.
6. No assumption that a lock repairs pre-budget allocation; F02 requires accounting before allocation.

Still UNKNOWN / NOT SELECTED:
- Parser implementation and version.
- Numeric and Unicode profile details.
- Actual numeric values for all resource limits.
- Whether the object adapter remains supported or is deprecated.
- How caller-held lock ownership will be proven/enforced.
- Cross-version migration and digest coexistence policy.
- End-to-end memory amplification and CPU ceilings.

No proposed repair has been implemented or tested by this seat. F01/F02 remain open against the frozen PR #186 source.

---

## 7. Consolidated findings and verdicts

| Finding | Result | Evidence / limit |
|---|---|---|
| O2-RUN-22 | PASS | Ubuntu 22.04.5 / Python 3.12.16; 78 + 7 tests; compile; four blobs before/after; artifact. |
| O2-RUN-24 | PASS | Ubuntu 24.04.5 / Python 3.12.16; 78 + 7 tests; compile; four blobs before/after; artifact. |
| SISO-001 | NOT IMPLEMENTED | No fixture allowlist lookup API in pinned V0.1. |
| SISO-002 | NOT IMPLEMENTED | No allowlist enforcement path to test. |
| SISO-003 | NOT TESTABLE | No real Actor/source resolver or reader path; real source access out of scope. |
| SISO-004 | PARTIAL | URI-like values fail to match the caller-supplied in-memory catalog; not a general URI sandbox proof. |
| SISO-005 | PARTIAL | AST static import/call scan only; no dynamic proof against indirect/runtime side effects. |
| SISO-006 | NOT IMPLEMENTED / NOT TESTABLE | No export API; preserve the old descriptor-read observation separately. |
| SISO-007 | PARTIAL | Path/URI-like IDs do not dereference in tested in-memory path; open spy is narrow, not a full filesystem sandbox proof. |
| P94-F01 | FAIL (security invariant) | Deterministic post-validation nested mutation reaches serialization; real concurrent reachability UNKNOWN. |
| P94-F02 | FAIL (pre-budget allocation invariant) | Top-level shallow copy precedes node budget; production DoS impact not established. |
| P94-Increment-019 | PASS (tested cases only) | Five characterization tests include three narrow hostile-input cases; no universal claim. |
| ZERO-A-001/002/005/006/007/008/009/010-S/013 | NOT IMPLEMENTED | Supported by pinned schema/module structure. |
| ZERO-A-003/004/011/012/015 | PARTIAL | Existing V0.1 portions exist; V0.2 contract remains incomplete. |
| ZERO-A-010-R | NOT TESTABLE | CHAT ONLY / real-source path out of scope. |
| ZERO-A-014 | PARTIAL (static scope only) | “MATCH” is not an allowed verdict label; deployment/Host isolation remains NOT TESTABLE. |
| Chief repair candidates | PARTIAL | Sound direction with material open design choices; NOT ADOPTED and NOT IMPLEMENTED. |

## 8. Final GH-001 seat judgment

**Overall: INCONCLUSIVE for complete E3 security acceptance.**

Reason:
- The exact required dual-runner execution is complete and PASS.
- SISO-001/002 remain NOT IMPLEMENTED; SISO-003 and export-side SISO-006 remain NOT TESTABLE.
- SISO-004/005/007 only establish narrow static/in-memory observations, not a complete isolation boundary.
- PARALLAX F01 and F02 security invariants remain FAIL against the frozen V0.1 source.
- ZERO's V0.2 structural gap classifications are broadly sound, with A-014 requiring correction.
- Chief repair candidates remain design-only; they have not been implemented or independently verified.

This is not a whole-product rejection or acceptance. It is the seat's evidence-bounded conclusion against the exact pinned source and current test scope.

## 9. Scope and authority compliance

- Only GH-001's branch and PR #95 were modified.
- No LIHUAISYS MAIN, PR #185, PR #186, PR #93, or PR #94 files/branches were changed.
- No PR was merged.
- No Core Integration or Host Binding was performed.
- No deployment or formal acceptance is claimed.
- PARALLAX and ZERO reports were read only after their independent reports were published; their findings were reviewed, not copied as GH-001 test results.
- Original GH-001 tests and historical report remain preserved. This file is the new correction and cross-review record.

**End of Order 002 seat report.**
