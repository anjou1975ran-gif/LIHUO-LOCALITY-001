# GH001_REPAIR_CONTRACT_V02_ADVERSARIAL_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Task:** Independent V0.2 Contract Reverse Review  
**Authority:** LIHUOAISYS Issue #161 comment 7883262072  
**Baseline:** Repair Contract V0.2 comment 7883259474  
**Review status:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Independent PR:** LIHUO-LOCALITY-001 PR #97 (existing GH-001 review branch)

---

## 1. Executive decision

**Overall: PARTIAL — V0.2 is materially stronger than V0.1, but it is not yet a fully deterministic, independently machine-acceptable contract.**

The draft correctly improves the contract by separating raw bytes, raw token lexemes, decoded values, structure, work, output, memory and Host bounds; defining T0–T3 as causal events; distinguishing Snapshot Integrity from Atomic Source Snapshot; requiring exact validated bytes to match exact hash-input bytes; refusing to treat digest as provenance or authority; and preserving unresolved policy choices and historical V0.1 evidence.

However, eight contract-level defects remain:

1. **V02-GH-01 — Digest preimage ambiguity:** envelope fields are enumerated, but the exact byte string hashed and whether the digest covers the entire framed envelope or only canonical bytes is not normatively defined.
2. **V02-GH-02 — Parser allocation precedes duplicate-key rejection:** RC-03 permits duplicate rejection after pair/list allocation, while the draft does not define a pre-allocation per-member admission point.
3. **V02-GH-03 — OBSERVED_NON_ATOMIC marker is not an enforceable downstream type boundary:** a label alone cannot prevent dropping, forging or upgrading the marker.
4. **V02-GH-04 — Sort-work budget has no complete online stopping oracle:** the counted primitive, enforcement point and abort behavior are not defined.
5. **V02-GH-05 — Memory envelope evidence is underspecified for native allocations:** parser hooks and Python-level allocation tracing alone cannot establish process peak memory for native allocator activity, arenas, fragmentation or child processes.
6. **V02-GH-06 — First-N diagnostic work is not explicitly bounded:** retained output may be bounded while the implementation still scans every unknown key.
7. **V02-GH-07 — Budget composition/accounting is not uniquely defined:** overlapping limits have no normative accounting order or rule against double-counting/under-counting.
8. **V02-GH-08 — ACCEPT-path cumulative accounting lacks a mandatory event oracle:** accepted inputs also need evidence that every later append/materialization consumes the same monotonic budget and cannot reset or bypass it.

No source implementation was changed or run as if it implemented V0.2. This is a document-level adversarial review. Proposed oracles below are requirements for a future implementation, not claims of executed V0.2 test evidence.

## 2. G1–G7 clause-by-clause assessment

| Guarantee | Assessment | Clause basis | Reason |
|---|---|---|---|
| G1 Ingress Identity & Capture | **PARTIAL** | §G1.1–G1.5; RC-01/02 | Good separation of immutable bytes and bounded-copy adapter. Still needs exact definition of the upstream receive boundary, repeated/chunked read accounting and a single capture result. HOST proof remains distinct. |
| G2 Parse Bounds | **PARTIAL** | §G2; RC-03–05 | Units are clearer. Duplicate-key rejection before map acceptance is not rejection before pair allocation. Member admission timing and native allocation measurement remain open. |
| G3 Canonical Output & Ordering Bounds | **PARTIAL** | §G3.1–G3.6; RC-06/07 | Pre-append output counting and pre-materialization key budgets are correct. Sorting work lacks a specified counted primitive and mandatory online abort behavior. |
| G4 Canonicalization Semantics | **AGREE with decision gate; PARTIAL as a complete contract** | §G4; §6; RC-08/15 | Correctly prevents accidental JCS equivalence and unauthorized policy selection. Neither option is a selected complete profile; exact digest-envelope preimage remains ambiguous. |
| G5 Snapshot / Object Adapter Semantics | **PARTIAL** | §G5; lifecycle invariants 1–3; RC-02/09/10 | Separating observed snapshot from atomic snapshot is essential. A marker field alone cannot stop downstream semantic promotion; type integrity, propagation and prohibited consumers are missing. |
| G6 Bounded Diagnostics & Work | **PARTIAL** | §G6.1–G6.6; RC-12/13 | First-N is the right approach, but stop-at-N+1 semantics, scan budget, exact operation accounting and bounded key-validation order need to be explicit. |
| G7 Digest / Trust Separation & Envelope | **PARTIAL** | §G7; lifecycle invariants 5–6; RC-15 | Trust separation and legacy namespace are correct. Exact preimage, envelope serialization, digest self-reference exclusion, algorithm/domain framing and verification order are not fully specified. |

## 3. New or unresolved adversarial counterexamples

### V02-GH-01 — Digest preimage / envelope framing ambiguity

**Clause:** §G7; RC-15; lifecycle Profile-Binding Invariant.  
**Classification:** CONTRACT AMBIGUOUS.

**Preconditions**
- Two engineers implement the V0.2 envelope independently.
- Both include domain tag, envelope version, profile ID/version, profile-spec digest, hash algorithm ID, canonical byte length, canonical bytes and digest value.
- Profile and canonical bytes are otherwise identical.

**Counterexample**
- Implementation A computes H(canonical_bytes) and stores the digest beside envelope metadata.
- Implementation B computes H(domain_tag || framed_metadata || canonical_bytes).
- Both can claim to bind the listed fields at the envelope level; the text does not give a normative digest-preimage equation.
- The draft also does not normatively state which envelope fields are excluded from the preimage to avoid digest self-reference.

**Observable oracle**
- Specify one exact formula, with a named DigestPreimage byte grammar, field order, lengths, encodings and exclusions.
- A golden vector must show exact preimage bytes, exact envelope bytes and expected digest.
- Altering profile ID, version, spec digest, algorithm ID or canonical length must produce the specified verification result.

**Evidence layer:** CONTRACT / SOURCE / MULTI-RUNTIME.  
Listing fields to be bound is not equivalent to specifying which bytes the hash consumes.

### V02-GH-02 — Duplicate-key rejection may occur after pair allocation

**Clause:** §G2 duplicate-key policy and Parser allocation envelope; RC-03/05.  
**Classification:** PARTIAL / RESOURCE-ORDER GAP.

**Preconditions**
- Parser accepts raw JSON object members into an intermediate pair list.
- Duplicate detection occurs when converting that pair list into a map.
- Input is within MAX_INPUT_BYTES but contains many repeated keys and values.

**Counterexample**
- Parser allocates all key/value pair entries before discovering the duplicate.
- It then rejects before map acceptance, satisfying the literal RC-03 oracle.
- Peak memory and object allocation have already scaled with the duplicate-heavy object.

**Observable oracle**
- Instrument per-member parser admission, pair allocation, duplicate comparison and map acceptance as separate events.
- Prove MAX_OBJECT_MEMBERS admission occurs before allocation of member N+1, and prove raw token/key/value budgets before their corresponding allocation.
- Record duplicate rejection point and allocation count at rejection.
- If the parser cannot reject before pair allocation, explicitly rely on a measured allocation envelope and do not claim early duplicate-rejection resource bounds.

**Evidence layer:** PARSER SOURCE + RUNNER; deployed memory ceiling HOST-DEPENDENT.  
“Before object is accepted as a map” does not constrain allocation of the intermediate pair collection.

### V02-GH-03 — OBSERVED_NON_ATOMIC marker can be dropped or semantically upgraded

**Clause:** §G5 observed snapshot option; lifecycle Evidence-Layer and Same-Bytes invariants; RC-02/09/10.  
**Classification:** CONTRACT AMBIGUOUS / DOWNSTREAM TRUST GAP.

**Preconditions**
- G5 chooses bounded detached observed snapshot.
- A downstream consumer receives a value plus snapshot_semantics=OBSERVED_NON_ATOMIC.

**Counterexample**
- Consumer copies only the value and drops the marker.
- Another consumer reconstructs an envelope and labels the value atomic.
- A caller fabricates the marker without passing through the snapshot adapter.
- Both consumers can then treat a mixed-time observation as an atomic source state.

**Observable oracle**
- Define a non-forgeable or integrity-bound snapshot descriptor that travels with the value and is included in the envelope or authenticated within the trusted process boundary.
- Define which operations require ATOMIC_SOURCE_SNAPSHOT and must reject OBSERVED_NON_ATOMIC.
- Test marker stripping, marker forgery, serialization/deserialization, copy, cache, IPC and re-enveloping.
- If no technical enforcement exists, downgrade the property to DOCUMENTED METADATA ONLY; do not claim it prevents downstream semantic promotion.

**Evidence layer:** SOURCE for type/descriptor propagation; HOST/IPC for cross-process authenticity and enforcement.  
Naming a marker does not specify how it survives or constrains consumers.

### V02-GH-04 — Sort work counter has no defined online abort semantics

**Clause:** §G3.4; RC-07; Budget classes §1.2.  
**Classification:** CONTRACT AMBIGUOUS / ORACLE INCOMPLETE.

**Preconditions**
- Canonicalizer orders attacker-influenced object keys.
- Selected sort algorithm has data-dependent comparisons and temporary storage.

**Counterexample**
- Implementation A measures comparison count after sorting.
- Implementation B increments a counter during sorting but allows sorting to complete before checking the limit.
- Implementation C uses a different comparison primitive (Unicode code units, encoded byte comparisons, tuple comparisons) and counts one high-level comparison despite different byte/work costs.

All can report an “observable operation count”; only some enforce a pre-cost bound.

**Observable oracle**
- Specify the counted primitive and unit: key comparisons, code-unit/byte comparisons, bytes examined, swaps/moves, sort-buffer bytes, or a defined composite.
- Require the counter to be checked before each operation or bounded chunk and abort before the next operation would exceed budget.
- Specify cleanup and maximum partial-buffer state on abort.
- If no defensible hard CPU bound exists, classify only as WORK-BOUNDED / RUNNER-DEPENDENT, not CPU-bounded.

**Evidence layer:** SOURCE + RUNNER; hard CPU deadline HOST-DEPENDENT.  
“Define algorithm and comparison cost upper bound or observable operation count” does not force the count to be enforced while work is occurring.

### V02-GH-05 — Native parser memory can escape Python-level allocation evidence

**Clause:** §1.2 Memory bound; §G2 Parser allocation envelope; RC-05.  
**Classification:** ORACLE INCOMPLETE / MEASUREMENT SCOPE GAP.

**Preconditions**
- Parser performs tokenization or string decoding in native code or uses a native allocator.
- Tests use Python-level allocation instrumentation such as tracemalloc plus parser hooks.

**Counterexample**
- A large native allocation or allocator arena retention is not represented proportionally in tracemalloc.
- Test reports a low traced peak while process RSS/high-water memory is materially higher.
- A subprocess parser or decompressor can allocate outside the measured process.

**Observable oracle**
- Specify process boundary, child-process policy, allocator/runtime, RSS or OS high-water metric, cgroup/container memory events, sampling resolution and whether native allocations are included.
- Correlate parser event counters with process-level peak memory.
- State whether allocator retention/fragmentation is included.
- A finite corpus supports a measured envelope, not a mathematical worst-case proof unless a defensible allocation model and input-domain bound are supplied.

**Evidence layer:** RUNNER measurement; production quota and deployment configuration HOST-DEPENDENT.  
The draft says to specify allocator/platform, but RC-05 does not make process-level native-memory observation a mandatory acceptance field.

### V02-GH-06 — First-N diagnostics may still scan every unknown key

**Clause:** §G6.1–G6.3; RC-12.  
**Classification:** CONTRACT AMBIGUOUS / WORK-BOUND GAP.

**Preconditions**
- Input has more than N unknown fields.
- Diagnostic output retains at most N items.

**Counterexample**
- Implementation A stops scanning at N+1, emits a fixed “additional fields omitted” marker and rejects.
- Implementation B scans all keys, stores only N, counts every remaining key and emits the same output.
- Both satisfy first-N bounded accumulation and bounded output bytes; implementation B still performs O(total members) diagnostic work.

**Observable oracle**
- State whether scan stops at N+1 or continues under a separate explicit scan-work budget.
- If continuing, specify per-key work unit and prove MAX_OBJECT_MEMBERS was enforced before object allocation.
- Record visited-key count, retained-item count, output bytes, hash/equality calls and termination reason.
- Reject before any full unknown-key set, full sort or full join.

**Evidence layer:** SOURCE; object construction/parser memory may require PARSER SOURCE + RUNNER.  
First-N bounds retained state but not necessarily scan work.

### V02-GH-07 — Overlapping budget dimensions can be double-counted or bypassed

**Clause:** §1.2; §G1–G3; §5 resource limit decision gates; RC-01/04/06/07.  
**Classification:** CONTRACT AMBIGUOUS / ACCOUNTING GAP.

**Preconditions**
- One string key has raw JSON escape bytes, decoded code points, UTF-8 bytes and encoded canonical-key bytes.
- The same key may be counted by raw token, total token, decoded string, key bytes, encoded key and output budgets.

**Counterexample**
- Implementation A charges raw lexeme to token budget, decoded value to string budget, and encoded key buffer to sort budget.
- Implementation B charges only decoded UTF-8 bytes to a shared string counter and assumes it covers the other representations.
- Both may claim to enforce the named limits, but the actual resource model differs.
- Escaped or multibyte keys can have very different sizes in each representation.

**Observable oracle**
- Define each counter's exact byte domain, inclusion/exclusion rules, reset scope, aggregation scope and charge event.
- Provide a per-input accounting trace mapping each representation allocation/append to named budgets.
- Define whether counters are independent caps or share a total aggregate cap.
- Boundary vectors must include escaped ASCII, multibyte Unicode, surrogate rejection and keys whose encoded form is larger than the decoded form.

**Evidence layer:** SOURCE + PARSER SOURCE + RUNNER.  
Listing units is good, but does not define accounting relationships among them.

### V02-GH-08 — ACCEPT path can bypass or reset a budget after initial admission

**Clause:** §1.1 time invariant; §3 Budget-Before-Cost; RC-06/07/09/11.  
**Classification:** ORACLE INCOMPLETE.

**Preconditions**
- Input passes initial budget checks.
- Canonical writer emits multiple segments or ordering materializes several keys.
- A nested function or per-object loop creates a fresh local counter, or a later phase does not consume the earlier phase's remaining allowance.

**Counterexample**
- Each append is below MAX_CANONICAL_BYTES, but cumulative output exceeds it because the counter resets per object/member.
- Each key's encoded size is below MAX_KEY_BYTES, but aggregate sort buffer exceeds MAX_SORT_BUFFER_BYTES because nested objects each get a fresh local budget.
- Rejection-only tests pass; accepted multi-object inputs exceed aggregate limits.

**Observable oracle**
- Require a single monotonic budget ledger, or explicitly scoped child ledgers with parent reservation, for the whole operation.
- Instrument every allocation/append and show cumulative before/after counters.
- Test nested objects, repeated segments, multiple arrays/objects, rollback/error cleanup and re-entrant helper calls.
- Assert no counter reset can increase remaining budget without a new independently authorized operation.

**Evidence layer:** SOURCE + RUNNER.  
§1.1 says ACCEPT expansions must be controlled, but the RC matrix does not explicitly require cumulative ACCEPT-path traces or counter-reset adversarial tests.

## 4. RC-01–RC-15 independent oracle review

“PASS” below means the required observable proof is present in a future implementation, not that V0.2 has already passed.

| RC | Required PASS observation | Evidence class | V0.2 review |
|---|---|---|---|
| RC-01 | Exact input type gate and upstream/API byte counters; causal evidence that the relevant receive layer rejects before its first unbounded buffer/copy | SOURCE + HOST | **PARTIAL** — upstream boundary and chunk/retry accounting need exact definition; HOST proof cannot be inferred from SOURCE. |
| RC-02 | Exact immutable capture identity or bounded capture trace; controlled concurrent mutation; marker survives downstream handoffs | SOURCE; HOST for real ingress | **PARTIAL** — marker propagation/anti-forgery oracle missing (GH-03). |
| RC-03 | Raw duplicate-key fixture; parser member admission, pair allocation, duplicate detection and map acceptance separately observed | PARSER SOURCE | **PARTIAL** — map acceptance is not allocation; per-member admission needed (GH-02). |
| RC-04 | Every raw-token, decoded-string, numeric, depth/node/member counter observed before its constrained conversion/expansion | PARSER SOURCE | **PARTIAL** — counter domains are listed but composition/accounting is open (GH-07). |
| RC-05 | Parser/runtime pinned; native and Python allocations correlated to process peak; defined workload domain and measured envelope; HOST quota separate | SOURCE + RUNNER; HOST for deployment | **PARTIAL** — mandatory native/process metric and worst-case-vs-measured wording need tightening (GH-05). |
| RC-06 | Writer checks cumulative byte count before each append; no complete over-limit buffer; ACCEPT path proves cumulative monotonic ledger | SOURCE | **PARTIAL** — ACCEPT-path ledger and reset test need explicit requirement (GH-08). |
| RC-07 | All key/sort buffers admitted before materialization; defined comparison/work unit; counter aborts online before next over-budget operation | SOURCE + RUNNER | **PARTIAL** — online work enforcement not defined (GH-04). |
| RC-08 | Selected normative profile; exact canonical bytes, envelope preimage/bytes and digest agree across independent runtimes | SOURCE + MULTI-RUNTIME | **NOT TESTABLE until G4 decision**; profile decision gate is correct. |
| RC-09 | Exact byte sequence supplied to validation equals exact byte sequence supplied to hash, with immutable identity and no re-read | SOURCE | **PASS oracle direction is well stated**; add identity and content assertion, not only digest equality. |
| RC-10 | Deterministic mutation schedules distinguish detached snapshot, mixed-time observation, bypass writer and atomic snapshot; downstream cannot promote observed snapshot | SOURCE; HOST for multi-process | **PARTIAL** — downstream semantic enforcement missing (GH-03). |
| RC-11 | Instrumented event sequence proves every copy/materialization is preceded by corresponding budget decision; process memory is supporting evidence only | SOURCE + RUNNER | **PASS oracle direction**; ensure all allocations, not only top-level copy, are instrumented. |
| RC-12 | Bounded retained items/output and bounded scan/work; no full set/sort/join; exact visited-key count and no hostile hooks | SOURCE + RUNNER | **PARTIAL** — first-N stop/continue semantics missing (GH-06). |
| RC-13 | Instrument bool/repr/str/iter/hash/eq and every other permitted dynamic hook; none runs before rejection unless explicitly allowed | SOURCE | **PARTIAL** — “permitted range” requires a closed list and policy for mapping iteration and key comparison. |
| RC-14 | Exact commit/blob manifest before/after; artifact linked to job, runner image, interpreter and manifest; no source substitution | RUNNER | **AGREE** — clear and machine-checkable, subject to evidence retention. |
| RC-15 | Non-reusable profile/spec identity; exact envelope serialization and digest preimage; unknown profile UNVERIFIABLE; legacy namespace isolated | SOURCE + MULTI-RUNTIME | **PARTIAL / NOT TESTABLE before G4** — exact digest preimage is missing (GH-01). |

## 5. Semantic contradictions and undefined terms

1. **“Worst-case envelope” vs “measured envelope”:** §G2 asks for a reproducible worst-case envelope; §1.2 permits a measured envelope if a worst-case upper bound is not proven. These are different claims. Name the result PROVEN_UPPER_BOUND, MEASURED_ENVELOPE or UNKNOWN, with no promotion between them.
2. **Duplicate-key rejection timing:** “before map acceptance” is a semantic acceptance point, not necessarily a resource-safe rejection point. Define pair allocation and member admission.
3. **Snapshot marker semantics:** “explicit marker” and “prohibit downstream atomic claims” need an enforcement mechanism or must be downgraded to non-enforceable metadata.
4. **Work bound:** “aggregate work counter” and “comparison cost” lack a universal unit. Define a machine-countable operation model or call it an algorithmic work proxy rather than CPU bound.
5. **Digest envelope:** exact envelope encoding and digest preimage are missing; framing alone does not choose what is hashed.
6. **Budget scopes:** define operation-local, object-local, document-global and process/Host-global scopes, and whether child budgets reserve from parent budgets.
7. **Input receipt:** “upstream receive” can refer to proxy receipt, IPC frame receipt, Host body reader, application API or parser entry. Each boundary needs a named owner and separate byte counter.
8. **RC-13 hook closure:** “permitted range” is open-ended. A test cannot prove absence of prohibited dynamic behavior until allowed protocol methods and exact accepted built-in types are closed.
9. **Canonical profile decision and envelope decision are separate:** selecting JCS or LIHUO Profile does not define outer envelope serialization and hash preimage.
10. **Memory scope:** process RSS, cgroup memory, native allocator, subprocesses and retained arenas must be stated separately. A low Python heap trace cannot substitute.

## 6. Evidence-layer boundaries

| Claim | SOURCE-TESTABLE | RUNNER-DEPENDENT | HOST-DEPENDENT |
|---|---|---|---|
| Exact Python type gate / no object subclass hooks | Yes | Reproducibility | No, unless upstream adaptation is claimed |
| Parser token and member counters | If parser exposes pre-allocation hooks | Yes | Deployment envelope separate |
| Python object and writer budget ledger | Yes | Reproducibility | No |
| Native parser allocation envelope | Partly, with parser hooks | Yes, process/native memory instrumentation | Deployment quota/limits |
| Upstream body cap / proxy buffering | No | Only if Host is included in runner | Yes |
| Atomic source snapshot across all writers | Only within a fully modeled source | Multi-process test | Yes if writers cross process/Host boundaries |
| Snapshot marker anti-forgery across IPC | Serialization/type logic | IPC test harness | Trusted process boundary |
| CPU hard deadline | No general Python function guarantee | Measured only | Requires OS/Host enforcement |
| Canonical cross-runtime equality | Golden vectors | Multiple independent runtimes | No, unless deployed runtimes differ |
| Actual Actor/Grant authority | No synthetic fixture can prove it | Integration fixture only | Trusted Core/Host authority |

SOURCE PASS cannot be promoted to HOST PASS; a measured runner envelope cannot be called a mathematical worst-case proof; and an artifact proves the recorded run, not correctness of the security claim.

## 7. Required V0.2 clarifications before freeze

These are review recommendations, not implementation authorization:

1. Add a normative digest-preimage grammar and complete envelope golden vector with exact preimage bytes.
2. Add parser member-admission and pair-allocation event points; distinguish duplicate rejection before map acceptance from rejection before pair allocation.
3. Define downstream snapshot descriptor integrity, propagation, anti-forgery boundary and consumer requirements; otherwise downgrade it to informational metadata.
4. Define sort-work accounting units and online abort behavior, including partial-buffer cleanup.
5. Require process-level native-memory measurements for parser allocation claims; distinguish PROVEN_UPPER_BOUND from MEASURED_ENVELOPE.
6. Define first-N diagnostic semantics: stop at N+1 or continue under a separately bounded scan counter.
7. Define each budget's unit, scope, reset rule, parent/child reservation and charge event.
8. Add ACCEPT-path cumulative-ledger tests for writer append, sort buffer, nested containers and re-entrant helpers.
9. Close the permitted special-method protocol for RC-13.
10. Keep G4 profile choice, numeric/Unicode policy and all resource values OPEN until the authorized decision owner supplies evidence. This seat selects none of them.

## 8. Final seat classification

- G1: PARTIAL
- G2: PARTIAL
- G3: PARTIAL
- G4: AGREE with decision gate; PARTIAL as a complete contract
- G5: PARTIAL
- G6: PARTIAL
- G7: PARTIAL
- RC-01–RC-07: PARTIAL as detailed above
- RC-08: NOT TESTABLE until profile decision
- RC-09: oracle direction adequate; future implementation not tested
- RC-10: PARTIAL
- RC-11: oracle direction adequate; full allocation coverage required
- RC-12: PARTIAL
- RC-13: PARTIAL
- RC-14: AGREE
- RC-15: PARTIAL / NOT TESTABLE until profile and envelope decision
- Overall: **PARTIAL — NOT READY TO FREEZE / NOT ACCEPTED**

## 9. Scope compliance

- Review-only analysis of Issue #161 V0.2 design draft.
- No implementation authority exercised.
- No LIHUOAISYS MAIN, PR #185 or PR #186 source modification.
- No merge, deployment, Core integration, Host binding or third-party side effect.
- No other seat's unsubmitted report read or used.
- No canonical profile, resource number, parser or snapshot policy selected.
- This report is a contract review, not an implementation test report; no V0.2 test PASS is claimed.

**End of GH-001 V0.2 independent adversarial review.**
