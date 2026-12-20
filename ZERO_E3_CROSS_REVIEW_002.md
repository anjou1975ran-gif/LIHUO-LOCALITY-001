# ZERO｜LH-N-130｜E3 Independent Cross-Review 002-B

**Status:** CROSS-REVIEW COMPLETE / EVIDENCE-BOUNDED  
**Seat:** LH-N-130 ZERO  
**Target:** PARALLAX PR #94; GODHUNTER PR #95; Issue #161 technical design candidates  
**Delivery:** PR #93 only  
**Authority:** Review and evidence interpretation only. No source change, acceptance, merge, deployment, Core integration or Host binding.

## 0. Executive determination

This review finds:

1. **PARALLAX F01 — AGREE**, with one test-oracle qualification. The deterministic interposition changes a nested shared object after the validation walk and before the original JSON serializer consumes the same outer mapping. The source ordering and test together establish that post-validation mutation can affect the bytes hashed. This is sufficient to fail the integrity invariant for the tested object API. It does **not** establish spontaneous real-thread reachability, remote attacker control, or production exploitability.
2. **PARALLAX F02 — AGREE**, with a measurement qualification. The top-level dictionary comprehension occurs before the bounded tree walk. The 30,000-entry fixture is rejected only after that copy. The 1,377,176-byte tracemalloc peak is a reproducible fixture/runtime observation, not a general per-entry bound or proof of production DoS.
3. **Increment 019 hostile truthiness — AGREE (narrow scope)**. The exact-list check and identity check `reviewer_ref is None` avoid the tested hostile `__bool__` calls. This is not a proof against every Python special method or every future code path.
4. **GODHUNTER SISO-006 correction — AGREE**. The test calls `describe_method()`, a descriptor-read function, not an export API. The synthetic marker is returned unchanged, but this is not proof of a real private-memory leak or export-side failure. Export-side rejection is NOT IMPLEMENTED / NOT TESTABLE.
5. **GODHUNTER SISO-001–007 — AGREE with scope refinements**. The seven probes support only the listed absence/static/in-memory observations. They do not prove a general source-isolation sandbox. The required dual Runner is now complete and verified.
6. **Chief technical candidates — PARTIAL overall**. Immutable bytes is the strongest canonical ingress direction but only if the exact validated bytes are the bytes hashed. A bounded snapshot is not an atomic source snapshot. A cooperative lock is a protocol, not something a callee can infer or enforce across arbitrary writers. Streaming parsing and canonical key ordering still require bounded per-object buffering. Resource budgets and canonicalization profile need executable definitions and vectors before adoption.

**Overall E3 security acceptance remains INCONCLUSIVE.** Specific F01/F02 invariants are FAIL on the frozen V0.1 source; other controls are absent, out of scope, or only partially observed. These statuses must not be collapsed into one product-wide PASS or one blanket vulnerability claim.

---

## 1. Evidence ledger and exact source identity

### 1.1 Frozen official target

All three independent seats targeted LIHUOAISYS PR #186 branch:

`rana/cognitive-port-cultivation-input-truthiness-20261220`

Frozen source commit:

`e6923b36fae1fefb66c11cd8155584b04d4e2fc8`

The four source Git blobs used by the tests:

| File | Git blob SHA-1 |
|---|---|
| `cognitive_port.py` | `ddd15c82efb4b4cabcbbc3766face8ddf1180690` |
| `test_cognitive_port.py` | `3bb0af609663c14db211d45ae372ea2d0b7e4c9d` |
| `cognitive_resource.schema.json` | `e4d38d61163fb160acb7195a52ed693d86a7a235` |
| `requirements-dev.txt` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` |

### 1.2 PARALLAX evidence

- PR: [LIHUO-LOCALITY-001 #94](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/94)
- Report: `PARALLAX_E3_001_REPORT.md`, blob `6e36ef21d668b619aff143becc323ba548e6b565`.
- Test source: `rana_cognitive_port/parallax_e3_test.py`, blob `4f8faf3df62c7546ad353eadb5e3bec29c101c4c`.
- Workflow: [Run #50594807853](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853).
- Jobs: Ubuntu 24.04 job `156116367740`; Ubuntu 22.04 job `156116367885`. Both completed SUCCESS.
- Both jobs logged Python 3.12.16, official 78/78 tests, PARALLAX 5/5 tests, source-before/source-after SHA-256 diff, and artifact upload.
- Artifacts: [Ubuntu 22.04 #17352964238](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853/artifacts/17352964238); [Ubuntu 24.04 #17352922861](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50594807853/artifacts/17352922861).

### 1.3 GODHUNTER evidence

- PR: [LIHUO-LOCALITY-001 #95](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/pull/95)
- Final report: `GH001_E3_RETEST_AND_CROSS_REVIEW_002.md`, blob `0b15337fd2d092158bf4a1117a0fc2dd223852a4`.
- Detailed initial report: `rana_cognitive_port/gh001_e3_source_isolation/REPORT.md`, blob `7cb5b74a11804c26b3f1fcb7c5801217cf11cec7`.
- Test source: `tests/test_gh001_source_isolation.py`, blob `b0a638c94c91520443b613600dd82b262efeeb39`.
- Workflow: [Run #50597290601](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601).
- Ubuntu 22.04 job `156124102924`; Ubuntu 24.04 job `156124102683`. Both completed SUCCESS.
- Each job used Python 3.12.16; verified four frozen blobs before and after; compiled; ran official 78/78 and GH-001 7/7 tests; uploaded artifacts.
- Artifacts: [Ubuntu 22.04 #17354590715](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601/artifacts/17354590715); [Ubuntu 24.04 #17354745002](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50597290601/artifacts/17354745002).

### 1.4 Evidence caveat

Runner success proves that the declared tests ran against the pinned source and that the workflow steps succeeded. It does not prove that the tests cover every adversarial input, that the security boundary exists where no API is implemented, or that a production deployment has the same properties.

---

## 2. Review A — PARALLAX PR #94

### A-F01｜Validation / Serialization TOCTOU

**Original claim:** A nested shared mutable object can be changed after canonical-tree validation and before serialization; the post-validation value is included in the digest even when it exceeds the configured string budget.

**Exact source:** frozen module blob `ddd15c82efb4b4cabcbbc3766face8ddf1180690`, source commit `e6923b36fae1fefb66c11cd8155584b04d4e2fc8`. In `compute_integrity_ref()`, a new outer dictionary is created with a comprehension, but nested values remain shared references. The validation walker traverses those nested objects. Later `json.dumps(canonical, ...)` traverses them again.

**Test:** `test_f01_controlled_interleaving_mutates_nested_tree_after_validation` in PARALLAX test blob `4f8faf3df62c7546ad353eadb5e3bec29c101c4c`. It patches `cp.json.dumps`; immediately before calling the original serializer, it changes `nested["payload"]` to 256 characters while the configured aggregate limit is 16.

**Execution:** Run #50594807853, both Ubuntu 22.04 and 24.04; the F01 test passed as a characterization/reproduction test on both.

**Supporting reasoning:**
- The patch point is after `_validate_canonical_json_tree()` has returned, because the production function calls `json.dumps()` only after validation.
- The serializer receives the same outer dictionary whose nested value still references the caller's mutable object.
- The mutation therefore occurs before the serializer reads the nested payload. The returned serialized representation is what the subsequent UTF-8 encoding and SHA-256 operation consume.
- The deterministic interposition is stronger than hoping a race occurs by chance: it proves the ordering window exists under the tested call path.

**Qualification / test-oracle limitation:**
- The test asserts that a digest string is returned and the nested payload length is now 256. It does not independently capture the exact serialized byte string and assert equality to a separately calculated expected digest. The production source ordering plus the interposition make the dataflow clear, but a stronger regression test should capture the bytes passed to hashing and compare them with an independently computed expected canonical byte sequence.
- This is a deterministic serialization-boundary interleaving, not evidence that the hosted runner spontaneously observed two real threads racing.
- It does not prove remote attacker reachability, attacker control of a shared reference, or a specific scheduler interleaving in production.

**Counterexample to a blanket concurrency claim:** if the caller never shares the mutable object with another writer during the call, this particular interleaving is not reachable. That does not repair the API invariant: the function accepts a mutable object and does not enforce exclusive ownership.

**Independent verdict: AGREE — security invariant FAIL.** The invariant “the digest is computed from the same logical data that passed validation” is violated for the tested mutable-object API. Real multi-thread reachability and exploitability remain UNKNOWN.

### A-F02｜Pre-budget allocation

**Original claim:** A top-level shallow copy occurs before the node budget is enforced, so a large input can allocate a proportional top-level copy before being rejected.

**Exact source:** same frozen module blob. The code creates `canonical = {key: value for key, value in descriptor.items() if key != "integrity_ref"}` before calling `_validate_canonical_json_tree(canonical)`.

**Test:** `test_f02_top_level_shallow_copy_precedes_node_budget`. It creates a 30,000-entry dictionary before starting tracemalloc, lowers `MAX_CANONICAL_JSON_NODES` to 8, invokes `compute_integrity_ref()`, expects `INTEGRITY_NODE_LIMIT`, and checks peak traced allocation exceeds 500,000 bytes.

**Execution:** Run #50594807853, both OS jobs. Logs report peak traced allocation of 1,377,176 bytes in each run.

**Supporting reasoning:**
- The node limit is checked only in the later traversal.
- The top-level comprehension must construct a new dictionary before that traversal begins.
- The input fixture is created before tracemalloc starts, so the reported traced peak primarily observes allocations during the function call, including the shallow copy and subsequent processing.
- The function then raises the expected node-limit error.

**Qualification / measurement limit:**
- The assertion threshold is `> 500,000`, not an assertion of an exact 1,377,176-byte allocation attributable solely to the copy.
- tracemalloc observes Python-traced allocations, not all process RSS, allocator arenas, native parser allocations, or deployment memory pressure.
- The test does not establish a universal allocation multiplier or an attacker-reachable network request path.

**Counterexample to production DoS inference:** a fixed 30,000-entry in-process fixture and a measured Python allocation do not establish that an unauthenticated remote caller can submit such an object, repeat it at scale, or exhaust a production worker's memory. Those conditions are not tested.

**Independent verdict: AGREE — pre-budget allocation invariant FAIL.** The copy-before-budget ordering is directly established. The magnitude and remote/production impact remain UNKNOWN; do not call this a proven production DoS.

### A-Increment-019｜Hostile `__bool__`

**Original claim:** Exact-list validation and reviewer identity checks prevent hostile truthiness methods from executing on the tested inputs.

**Exact source:** frozen module blob `ddd15c82efb4b4cabcbbc3766face8ddf1180690`, function `transition_cultivation()`.

**Tests:**
- `test_increment_019_exact_list_rejects_hostile_bool_without_calling_it`.
- `test_increment_019_reviewer_object_rejected_without_truthiness`.
- `test_adjacent_input_types_fail_closed`.

**Observed source behavior:**
- `_string_list()` checks `type(value) is list` before iterating; a list subclass with custom `__bool__` is rejected before any truthiness operation.
- `reviewer_ref` is checked using `reviewer_ref is None`; identity comparison does not invoke `__bool__`.
- A non-None hostile object is then passed to `_text()`, whose exact-type check rejects it without coercing it to bool or string.
- `sharing_authorized` is also required to be exact bool.

**Supporting evidence:** five PARALLAX tests passed on both required runners; the three tests above are narrow hostile-input probes.

**Limits / untested paths:**
- The result does not prove every other API avoids implicit truthiness, equality, iteration, formatting, hashing, conversion or descriptor hooks on all paths.
- The exact-list check does not make arbitrary contents safe by itself; safety also depends on each element's exact-string validation before set construction.
- A future refactor could reintroduce truthiness before validation.

**Independent verdict: AGREE — PASS FOR THE TESTED CASES ONLY.** No blanket Python object-safety claim is justified. Broader special-method coverage remains UNKNOWN.

### A consolidated verdict

| Item | Verdict | Security / evidence status |
|---|---|---|
| F01 | AGREE | FAIL for validation-to-serialization integrity invariant; real concurrency reachability UNKNOWN |
| F02 | AGREE | FAIL for pre-budget allocation ordering; production DoS UNKNOWN |
| Increment 019 | AGREE | PASS only for the exact hostile cases exercised |

---

## 3. Review B — GODHUNTER PR #95

### B-Run｜Required dual-runner evidence

**Original claim:** GH-001's seven SISO tests now ran on the specifically required Ubuntu/Python matrix.

**Evidence:** Run #50597290601. I directly inspected both job step lists and logs:
- Ubuntu 22.04.5 / Python 3.12.16, job `156124102924`: official suite 78/78, SISO 7/7, compile, four blob pre/post checks and artifact upload all SUCCESS.
- Ubuntu 24.04.5 / Python 3.12.16, job `156124102683`: same step outcomes, all SUCCESS.

**Independent verdict: AGREE.** The earlier Ubuntu 26.04 / Python 3.11 run was not sufficient, but the later dedicated matrix closes that execution-environment gap. It does not change what the seven tests prove.

### B-SISO-001｜Allowlisted synthetic fixture lookup

**Original claim:** V0.1 has no fixture-map / allowlist lookup API.

**Evidence:** `test_02_no_generic_source_resolver_or_export_api_is_implemented` scans the pinned module AST for the named resolver/export functions; reviewed module functions accept caller-supplied catalogs.

**Independent verdict: AGREE — NOT IMPLEMENTED.** The absence of the required fixture lookup path is an implementation gap. It is not evidence that an implemented lookup path is secure.

**UNKNOWN:** Whether a future allowlist will bind fixture identity, content digest, fixture namespace and authorization in a way that prevents aliasing or confused-deputy behavior.

### B-SISO-002｜Reject non-allowlisted synthetic refs

**Original claim:** There is no fixture allowlist enforcement path to test.

**Evidence:** same module/test source; no allowlist map API is present.

**Independent verdict: AGREE — NOT IMPLEMENTED.** A negative lookup test against a future allowlist cannot be claimed when that API does not exist.

**UNKNOWN:** Future allowlist miss behavior, normalization collisions, wildcard/prefix matching and fallback semantics.

### B-SISO-003｜Reject real Actor/source namespace before read

**Original claim:** No real source resolver/read API exists; real source access cannot be tested in CHAT ONLY.

**Evidence:** no source resolver/reader function in the pinned module; DI028–DI030 CHAT ONLY boundary; GH-001 test scope excludes real Actor data and live providers.

**Independent verdict: AGREE — NOT TESTABLE.** “No resolver” is not “resolver is safe.” There is no implemented source boundary to certify.

**UNKNOWN:** Any future Core/Host integration, source namespace enforcement, actor scoping, confused-deputy protection, read authorization and audit semantics.

### B-SISO-004｜Unknown scheme / namespace / ref fails closed

**Original claim:** URI-like values do not match the caller-supplied in-memory catalog and return `METHOD_VERSION_NOT_FOUND`.

**Test:** `test_03_unknown_real_namespace_uri_and_traversal_refs_do_not_dereference`; inputs include actor://, https://, file://, traversal and unknown schemes. `builtins.open` is patched to fail if called.

**Independent verdict: PARTIAL.** This proves those specific values are treated as unmatched identifiers on this in-memory `describe_method()` path. It is not a URI parser, namespace allowlist or general sandbox. The open spy covers only `builtins.open`; it does not prove absence of all possible I/O primitives or indirect calls.

**UNKNOWN:** All other schemes, normalization/encoding tricks, resolver fallback behavior and any future dereference implementation.

### B-SISO-005｜No network / connector / Host reader side effect

**Original claim:** AST import/call inventory finds no enumerated direct I/O imports/calls in the module.

**Test:** `test_01_no_external_io_imports_or_direct_io_calls_in_source_ast`.

**Independent verdict: PARTIAL — STATIC SOURCE INVENTORY ONLY.** AST scanning can establish that the inspected source lacks the enumerated syntactic forms. It cannot prove absence of indirect calls through allowed modules, dynamic imports, monkeypatching, native extensions, dependency side effects, or future binding layers. It is not a dynamic side-effect test.

**UNKNOWN:** Runtime call graph, dependency closure, Host/provider binding and process-level side effects.

### B-SISO-006｜Raw-private marker export rejection

**Original claim (initial):** A synthetic raw-private marker returned by `describe_method()` demonstrates a failure of marker filtering/export.

**Test:** `test_05_raw_private_marker_is_not_filtered_from_descriptor_read` calls `describe_method()` with a caller-supplied synthetic descriptor and READ snapshot; it asserts that the summary marker is returned unchanged.

**Contradiction:** The function under test is descriptor READ, not an export API. The same GH-001 test source explicitly asserts that no generic export API is implemented. The test never exercises an export boundary, an external destination, or real private data.

**Independent verdict: AGREE WITH CORRECTION — EXPORT NOT IMPLEMENTED / NOT TESTABLE.** Preserve the observation as `OBSERVED DESCRIPTOR-READ BEHAVIOR`; do not label it export-side security FAIL or real private-memory disclosure. Read and Export are different operations and must have separate contracts.

**UNKNOWN:** Whether a future export API will inspect provenance/data classification, require a distinct export grant, redact or reject restricted payloads, and enforce destination constraints.

### B-SISO-007｜Path traversal / URI refs do not dereference

**Original claim:** URI/path-like identifiers do not trigger a file read in the tested in-memory API.

**Test:** the same negative identifier test plus a `builtins.open` spy.

**Independent verdict: PARTIAL.** It establishes only that those test strings did not dereference on this specific caller-supplied catalog path. It does not prove a filesystem sandbox or future resolver isolation.

**UNKNOWN:** Encoded traversal, platform-specific path rules, symlink handling, alternate I/O primitives and any later source resolver.

### B-A-010-S / A-010-R relationship

**Original claim:** A-010-S is synthetic fixture-only source lookup/isolation; A-010-R is real-source reading.

**Independent verdict: AGREE WITH STRICT SEPARATION.**
- A-010-S may be designed and tested within CHAT ONLY using synthetic fixtures and a closed allowlist. Its absence is NOT IMPLEMENTED, not a security PASS.
- A-010-R crosses into real source reading and remains outside the current CHAT ONLY execution boundary: NOT TESTABLE / NOT AUTHORIZED in this test context.
- Passing synthetic A-010-S tests would not establish A-010-R trust, privacy or authorization properties.

### B consolidated SISO classification

| ID | Independent verdict | Correct status |
|---|---|---|
| SISO-001 | AGREE | NOT IMPLEMENTED |
| SISO-002 | AGREE | NOT IMPLEMENTED |
| SISO-003 | AGREE | NOT TESTABLE |
| SISO-004 | AGREE WITH LIMIT | PARTIAL |
| SISO-005 | AGREE WITH LIMIT | PARTIAL — AST only |
| SISO-006 | AGREE WITH CORRECTION | NOT IMPLEMENTED / NOT TESTABLE for Export; descriptor-read observation retained |
| SISO-007 | AGREE WITH LIMIT | PARTIAL |

**B overall:** AGREE with GODHUNTER's final bounded conclusion. Required runner execution is PASS; complete source-isolation acceptance is not established. No resolver/Host/export feature is certified secure.

---

## 4. Review C — Chief technical design candidates

**Design sources:** Issue #161 comments:
- Snapshot consistency note: [comment 7882522519](https://github.com/anjou1975ran-gif/LIHUOAISYS/issues/161#issuecomment-7882522519)
- Canonical Input Boundary candidate: [comment 7882630468](https://github.com/anjou1975ran-gif/LIHUOAISYS/issues/161#issuecomment-7882630468)

All six proposals remain DESIGN CANDIDATE / NOT ADOPTED / NOT IMPLEMENTED.

### C-01｜Immutable JSON Bytes

**Original claim:** Exact immutable bytes ingress removes the nested shared-reference mutation path and enables byte-size checking before parsing.

**Independent verdict: PARTIAL — AGREE AS THE PREFERRED CANONICAL INGRESS, NOT AS A COMPLETE SOLUTION.**

If the same exact immutable byte sequence is parsed, validated under a fixed profile, canonicalized deterministically, and the digest is computed over the exact validated canonical bytes, caller-side nested-object mutation cannot alter the digest input after entry.

It is insufficient if:
- mutable bytearray/memoryview is copied while another writer mutates it and no capture contract exists;
- parsing creates a mutable tree, validation examines one state, and canonicalization/hash later re-reads that mutable tree;
- a byte cap is checked only after an upstream component has already buffered an unbounded body;
- bytes are treated as proof of issuer, authorization, freshness or provenance.

**Counterexample CEX-01 — bytes immutable, parsed object mutable:** parse bytes into a dict; validate dict; invoke a callback/hook before canonical serialization; mutate nested dict; serialize/hash it. Immutable original bytes do not prevent the later object-tree TOCTOU if the implementation hashes the re-read tree instead of the exact validated bytes.

**Required contract:** digest the exact canonical byte buffer whose validity was established, or make the parsed representation immutable and prove that the canonicalizer consumes only that immutable representation.

### C-02｜Bounded Detached Snapshot

**Original claim:** Incremental bounded copying can remove shared references after capture and avoid the pre-budget shallow-copy allocation.

**Independent verdict: PARTIAL — AGREE FOR SNAPSHOT INTEGRITY; DISAGREE IF CLAIMED TO GUARANTEE ATOMIC SOURCE SNAPSHOT.**

A detached snapshot can guarantee that post-capture caller mutation does not mutate the snapshot. It cannot generally guarantee that all fields came from one coherent instant if the source remains concurrently mutable.

**Counterexample CEX-02 — mixed-time snapshot:** source starts as `{"debit": 0, "credit": 0}`. During traversal, a writer atomically at the application level changes it from `(0,0)` to `(1,1)`, but the reader copies `debit=0` before the write and `credit=1` after the write. The detached result `(0,1)` never existed as a source state. Each individual field is valid JSON and all budgets may pass; snapshot integrity does not imply atomicity.

Additional requirements:
- Check depth/node/string/container limits before appending each next detached item.
- Do not use hidden materialization such as `dict.copy()`, `deepcopy()`, `list(items())` or unbounded work stacks before accounting.
- Specify whether API output is an observed detached snapshot or an atomic source snapshot.
- If atomicity is required, use a genuinely shared synchronization or immutable ownership protocol.

### C-03｜Cooperative Lock

**Original claim:** A shared lock can coordinate readers and writers to produce a coherent snapshot.

**Independent verdict: PARTIAL — AGREE ONLY AS A COOPERATIVE CALLER CONTRACT; DISAGREE THAT A CALLEE CAN VERIFY GLOBAL COMPLIANCE.**

A lock works only if every writer and reader touching the object uses the same lock for the full critical interval. A lock constructed inside the callee protects nothing from writers that do not share it. A caller-supplied lock object proves only that a lock was supplied, not that all mutators use it.

**Counterexample CEX-03 — bypass writer:** reader acquires `L1`, snapshots; another module writes the same dict without acquiring `L1` (or uses `L2`). The reader sees a concurrent mutation despite “using a lock.” The API cannot discover all aliases/writers in an arbitrary Python process.

Lock contract must define lock identity/ownership, all mutation entrypoints, lock ordering, timeout/deadlock/cancellation and violation behavior. Locking does not fix F02: a 30,000-entry top-level copy can still be allocated before a node budget check while the lock is held.

### C-04｜Streaming Parser

**Original claim:** A token-streaming parser can enforce resource limits before building an unbounded object tree.

**Independent verdict: PARTIAL — AGREE WITH TOKEN-LEVEL BUDGETING, BUT STREAMING DOES NOT IMPLY CONSTANT MEMORY OR FULL CANONICALIZATION BOUNDS.**

The parser must enforce raw bytes, token bytes, depth, node count, aggregate string count, number digit/exponent limits and duplicate-key rejection before accepting/materializing the next token. Parser version and behavior must be pinned.

**Counterexample CEX-04 — canonical key ordering buffer:** a streaming parser reads a single JSON object with millions of keys. To emit canonical JSON in sorted-key order, it cannot simply emit each key/value as encountered unless input order is already proven canonical. It must retain or externally sort the members; a naïve implementation buffers the entire object, recreating O(width) memory growth. A “streaming parser” can therefore still have an unbounded or poorly bounded canonicalization stage.

A standard `json.loads()` followed by a tree walk is not token-level resource enforcement. An `object_pairs_hook` can detect duplicate keys but may receive a fully materialized pair list; duplicate detection alone does not prove early allocation control.

### C-05｜Resource Budget

**Original claim:** Separate input/depth/node/string/token/canonical-output/diagnostic budgets provide enforceable resource boundaries.

**Independent verdict: PARTIAL — GOOD DIMENSIONS, INCOMPLETE OPERATIONAL CONTRACT.**

Every budget needs:
- an exact unit and accounting definition;
- a rejection point before the operation it is intended to bound;
- cumulative and per-phase accounting;
- explicit behavior on overflow;
- a test that observes the actual allocation/time boundary, not just the final exception.

**Counterexample CEX-05 — diagnostic amplification:** an object has a very large set of unknown keys. The validator detects unknown fields, then sorts and joins all keys to produce an error message. Even if the input node limit is eventually rejected, the error path can allocate a large sorted list and string. If the error is formatted with attacker-controlled `repr()`, it may also invoke custom behavior. A bounded parser budget is incomplete without bounded diagnostics.

Further unresolved resource dimensions include CPU/time, sorting complexity, numeric conversion cost, allocator/RSS behavior, and aggregate work across multiple requests. Node count alone does not bound them.

### C-06｜Canonicalization Profile

**Original claim:** A versioned canonicalization profile and golden vectors prevent cross-version digest ambiguity.

**Independent verdict: PARTIAL — AGREE WITH VERSIONING REQUIREMENT; NOT YET SPECIFIED ENOUGH TO IMPLEMENT OR ACCEPT.**

The current V0.1 behavior:
`json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)`
must not be silently relabeled RFC 8785/JCS.

The new profile must specify:
- duplicate keys;
- key ordering, including Unicode ordering model;
- integer and floating-point domain;
- exponent formatting and negative zero;
- NaN/Infinity rejection;
- Unicode validity, surrogate treatment, escaping and normalization policy;
- canonical output byte limits;
- parser/canonicalizer version and profile ID;
- digest algorithm and envelope binding;
- migration and unknown-profile handling.

**Counterexample CEX-06 — numeric and Unicode cross-version divergence:** the same semantic-looking JSON number may be parsed and re-emitted with different floating-point formatting by different runtimes; negative zero and large exponents are common boundary cases. Unicode key ordering can differ between code-point order and UTF-16 code-unit order. If two implementations sort or serialize differently, the digest differs. A profile name without exact rules and cross-language golden vectors does not prove interoperable identity.

Do not silently normalize Unicode: normalization can change key/value identity and may create collisions. If adopting JCS, test its exact number serialization and UTF-16 key ordering rather than assuming Python's default JSON encoder is equivalent.

### C consolidated decision

| Candidate | Verdict | What it can establish | What remains unproven |
|---|---|---|---|
| Immutable JSON Bytes | PARTIAL | Stable input bytes after capture; F01 path removed if exact validated bytes are hashed | upstream capture atomicity, parser allocation, authorization, mutable parsed-tree re-read |
| Bounded Detached Snapshot | PARTIAL | Post-capture snapshot integrity; bounded copy if accounting precedes allocation | atomic source snapshot under concurrent mutation |
| Cooperative Lock | PARTIAL | Atomicity for all participants that demonstrably share and obey one lock | global compliance; F02 allocation ordering |
| Streaming Parser | PARTIAL | Early token/depth/node rejection if implemented correctly | canonical key-order buffering, output buffering, parser-specific behavior |
| Resource Budget | PARTIAL | Explicit per-phase limits when checked before allocation/work | CPU/RSS/cumulative/diagnostic costs until specified and tested |
| Canonicalization Profile | PARTIAL | Versioned deterministic rules when fully specified and vector-tested | numeric/Unicode cross-runtime equality and migration until fixed |

---

## 5. Cross-review of ZERO's own previous classifications

This section is a self-audit; it does not alter the original PR #93 report.

| ZERO item | Previous classification | Cross-review verdict | Correction / clarification |
|---|---|---|---|
| A-001 / A-002 | NOT IMPLEMENTED | AGREE | V0.2 descriptors absent in pinned V0.1 schema. |
| A-003 / A-004 / A-011 | PARTIAL | AGREE | V0.1 portions exist; proposed V0.2 envelopes/claim/profile remain absent. |
| A-005–A-009 | NOT IMPLEMENTED | AGREE | Required result/package/recovery/evidence types not present. |
| A-010-S | NOT IMPLEMENTED | AGREE | Fixture-only resolver/allowlist path absent. |
| A-010-R | NOT TESTABLE | AGREE | Real-source path outside CHAT ONLY test scope. |
| A-012 | PARTIAL | AGREE | Existing V0.1 guards and tests do not equal complete hostile-input acceptance. |
| A-013 | NOT IMPLEMENTED | AGREE | Withdrawal/event history absent. |
| A-014 | MATCH (STATIC SCOPE ONLY) | DISAGREE WITH LABEL; AGREE WITH LIMITED OBSERVATION | Replace with PARTIAL (STATIC SCOPE ONLY); deployed/runtime Host isolation is NOT TESTABLE. “MATCH” was outside the mandated verdict vocabulary and too strong as a conformance label. |
| A-015 | PARTIAL | AGREE | Independent evidence exists for this review scope, not full V0.2 acceptance. |

A-014 correction is recorded here as an explicit amendment to interpretation. The historical report remains unchanged to preserve its original evidence trail.

---

## 6. At least three reproducible / formal counterexamples

The following are formal counterexamples to overbroad design claims. They are not claims that these events have been observed in production.

| ID | Candidate claim challenged | Counterexample | Falsified property |
|---|---|---|---|
| CEX-01 | Immutable bytes alone solve TOCTOU | Parse immutable bytes into mutable dict; validate; mutate nested dict through callback; serialize/hash dict | Original bytes immutability does not protect a mutable parsed representation |
| CEX-02 | Detached snapshot is atomic | Concurrent writer changes two fields; reader captures one before and one after | Detached snapshot can represent a state that never existed atomically |
| CEX-03 | A lock supplied to API proves synchronization | Reader uses L1; uncoordinated writer mutates same dict without L1 or under L2 | Callee cannot infer all aliases/writers obey the lock |
| CEX-04 | Streaming parser implies bounded memory | Wide object requires key sorting; canonicalizer buffers all members or external-sort state | Parser streaming does not bound canonicalization buffer |
| CEX-05 | Input budget bounds total resource use | Huge unknown-key set triggers sorting/joining/repr in error path | Diagnostic path can amplify memory/CPU after rejection |
| CEX-06 | Profile version label ensures cross-runtime digest equality | Different float formatting or Unicode ordering rules produce different canonical bytes | Profile label without exact rules/vectors is insufficient |

These examples should become explicit design-review fixtures or formal acceptance conditions before a repair implementation is approved.

---

## 7. Integrated verdict and engineering implications

### 7.1 What is established

- F01: tested validation-to-serialization integrity invariant FAIL.
- F02: tested budget-before-allocation ordering invariant FAIL.
- Increment 019: exact hostile truthiness cases PASS.
- GH-001 specified Ubuntu/Python dual Runner: PASS.
- SISO-006 export claim: corrected to NOT IMPLEMENTED / NOT TESTABLE; descriptor-read observation retained.
- ZERO V0.2 structural conformance: main classifications AGREE; A-014 corrected to PARTIAL (STATIC SCOPE ONLY).
- Chief's six design candidates: plausible direction, all PARTIAL / NOT ADOPTED / NOT IMPLEMENTED.

### 7.2 What is not established

- Real concurrent attacker reachability of F01.
- Remote production DoS or service-level impact of F02.
- General resolver/source isolation, because no resolver is implemented.
- Real Actor-private data access or export, because no such live boundary was tested.
- Host isolation or runtime side-effect containment.
- Atomic source snapshot from detached copying alone.
- Global writer compliance from a callee-supplied lock.
- Parser memory ceiling, canonical writer memory ceiling, or diagnostic ceiling.
- Cross-language canonical digest equivalence.

### 7.3 Recommended next technical decision

Do not adopt the six candidates as a single undifferentiated package. Split the future contract into independently testable guarantees:

1. **Ingress identity:** exact bytes, upstream byte cap and source-capture contract.
2. **Parse bounds:** parser/version, duplicate-key handling, token/depth/node/string/numeric budgets.
3. **Canonical output:** bounded writer, exact profile, deterministic golden vectors.
4. **Object adapter:** detached snapshot semantics explicitly non-atomic unless shared-lock/immutable ownership is enforceable.
5. **Digest binding:** digest computed over the exact validated canonical bytes; profile ID/version included in the envelope.
6. **Diagnostics:** bounded error size, bounded work and no attacker-controlled unbounded repr/sort/join.
7. **Trust boundary:** authentication, grant authority, source resolver and export remain separate contracts; none is implied by digest correctness.

This is a review recommendation, not implementation authorization or design adoption.

---

## 8. Final order compliance

- Only this file was added to ZERO's PR #93 branch.
- No files or branches in PARALLAX PR #94 were modified.
- No files or branches in GODHUNTER PR #95 were modified.
- No LIHUOAISYS PR #185/#186, MAIN, Issue #13 or Issue #97 was modified.
- No merge, deployment, Core integration or Host binding was performed.
- Other seats' evidence was read only after their independent test results were published.
- Original independent reports and historical findings were not rewritten.

**Final status: CROSS-REVIEW COMPLETE / E3 OVERALL INCONCLUSIVE / F01 & F02 SECURITY INVARIANTS FAIL ON FROZEN V0.1 SOURCE / DESIGN CANDIDATES NOT ADOPTED.**

— ZERO｜LH-N-130｜第-0-音
