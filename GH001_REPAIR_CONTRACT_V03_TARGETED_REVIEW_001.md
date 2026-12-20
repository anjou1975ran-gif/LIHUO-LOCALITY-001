# GH001_REPAIR_CONTRACT_V03_TARGETED_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Task:** Repair Contract V0.3 targeted independent review  
**Authority:** LIHUOAISYS Issue #161 comment 7883370502  
**Baseline:** Issue #161 comment 7883368324  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**PR:** LIHUO-LOCALITY-001 #97, existing GH-001 independent branch

---

## 1. Executive decision

**Overall: PARTIAL — V0.3 substantially closes the wording gaps identified in V0.2, but RC-16–RC-20 are not yet fully executable acceptance contracts. No RC-16–RC-20 implementation test was run in this review.**

V0.3 is directionally strong. It now distinguishes:
- meter work from the work being metered;
- reservation, commit, release and irreversible spent cost;
- parser token recognition, materialization, pair allocation, duplicate detection and map acceptance;
- non-materializing preflight from bounded temporary-buffer fallback;
- online sort work from post-hoc measurement;
- diagnostic scan work from retained diagnostic count;
- observed snapshot semantics from atomic capture claims;
- canonical bytes, digest preimage, envelope record and digest value;
- PROVEN_UPPER_BOUND, MEASURED_ENVELOPE, HOST_QUOTA_BOUNDED and UNKNOWN.

But the new clauses mostly specify *what must be measured*, not always a complete, finite, independently reproducible test oracle. The remaining principal issues are:
1. meter self-cost is still potentially recursive unless a finite accounting model is explicitly exempted from recursively metering itself;
2. ledger linearizability, reservation atomicity and the boundary between refundable reservation and irreversible resource consumption need exact acceptance events;
3. parser event instrumentation may itself occur after hidden tokenizer/native allocation;
4. preflight can be correct as a length calculation yet diverge from the actual encoder or scan mutable source twice;
5. snapshot descriptor integrity does not itself establish descriptor issuer authenticity or atomicity;
6. RC-20 is intentionally NOT TESTABLE until policy owners freeze the wire grammar, profile artifact and registry rules.

The review does not choose values, algorithms, parser, profile, snapshot route, Host boundary or registry owner.

## 2. V0.3 module assessment

| V0.3 module | Verdict | Reason / residual condition |
|---|---|---|
| 1. Meter Contract | **PARTIAL** | The required fields are comprehensive, but meter self-accounting needs a non-recursive finite model, fixed-size bounded event storage and a stated blind-spot policy. |
| 2. Budget Ledger | **PARTIAL** | Aggregate and parent-child rules are much clearer. Concurrent reservation still needs a linearization/atomicity oracle, and rollback must distinguish unused reservation from already incurred work/peak memory. |
| 3. Parser Admission | **PARTIAL** | Event distinctions are correct. They are only meaningful if hooks are located before the allocation they claim to precede; opaque parser/native internals can make this UNVERIFIABLE. |
| 4. Non-materializing Preflight & Online Sort | **PARTIAL** | Online accounting and bounded chunks are appropriate. Must prove the preflight uses the same immutable source and exact encoding semantics as the writer, and that sort references/index buffers are reserved before creation. |
| 5. Bounded Diagnostic Scan | **AGREE in principle; PARTIAL as an executable contract** | STOP_AT_N_PLUS_1 and BOUNDED_FULL_SCAN are mutually clear alternatives. The selected mode, scan-unit definition, key-comparison cost and deterministic ordering policy remain OPEN. |
| 6. Snapshot Descriptor | **PARTIAL** | Typed propagation and fail-closed are necessary. Descriptor integrity is not issuer authentication; a caller-created descriptor cannot prove source identity, capture method or atomicity. |
| 7. Digest Preimage Grammar | **AGREE with decision gate; NOT TESTABLE pending decisions** | The three byte domains and self-reference rule are correctly separated. No unique wire grammar, profile artifact format or registry authority has yet been selected. |
| 8. Evidence Visibility | **AGREE** | The four evidence labels prevent measured results being promoted to hard bounds, provided every result actually carries its scope and limitations. |

No module is classified DISAGREE. The central issue is the distinction between a well-stated requirement and an observable, enforceable proof.

## 3. RC-16–RC-20 minimum independent test plans

### RC-16 — Cumulative Ledger

**Purpose:** Prove every accepted-path cost is charged against one operation/document aggregate or a correctly reserved child budget, with no reset, overcommit or double release.

**Minimum fixtures**
1. Multiple output segments where each append is individually under the cap but the sum crosses it.
2. Nested objects whose individual sort buffers fit but whose document aggregate does not.
3. Multiple array elements sharing one document-level allowance.
4. Re-entrant helper attempting to create a fresh ledger or reuse a stale reservation.
5. Exception after reserve but before cost; exception after partial cost; rollback followed by another append.
6. Two concurrent reservations whose sum is one unit above remaining budget (only if concurrency is claimed).

**Required event oracle**
- Each event records operation ID, budget ID, scope ID, reservation ID, amount, remaining-before/after, monotonic sequence, outcome and parent reservation.
- A successful reservation must linearize exactly once; concurrent reservations may not both spend the same remaining balance.
- Cost must not begin until the reservation is accepted.
- Unused reservation may be released; completed CPU work, allocated/peak memory, I/O and external side effects are not refunded by rollback.
- Child reservations cannot exceed parent remaining balance.
- The final accepted-path trace reconciles total charge with all materialization, append and work events.

**False-positive risks**
- Testing only sequential calls misses concurrent overcommit.
- Testing only rejected paths misses accepted-path counter resets.
- Releasing a reservation after an exception may look correct while peak memory/work has already occurred.
- A log showing the right final total does not prove the charge preceded cost.

**Evidence requirements**
- SOURCE: deterministic ledger unit tests, injected failures, re-entry and exact event-order assertions.
- RUNNER: independent execution on pinned runtimes; race stress/repetition if concurrency is claimed.
- HOST: required only if the claimed scope includes multiple processes, shared service workers or Host-wide aggregate quotas. A process-local lock does not prove Host-wide atomicity.

**NOT TESTABLE when:** no defined budget scope; no event hook at cost boundary; concurrency is claimed but ledger scope/atomic primitive is unknown; or native/external cost occurs outside the observed ledger.

### RC-17 — Preflight & Online Work

**Purpose:** Prove measuring a segment does not first materialize the complete potentially over-limit segment, and prove sorting stops before the next over-budget primitive/chunk.

**Minimum fixtures**
1. String with worst-case escaping expansion near and over output cap.
2. Large integer/numeric text at the selected numeric boundary, without assuming a numeric policy before it is selected.
3. Keys with long common prefixes and a final differing byte/code unit.
4. Many keys whose per-key encoded size fits but aggregate key/index/sort buffers exceed budget.
5. Input mutation between preflight and emission, unless immutable capture is guaranteed by an earlier gate.
6. Failure at the first, middle and final bounded sort-work chunk.

**Required event oracle**
- Preflight records source identity/version, bytes/code units visited, computed encoded length, meter cost and bounded temporary state.
- Before any full segment materialization, the writer must reserve the exact required output allowance or use a declared bounded temporary-buffer fallback.
- The actual writer must consume the same immutable captured bytes and same selected profile semantics measured by preflight.
- Sort accounting must charge the defined primitive or bounded chunk before it executes; an over-budget next chunk must not run.
- Record key comparisons, compared bytes/code units, key materialization, index/reference buffer bytes, moves/swaps if applicable, partial state and cleanup.
- Prove cleanup itself is bounded and does not trigger a second unmetered full traversal.

**False-positive risks**
- A preflight that calls a hidden encoder and discards its full output is still materializing.
- A size estimator and writer that implement subtly different escaping/normalization rules can under-reserve.
- Counting comparisons after sort completes is telemetry, not enforcement.
- A bounded comparison count does not prove a CPU hard deadline.

**Evidence requirements**
- SOURCE: instrumented allocator/materialization hooks and exact source-to-writer identity; online abort assertions.
- RUNNER: pinned interpreter/algorithm and adversarial long-prefix workload; repeat across the declared supported runtimes.
- HOST: only for hard CPU deadline, process memory cap or external scheduling guarantee.

**NOT TESTABLE when:** canonical profile/numeric/Unicode semantics are not selected; actual encoder internals cannot be observed; the source may mutate between measurement and emission; or the sort implementation cannot expose a pre-cost abort point. Without OS enforcement, CPU claims remain WORK_PROXY_BOUNDED or MEASURED_ENVELOPE.

### RC-18 — Diagnostic Scan Bound

**Purpose:** Prove the implementation bounds visited members and examined key material, not merely the number of retained diagnostic items.

**Minimum fixtures**
1. STOP_AT_N_PLUS_1: exactly N, N+1 and substantially more unknown fields.
2. BOUNDED_FULL_SCAN: MAX_SCAN_MEMBERS and aggregate work just below, at and above the selected limit.
3. Long keys and common-prefix keys to exercise key-examination budget.
4. Input-order permutations to reveal whether diagnostics are input-order dependent.
5. Custom mapping/key objects with hostile iter/hash/eq/repr/str hooks, if such types can reach the interface.
6. Diagnostic output encoding near its own output-byte cap.

**Required event oracle**
- Record members visited, unknowns seen, items retained, key bytes/code units examined, comparison/hash calls, work units, output bytes and termination reason.
- STOP_AT_N_PLUS_1 must stop at the N+1 discovery event and emit a fixed bounded truncation state; it must not imply all unknowns were classified.
- BOUNDED_FULL_SCAN must stop at its explicit scan/work boundary, not continue silently after output retention is full.
- No full unknown-key set, full sort or full join may occur before truncation.
- Special-method side effects must be absent for rejected types or explicitly enumerated and bounded.

**False-positive risks**
- An output of N items does not prove only N+1 members were visited.
- A test with ordinary dict/string inputs does not prove behavior for arbitrary mapping subclasses.
- A bounded member count does not bound key-comparison bytes when keys have long common prefixes.

**Evidence requirements**
- SOURCE: event trace and hostile-hook tests on exact accepted types.
- RUNNER: bounded stress tests and artifact retention; measure CPU/memory as corroboration, not as substitute for event counts.
- HOST: only if scan deadlines or process quotas are claimed at deployment.

**NOT TESTABLE when:** STOP_AT_N_PLUS_1 vs BOUNDED_FULL_SCAN has not been selected; the input iteration order cannot be observed; accepted type/protocol surface remains open; or key examination cannot be counted.

### RC-19 — Snapshot Semantic Propagation

**Purpose:** Prove the snapshot descriptor cannot be silently stripped, forged, downgraded or semantically upgraded along supported data paths.

**Minimum fixtures**
1. Copy, serialization/deserialization, persistence, cache, export/re-import and re-envelope.
2. IPC transfer through each supported transport.
3. Descriptor omitted, unknown version, altered semantics, altered source identity and altered value binding.
4. Caller-created descriptor and descriptor copied from a different value.
5. Consumer requiring atomic source state receives OBSERVED_NON_ATOMIC.
6. Legacy consumer that does not understand the descriptor.

**Required event oracle**
- Descriptor is integrity-bound to the exact snapshot value and its semantics/version.
- Consumer validates descriptor integrity and issuer/trust context before using the value.
- Unknown descriptor/version, missing descriptor or failed integrity check causes fail-closed behavior where the descriptor is required.
- Atomic-only consumer rejects OBSERVED_NON_ATOMIC.
- No consumer may upgrade observed to atomic without separate, verifiable atomic-capture evidence.
- Record descriptor identity, value identity, transport boundary, verification result and consumer decision.

**False-positive risks**
- A hash binding proves bytes were paired, not who issued the descriptor or whether the capture claim is true.
- A typed in-memory object may lose its type/metadata when serialized.
- A descriptor field that is merely signed by an untrusted caller is not an authoritative atomicity proof.
- Unit tests within one process do not prove IPC or legacy-consumer behavior.

**Evidence requirements**
- SOURCE: descriptor type, serialization, integrity checks and fail-closed consumer logic.
- RUNNER: full supported transport matrix, tamper/strip/replay tests and independent process identities.
- HOST: trusted issuer/key custody, IPC identity, process boundary and actual source-writer ownership if those claims are part of deployment.

**NOT TESTABLE when:** descriptor issuer/authentication model is undefined; supported serialization/IPC paths are unknown; the source identity/version cannot be independently verified; or an atomicity claim is made without an atomic capture mechanism. If only metadata propagation is possible, classify DOCUMENTED_METADATA_ONLY.

### RC-20 — Digest Preimage & Profile Artifact

**Purpose:** After policy decisions are frozen, prove the implementation uses exactly the authorized profile artifact and exact digest preimage, without self-reference or runtime-specific reinterpretation.

**Minimum test plan (conditional on policy freeze)**
1. Verify exact immutable profile-spec artifact bytes against its approved artifact identity/digest.
2. Verify profile ID/version dispatch and reject unknown, revoked or mismatched profile identities; no silent fallback/downgrade.
3. Separately capture canonical_bytes, digest_preimage, envelope_record and digest_value.
4. Assert digest_value is not included in its own digest_preimage unless an explicitly selected two-layer construction defines separate inner/outer preimages.
5. Run owner-approved golden vectors across independent runtimes and compare every intermediate byte string, not only final digest.
6. Mutate one field at a time: domain tag, version, profile ID, spec artifact identity, algorithm ID, length prefix, canonical bytes and envelope field order.
7. Test unknown version/algorithm, malformed length, truncation, duplicate/unknown fields and legacy dispatch according to the frozen policy.

**Required event oracle**
- Record artifact identity and exact loaded bytes; canonical byte identity; preimage byte identity; envelope record bytes; algorithm identifier; digest result; dispatch decision.
- Compare exact bytes at each boundary. Matching final digest alone is insufficient because different inputs can be accidentally or deliberately normalized before hashing.
- The approved grammar must specify field order, encoding, length width/endianness, domain separation, exclusion rules and rejection behavior.

**False-positive risks**
- Two implementations may agree on a digest while both load the wrong or mutable spec artifact.
- A profile label/version string is not proof of exact spec artifact bytes.
- A test that compares only final digest can miss a canonical/preimage/envelope conflation.
- A self-consistent local vector is not an authority-approved normative vector.

**Evidence requirements**
- SOURCE: exact-byte capture and dispatch tests.
- RUNNER: multiple independent implementations/runtimes, pinned artifact and reproducible vector execution.
- HOST: required only if registry authenticity, immutable publication, key custody or deployed fallback behavior is claimed.
- E3: requires the designated independent acceptance procedure and authorized source/artifact/environment evidence; a local unit-test PASS is not E3 acceptance.

**NOT TESTABLE now:** The contract explicitly leaves the canonical profile, outer wire grammar, artifact format, digest construction, registry owner and legacy dispatch decisions open. Therefore RC-20 is **NOT TESTABLE / NOT NORMATIVE PASS** until the authorized owners freeze those decisions and provide approved artifacts/vectors. This seat does not create normative vectors.

## 4. Residual RC-01–RC-15 gaps after V0.3

| RC | V0.3 effect | Residual finding | Minimum evidence still required |
|---|---|---|---|
| RC-01 | G1-B source stability and capture linearization added | A pre/post version check can miss ABA or writers that do not increment the version; “upstream receive” boundary still needs named owner | SOURCE ownership/version protocol; RUNNER mutation schedule; HOST proof for proxy/body buffering and actual ingress |
| RC-02 | Descriptor and capture semantics strengthened | Bounded copy remains non-atomic absent source lock/version/ownership; descriptor alone cannot prove atomicity | Controlled concurrent writer tests; HOST/IPC proof if writers cross process |
| RC-03 | Parser event stages separated | Event hooks may be after hidden tokenizer/native allocation; parser must expose actual allocation boundary | Parser SOURCE instrumentation or independently verified parser internals; process memory corroboration |
| RC-04 | Token/member/conversion stages clarified | Raw-byte limit and token scanner cost still depend on exact parser behavior; conversion may allocate before conversion-result admission | Pre-conversion hook and allocation trace for each supported type |
| RC-05 | Evidence classes improved | Sampling RSS can miss short-lived peaks; subprocess/cgroup scope and allocator retention need exact measurement method | OS high-water/cgroup event or allocator instrumentation; measured envelope must name sampling blind spots |
| RC-06 | Non-materializing preflight and aggregate ledger added | Estimator/writer semantic drift and mutable source between passes remain possible | Same immutable source identity, same profile routine/spec, exact event ordering and boundary vectors after profile freeze |
| RC-07 | Online sort work clarified | Work proxy is not CPU bound; native sort or comparator internals may be opaque | SOURCE operation counters; RUNNER long-prefix tests; HOST deadline if hard time limit claimed |
| RC-08 | Profile decision gate retained | Still NOT TESTABLE until canonical profile and numeric/Unicode rules selected | Authorized profile decision plus approved vectors |
| RC-09 | Same-bytes distinctions strengthened | Must separately bind source-state identity, semantic validation result, canonical bytes and digest preimage; equal hashes alone are insufficient | Exact immutable byte identity and per-stage event oracle |
| RC-10 | Descriptor stripping/forgery included | Authenticity of descriptor issuer and atomic-capture proof remain separate from integrity binding | Trusted issuer/transport evidence; cross-process tests |
| RC-11 | Meter-before-cost and ledger added | Instrumentation may itself allocate/log after or before the event and alter timing/memory | Fixed bounded meter design; separate observer accounting and explicit blind-spot declaration |
| RC-12 | STOP_AT_N_PLUS_1 / BOUNDED_FULL_SCAN defined | Selection remains OPEN; key-byte and schema-comparison work must be included | Selected mode, exact scan counters, hostile-key tests |
| RC-13 | Exact accepted types/protocol closure required | No proof possible while arbitrary objects or open-ended “permitted” methods remain accepted | Closed type/method allowlist and hook-trap tests |
| RC-14 | Frozen source evidence retained | Commit/blob identity proves tested source, not correctness or Host equivalence | Frozen manifest, runner image, artifact hash and complete job provenance |
| RC-15 | Profile artifact and dispatch governance added | Governance owner, artifact format and dispatch policy remain OPEN; no downgrade cannot be tested before decision | Approved registry and legacy policy, immutable spec artifact and dispatch vectors |

**Important:** V0.3 resolves several wording ambiguities but does not retroactively establish implementation evidence. No RC-01–RC-15 runtime test was rerun as part of this targeted review.

## 5. Evidence ladder: SOURCE vs RUNNER vs HOST vs E3

These labels are not interchangeable and are not a simple confidence score.

| Evidence status | What it can establish | What it cannot establish alone |
|---|---|---|
| SOURCE PASS | The inspected source contains the claimed guard/order/type restriction and source-level tests exercise it | Runtime actually executed the inspected blob; OS quotas; production ingress; trusted Host behavior |
| RUNNER EXECUTION VERIFIED | A named runner executed a frozen source manifest under recorded interpreter/OS/configuration and produced retained artifacts | Production Host equivalence; external proxy buffering; deployed secret/authority correctness; universal worst-case bound |
| HOST PASS | The actual designated Host boundary, process/IPC, upstream buffering, quotas, identity and deployment configuration satisfy the claim, with Host evidence | Full system acceptance unless all required source/runner and policy gates also pass |
| E3 ACCEPTANCE | The authorized E3 procedure has accepted the exact scope, frozen artifacts, required independent evidence and decision record | Claims outside the accepted scope, different source HEAD, changed Host, untested runtime or later deployment |

**E3 is an acceptance decision over a defined evidence package, not a fourth kind of test instrumentation.** It must identify the accepted source HEAD/blob manifest, runner and Host scope, test artifacts, policy decisions, independent reviewers, exclusions and acceptance authority. No single SOURCE or RUNNER PASS may be promoted to E3.

### Minimum source/runner identity chain

Every result should bind:
- repository and exact commit SHA;
- exact tree/source blob manifest (including generated code and test harness);
- runner OS image digest, interpreter/compiler and dependency lock;
- test command/configuration and environment variables relevant to behavior;
- event trace and raw artifact hashes;
- test start/end identity and result;
- any excluded files, untracked state or mutable dependency.

A branch name, PR number, successful badge or commit message alone is not source identity.

## 6. Hard upper bound vs measured envelope

Use the following claim discipline:

- **PROVEN_UPPER_BOUND:** a reviewed finite model bounds every relevant operation/allocation in the stated scope, and enforcement occurs before the bounded cost. Must state assumptions and excluded costs.
- **MEASURED_ENVELOPE:** empirical peak/work observed for a named workload corpus, runner, runtime, allocator and measurement method. It is not a mathematical maximum.
- **HOST_QUOTA_BOUNDED:** a specific OS/container/Host control enforces an outer limit. Must provide configuration and enforcement evidence from that Host.
- **UNKNOWN:** no adequate bound or measurement exists.

Likely measurable, not inherently provable by finite test:
- Python/native process peak memory on a workload set;
- RSS sampled at finite intervals;
- wall-clock duration on a shared runner;
- allocator fragmentation/retention across arbitrary workloads;
- scheduler delay and external I/O latency;
- behavior of unobserved proxy, IPC or Host buffering.

Potentially provable within a closed source model:
- maximum number of admitted members before a counter rejects;
- maximum bytes appended to a bounded sink, if every append passes the same pre-charge gate;
- maximum retained diagnostic entries;
- maximum number of explicitly counted work primitives, if the primitive is fully instrumented and all paths are closed.

A work-primitive cap is not automatically a CPU-time cap. A byte counter is not automatically a memory cap. A process RSS measurement is not automatically a hard memory bound.

## 7. Meter / observer effect and instrumentation blind spots

V0.3 correctly says meter cost must be bounded, but the measurement system itself can change the measured system.

### Required controls

1. **No unbounded event log:** use fixed-size counters/ring buffers or bounded streaming output; do not build a full per-event object list in memory.
2. **No expensive formatting in hot path:** no repr/str, JSON serialization, dynamic stack capture or unbounded labels while charging.
3. **Fixed accounting model:** define the primitive meter update cost and bounded event record size; do not recursively meter the meter forever. Meter overhead must be separately bounded or explicitly excluded with a quantified/declared limitation.
4. **Counter overflow:** define integer width, saturation/reject behavior and prove overflow cannot wrap remaining budget upward.
5. **Independent cross-check:** compare source-level counters with an external runner/process metric. The external metric corroborates; it does not replace pre-cost source ordering.
6. **Observer-off comparison:** where feasible, run the same frozen workload with instrumentation disabled and enabled to quantify timing/memory perturbation. This comparison is diagnostic, not proof of correctness.
7. **Blind-spot declaration:** list opaque native allocations, uninstrumented library calls, asynchronous work, subprocesses, allocator caches, kernel buffers and Host/proxy buffering.
8. **Instrumentation identity:** include instrumentation code in the frozen source manifest; test harness modifications must not silently change the production source under test.

### Concrete observer-effect counterexample

A per-charge JSON event logger serializes a key and appends an event object to an unbounded Python list before the protected allocation. The meter has introduced a new allocation proportional to attacker-controlled input and can exhaust memory before the intended operation. The ledger may report that the protected operation was never charged, while the logging side effect already consumed unbounded resources.

**Required oracle:** fixed-size event records, bounded event count/bytes, bounded overflow behavior and an external measurement of meter overhead. If the event stream is truncated, mark the evidence incomplete rather than silently treating the missing events as zero cost.

## 8. Additional counterexamples / testable exclusion conditions

### GH-V03-01 — Meter recursion / logger allocation

A charge operation emits dynamically formatted logs; formatting traverses a large key and allocates a string before the protected append. The meter is now an unmetered alternate path.

- **Exclusion oracle:** instrument the meter path itself; prove fixed bounded update and event-record cost; overflow/truncation is explicit.
- **Evidence:** SOURCE + RUNNER; HOST if memory/CPU quota is claimed.

### GH-V03-02 — Concurrent reservation race

Two threads read remaining=R, independently reserve R, then both enter COST before either commit becomes visible. A sequential ledger test passes while the shared budget is exceeded.

- **Exclusion oracle:** linearizable atomic reserve with unique reservation IDs; race test proves at most one reservation succeeds for a one-capacity budget.
- **Evidence:** SOURCE + repeated RUNNER concurrency; HOST if cross-process.

### GH-V03-03 — Preflight / writer drift or TOCTOU

Preflight computes encoded length from source version A; source mutates; writer emits version B or uses a different escaping path. The reservation can be too small despite a correct preflight calculation.

- **Exclusion oracle:** immutable captured source identity is the same at preflight and write; exact selected profile encoder semantics are shared; actual emitted bytes never exceed reservation.
- **Evidence:** SOURCE + controlled mutation RUNNER; HOST for shared-memory/cross-process writers.

### GH-V03-04 — Descriptor integrity mistaken for issuer authenticity

A caller constructs a descriptor, hashes it together with a value and supplies both. Integrity verification passes, but no trusted capture adapter issued the descriptor.

- **Exclusion oracle:** verify issuer/trust context independently; caller-supplied self-consistent hash is not accepted as source authority.
- **Evidence:** SOURCE + IPC RUNNER; HOST for key custody and trusted process identity.

### GH-V03-05 — Instrumentation omits native or asynchronous work

Source counters show all Python appends were charged, but a native parser or asynchronous child task allocates/processes outside those hooks.

- **Exclusion oracle:** parser/library boundary is closed or external process-level instrumentation and Host quotas cover the omitted work; otherwise mark UNKNOWN.
- **Evidence:** parser SOURCE + RUNNER process metrics; HOST for deployment limits.

These are concrete counterexamples to unqualified claims, not claims that V0.3's eventual implementation has already exhibited these failures.

## 9. Required clarifications before V0.3 can be called executable

1. Define a finite meter model: fixed update primitive, fixed-size event record, overflow behavior, bounded logging and explicit treatment of meter overhead.
2. Define ledger linearization and atomic reservation semantics for each claimed concurrency scope; separate refundable unused reservation from irreversible spent cost.
3. Identify parser hook locations against actual parser internals and explicitly classify hidden native/token allocations as observable or UNKNOWN.
4. Require preflight and writer to use the same immutable source identity and the same selected encoding/profile semantics.
5. State whether key/reference buffers are reserved before container/list creation; distinguish index buffer, key bytes and algorithm-private temporary state.
6. Select STOP_AT_N_PLUS_1 or BOUNDED_FULL_SCAN before RC-18 acceptance; specify the exact work units and key-comparison accounting.
7. Define descriptor issuer authenticity/trust and which atomicity claims require independent source-writer evidence.
8. Keep RC-20 NOT TESTABLE until authorized decisions freeze the profile, envelope grammar, artifact identity format, registry governance and legacy dispatch.
9. Define E3 acceptance authority and evidence-package scope separately from individual test oracles.
10. Make incomplete/truncated instrumentation artifacts fail evidence acceptance rather than defaulting missing events to zero.

## 10. Final verdict

### RC-16–RC-20

| RC | Verdict | Current status |
|---|---|---|
| RC-16 Cumulative Ledger | **PARTIAL** | Testable once ledger scope, concurrency and event linearization are fully specified |
| RC-17 Preflight & Online Work | **PARTIAL** | Testable only after profile/encoding semantics and source immutability are fixed |
| RC-18 Diagnostic Scan Bound | **PARTIAL** | Mechanism is clear; mode and work units remain OPEN |
| RC-19 Snapshot Semantic Propagation | **PARTIAL** | Propagation/fail-closed direction is sound; issuer authenticity and atomicity proof remain OPEN |
| RC-20 Digest Preimage & Profile Artifact | **UNVERIFIABLE / NOT TESTABLE** | Deliberately blocked pending authorized profile, wire grammar, artifact and registry decisions |

### RC-01–RC-15
No blanket acceptance. V0.3 materially strengthens the contract, but residual gaps remain as listed in Section 4. RC-08, RC-15 and the dependent portions of RC-20 remain policy-blocked.

### Overall
**PARTIAL — V0.3 is a stronger reviewable design draft, not yet a complete executable normative acceptance contract.**

The most important remaining distinction is this: instrumentation can prove only the events it actually observes. An uninstrumented native allocation, an upstream proxy buffer, a forged descriptor or a mutable source outside the measured process cannot be converted into PASS by adding more assertions to a Python unit test.

## 11. Scope compliance

- Targeted review of Issue #161 V0.3 only.
- RC-16–RC-20 minimum plans, event oracles, false-positive risks, Runner/Host requirements and NOT TESTABLE conditions documented.
- RC-01–RC-15 residual gaps assessed without rerunning prior tests.
- No V0.3 implementation test executed; no test PASS claimed.
- No LIHUOAISYS MAIN, PR #185/#186 or engineering source modified.
- No merge, deployment, Core integration, Host integration or third-party side effect.
- No other seat's unsubmitted report read or used.
- No resource values, canonical profile, wire format, parser, snapshot route, diagnostic mode or registry owner selected.
- No normative vectors created.
- Prior V0.2 report and evidence remain unchanged.

**End of GH-001 V0.3 targeted independent review.**
