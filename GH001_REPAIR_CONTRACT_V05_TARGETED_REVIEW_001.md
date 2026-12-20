# GH001_REPAIR_CONTRACT_V05_TARGETED_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Task:** Repair Contract V0.5 fifth-round targeted contract review  
**Authority:** LIHUOAISYS Issue #161 comment 7883861846  
**Baseline:** LIHUOAISYS Issue #161 comment 7883859397  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 independent PR #97 branch

## 1. Executive verdict

**Overall: PARTIAL.** V0.5 materially improves the contract by making observer cost multidimensional, separating loss accounting from the primary event channel, defining reservation lifecycle/ownership as required relations, binding preflight to captured input and encoder semantics, and requiring source/build/runtime/suite/runner identity for conformance evidence.

It is not yet a unique, fully executable acceptance contract. Several critical boundaries still lack a single normative decision or testable relation:

1. A loss channel called “independent” is not necessarily independent in its failure domain, reset behavior, causal ordering or durability.
2. A reservation ledger can be linearizable while the real operation and external side effect are not atomic with it. The crash window must be represented as IN_DOUBT/UNKNOWN where exactly-once coordination cannot be proven.
3. “Same captured bytes/reference” closes an important TOCTOU class, but encoder semantic equivalence still needs an authorized conformance rule. Binary identity and semantic equivalence are distinct.
4. A conformance PASS record can still be transplanted unless the attestation binds actual tested source, produced build, loaded runtime/configuration, immutable suite, runner and execution artifacts as one provenance chain.
5. SOURCE/RUNNER evidence cannot independently establish Host quotas, external side effects, trusted registry freshness, issuer key custody or deployed cross-process boundaries.

No source implementation or engineering test was executed. This report is contract review and test-plan design only.

## 2. V0.5 clause judgments

These labels assess whether V0.5 wording in this seat's scope is sufficiently deterministic for acceptance, not whether a concrete implementation has passed.

| Clause | Judgment | Reason |
|---|---|---|
| RC-16 Reservation Lifecycle / Ownership / Side-effect Boundary | **PARTIAL** | Lifecycle and ownership requirements are clearer. A unique transition relation still needs the actual transition table and actor/state guards; ledger-vs-side-effect crash recovery remains conditional on the external system's idempotency/transaction boundary. |
| RC-17 Captured Input / Encoder Semantic Identity | **PARTIAL** | Exact capture and semantic-identity dimensions are correctly separated. Normative equivalence rule, conformance authority and exact preflight-result-to-writer binding remain decisions, not executable rules. |
| RC-18 Bounded Diagnostic Scan | **PARTIAL** | V0.5 does not resolve the previously open scan mode, accepted input surface and exact work units. It is not a new focus of this round. |
| RC-19 Descriptor Subject / Issuer / Provenance | **PARTIAL** | Subject generation, claim authorization and parent-chain checks are appropriate requirements, but subject model, issuer mechanism, claim scope and atomicity proof remain OPEN. |
| RC-20 Registry Bootstrap / Freshness / Conformance | **PARTIAL; normative acceptance currently NOT TESTABLE** | Anti-circular bootstrap and conformance binding are improved. Bootstrap root, freshness/anti-rollback mechanism, temporal semantics, binding grammar and conformance authority remain unselected. |
| RC-21 Observer Cost / Causal Evidence Completeness | **PARTIAL** | Five cost classes and loss accounting separation are valuable. “Independent bounded channel” still needs a failure-domain, ordering, persistence, reset and consumer-acknowledgement contract. |
| RC-22 Attester / Dependency DAG / Partial Evidence | **PARTIAL** | Authorization, acyclic dependencies and partial-state outcomes are required, but actual dependency order and required-evidence matrix remain OPEN. |
| SOURCE/RUNNER/HOST/E3 evidence chain | **PARTIAL** | V0.5 requires stronger identities, but mandatory provenance graph and E3 acceptance authority/scope still need a deterministic package and verification oracle. |

No DISAGREE finding is necessary: the V0.5 direction is sound. PARTIAL does not mean implementation failure. NOT TESTABLE means the draft intentionally leaves decisions open.

## 3. RC-21 — Enforcement, telemetry and evidence integrity

### 3.1 Five cost classes: useful partition, not yet a total bound

V0.5 correctly distinguishes Generation, Materialization, Transport, Retention and Evidence Integrity. For an executable bound, each class must define:
- start/end boundary and unit being counted;
- whether the unit is a hard upper bound, measured envelope or UNKNOWN;
- whether nested callbacks, error paths, retries, flush and cleanup are included;
- how the observer accounts for its own accounting work;
- what happens before an event is admitted to a bounded retention buffer.

A bounded retained record does not bound a stack capture, exception formatting, arbitrary repr, payload copy, label construction or queue allocation performed before admission. A trigger can itself execute expensive user code if the event predicate or field accessor is unconstrained. “Observer bounded to N events” is insufficient to claim total observer cost bounded.

**Required minimum oracle:** expose trigger decision, pre-admission work, materialization/copy size, transport attempts, retention result, loss-accounting transition, causal context, consumer acknowledgement and applicable resource envelope. If a stage cannot be observed or bounded, mark it UNKNOWN and narrow the claim.

### 3.2 Independent loss accounting: independence must be defined by failure domain

A second queue or counter is not automatically independent. If primary event and loss paths share allocator, lock, process, memory pressure, logger callback, disk, IPC queue or crash fate, one failure may erase both.

The contract should distinguish:
1. **Failure independence:** which shared failures can destroy both primary event and loss indication?
2. **Capacity independence:** can the loss indication itself require an unbounded allocation or queue?
3. **Ordering:** how is loss ordered relative to the missing event and subsequent events?
4. **Persistence:** when is loss state durable, and what proves durability?
5. **Reset/acknowledgement:** who may clear sticky loss state, and only after what consumer acknowledgement?
6. **Crash semantics:** what state survives observer/process restart?
7. **Scope:** is completeness per event, operation, trace, process or exported artifact?

If the loss channel cannot prove that the loss marker reached the verifier, the result must be UNVERIFIABLE—not COMPLETE. A counter visible only in volatile process memory cannot prove completeness after that process crashes.

### 3.3 Sampling, causal context and async/cross-thread re-entry

Sampling policy must be tied to assertions, not merely event categories. If a safety assertion requires event E to prove reserve-before-allocate, E cannot be sampled away while the assertion remains eligible for PASS. Sampling unrelated diagnostic events may support a narrower claim; sampling a required causal event makes that assertion UNVERIFIABLE.

Thread-local recursion guards do not establish protection across async task/context switches, callbacks, signal/native callbacks, logger adapters or cross-process sinks. The contract must name the context propagation boundary and define behavior when causal parent/context cannot be propagated. A missing parent link cannot be inferred as “no parent.”

### 3.4 Minimum executable fixtures and oracles

| Fixture | Required oracle | False-positive risk | Evidence / NOT TESTABLE |
|---|---|---|---|
| Primary event buffer full; critical pre-charge event occurs; loss marker also attempted | Primary drop, loss-accounting transition, sticky/degraded state and final consumer acknowledgement separately observable | Later successful event or local drop counter mistaken for proof that critical event was recorded | SOURCE for bounded admission; RUNNER for saturation/fault injection; HOST for durable sink/failure-domain claims. NOT TESTABLE if no trustworthy loss acknowledgement exists. |
| Primary and loss channels share allocator/lock/process and that dependency fails | Trace explicitly becomes INCOMPLETE/UNVERIFIABLE when shared failure prevents loss proof | Calling two data structures “independent” without testing shared failure | SOURCE can show shared dependency; RUNNER can inject local failures; HOST required for independent storage/process/IPC guarantees. NOT TESTABLE if independence boundary is undeclared. |
| Safety-critical event is sampled while surrounding events remain | Assertion depending on that event returns UNVERIFIABLE; sampling metadata and policy identity are bound to trace | Treating absence of sampled event as proof transition did not occur | SOURCE/RUNNER. NOT TESTABLE if critical-event classes or assertion dependencies are unspecified. |
| Re-entry crosses thread -> async task -> callback -> logger adapter | Causal parent/context and recursion state remain valid or evidence is explicitly degraded; bounded termination is observable | Thread-local guard passes same-thread tests while cross-context recursion remains unbounded | SOURCE/RUNNER; HOST for native/signal/process callback behavior. NOT TESTABLE for uninstrumented contexts. |
| Event materialization fails before retention admission | Pre-admission work/cost and observer failure outcome are visible; protected operation and evidence outcome remain distinct | Measuring retained bytes only and ignoring transient formatting/copy work | SOURCE/RUNNER; HOST if allocator/OS costs are claimed. NOT TESTABLE if pre-admission work cannot be bounded or measured. |

**RC-21 result: PARTIAL.** V0.5 establishes the right dimensions, but does not yet define a complete, failure-model-aware completeness protocol.

## 4. RC-16 — Reservation lifecycle, ownership transfer and side-effect boundary

### 4.1 Lifecycle relation must be a relation, not just a list of states

V0.5 correctly requires a complete transition table. Before acceptance, the normative contract must make each transition a tuple of:

(prior state, actor/authority, operation ID, reservation generation, scope, linearization point, amount delta, owner delta, next state, retry result, recovery result).

Every terminal transition must be unique for one reservation generation. An idempotent retry may return the original result, but cannot repeat debit, ownership transfer, external effect or terminal transition. Reusing an ID must not silently refer to a new lifecycle; a new generation/epoch must distinguish it.

### 4.2 Parent-child ownership: conservation and single-owner oracle

A parent-to-child split/transfer must be linearizable as one ownership change. The accounting invariant is not simply “parent amount + child amount remains under limit”; the same reserved units must not be simultaneously spendable by both parent and child.

Minimum invariant for every amount unit in a reservation scope:
- at most one active spend-authorized owner exists at any instant;
- transfer preserves total authorized amount;
- a child cannot spend after its authority expires or parent scope closes;
- return of unused child reservation is one atomic ownership transition;
- stale child retries cannot recreate ownership after release/expiry/transfer;
- parent close cannot race into a state that strands or duplicates child authority.

Nested split must preserve the same invariant recursively. Actual state names and primitive remain for the decision owner.

### 4.3 Ledger atomicity does not make the operation atomic

There are at least two independent commit domains: the reservation/ledger domain and the real operation/side-effect domain (filesystem, network, remote service, device, database or other external actor).

A local transaction cannot by itself prove an external side effect did not happen. If no shared transaction or idempotent external protocol exists, a crash can leave an IN_DOUBT outcome. The contract must preserve that outcome instead of claiming either “rolled back/no effect” or “committed exactly once.”

### 4.4 Minimum executable fixtures and oracles

| Fixture | Required oracle | False-positive risk | Evidence / NOT TESTABLE |
|---|---|---|---|
| Parent splits amount R to child while another actor spends/releases parent | One linearization result; ownership before/after; conservation of authorized amount; no simultaneous parent/child spend authority | Final balance correct but transient double ownership occurred | SOURCE for atomic transition; RUNNER for concurrent schedules; HOST for multi-process/shared ledger. NOT TESTABLE if scope/atomicity boundary is unspecified. |
| Child transfer succeeds but acknowledgement is lost; caller retries with same ID | Retry returns same transfer result and does not create a second child/debit | Final count checked while duplicate side effects missed | SOURCE/RUNNER; HOST for durable idempotency across restart. NOT TESTABLE if ID generation/replay scope is undefined. |
| Child released/expired, then stale child commit arrives after parent close | Reject or return authoritative terminal result; no amount/authority resurrected | Sequential happy-path test never exercises stale child replay | SOURCE/RUNNER; HOST for durable generation/epoch. NOT TESTABLE if terminal transition semantics are open. |
| External side effect occurs, process crashes before ledger commit | Recovery returns IN_DOUBT unless authoritative external receipt/idempotency resolves outcome; no false refund | Mock external call hides real uncertainty window | SOURCE/RUNNER for modeled crash points; HOST/external system required to prove real side-effect semantics. NOT TESTABLE for exactly-once claim without external transaction/idempotency proof. |
| Ledger commits, then external side effect fails or is not issued | Reconciliation distinguishes reserved/charged capacity from actual side effect; retry cannot double-charge or silently assume completion | Ledger PASS treated as operation PASS | SOURCE/RUNNER plus HOST/external receipt. NOT TESTABLE if operation/ledger reconciliation protocol is absent. |

**RC-16 result: PARTIAL.** V0.5 identifies the necessary lifecycle and failure windows. Unique acceptance still depends on the actual transition relation, scope and external side-effect protocol being selected.

## 5. RC-17 — Encoder semantic closure and preflight/writer identity

### 5.1 Binary identity and normative semantic equivalence are not interchangeable

Two builds may have different source/build hashes yet conform to the same normative encoding semantics. Conversely, two builds carrying the same profile label may encode differently because of implementation, runtime, dependency or configuration drift.

Therefore:
- binary/source/build identity is provenance evidence for what ran;
- profile/spec identity identifies the normative target;
- conformance evidence supports a claim that a particular build/configuration satisfies that target;
- semantic equivalence is a policy-governed conclusion, not something inferred from matching labels or output length.

V0.5 correctly requires relevant identities, but does not define who is authorized to declare conformance, which suite/version is normative, or what equivalence relation allows a conformance result to transfer between builds.

### 5.2 Preflight result must be a non-transferable capability for one exact execution subject

A preflight result should be accepted by the writer only when all bound inputs match: capture generation/content identity, exact profile/spec artifact, encoder semantic configuration, applicable conformance evidence, and reservation/operation scope. A matching profile string or subject label is not enough.

If a writer loads a different binary that has separately verified conformance, the contract must state whether that result is equivalent for this operation. It must not silently assume either that different binaries are always incompatible or that equal labels are always compatible.

### 5.3 Minimum executable fixtures and oracles

| Fixture | Required oracle | False-positive risk | Evidence / NOT TESTABLE |
|---|---|---|---|
| Same profile label, different encoder options/runtime produce different output | Preflight/writer semantic identity mismatch detected before write, or separately authorized conformance rule explicitly permits it | Comparing labels only | SOURCE/RUNNER; HOST if runtime/compiler externally supplied. NOT TESTABLE if semantic configuration closure is incomplete. |
| Different binary hashes, both independently pass same frozen normative suite | Contract applies authorized equivalence rule; no automatic reject/accept based only on hash inequality/equality | Treating binary identity as semantic equivalence or semantic difference | SOURCE/RUNNER and immutable suite/attestation; HOST for trusted build provenance. NOT TESTABLE until conformance authority and equivalence rule are decided. |
| Suite changes while profile/spec identity stays the same | Old PASS remains bound to old suite; reuse requires explicit compatibility/recertification rule | Reusing PASS because profile version string did not change | RUNNER plus registry/suite authority; HOST for publication trust. NOT TESTABLE if suite governance is open. |
| Preflight result from capture A is replayed against capture B with same caller ID/length | Writer rejects mismatch using generation/content-bound capture identity | Same ID/length treated as same subject | SOURCE/RUNNER; HOST for external/shared source capture. NOT TESTABLE if immutable capture is not established. |
| Comparator native/async work exceeds budget before a post-hoc counter updates | No false claim of pre-cost enforcement; result is MEASURED_ENVELOPE/UNKNOWN or Host-bounded as actually proven | Post-hoc telemetry called enforcement | SOURCE/RUNNER; HOST quota for hard bound. NOT TESTABLE if no pre-cost hook or Host quota exists. |

**RC-17 result: PARTIAL.** Required semantic closure is well identified, but equivalence and conformance authority remain unresolved decisions.

## 6. Additional cross-clause counterexamples

These are contract-level counterexamples/test designs, not claims of observed implementation failures.

### GH-V05-01 — Loss accounting disappears with the primary channel
**Fixture:** Primary event queue and “independent” loss counter share a process allocator/lock. A failure prevents event admission and prevents the loss counter update. The process later exports the surviving earlier trace.  
**Failure:** Exported trace appears clean, but cannot prove whether critical events were dropped.  
**Oracle:** Declared failure-domain analysis; loss state survives or trace is UNVERIFIABLE; consumer acknowledgement binds completeness result.  
**False positive:** Two counters/queues are mistaken for independent failure domains.  
**Evidence:** SOURCE dependency graph; RUNNER shared-failure injection; HOST for separate process/storage durability.  
**NOT TESTABLE:** Independence/failure model or acknowledgement path unspecified.

### GH-V05-02 — Parent and child both spend after a split race
**Fixture:** Parent split debits its local view, child creation is delayed, and a concurrent parent operation spends the not-yet-transferred amount. Recovery then exposes both child authority and parent spend.  
**Failure:** Each local ledger update appears valid, but ownership was duplicated across the transfer boundary.  
**Oracle:** One linearizable transfer; ownership conservation and one active spend-authorized owner per unit; crash recovery preserves a single authoritative result.  
**False positive:** Final aggregate balance misses transient duplicate spend authority.  
**Evidence:** SOURCE atomic transfer; RUNNER race/crash schedule; HOST for shared durable ledger.  
**NOT TESTABLE:** Parent-child ownership authority/scope not defined.

### GH-V05-03 — External side effect and ledger disagree across crash
**Fixture:** Remote side effect succeeds; process crashes before durable ledger commit. Retry cannot determine whether to repeat remote action.  
**Failure:** Ledger idempotency alone cannot guarantee exactly-once external effect; retry may duplicate effect or falsely report rollback.  
**Oracle:** External idempotency/receipt or transaction coordination resolves outcome; otherwise state is IN_DOUBT/UNKNOWN and cannot be reported as exactly once.  
**False positive:** Mocked external API with deterministic local return is treated as proof of real external atomicity.  
**Evidence:** SOURCE/RUNNER for modeled windows; HOST and actual external system for side-effect semantics.  
**NOT TESTABLE:** Exactly-once claim without external protocol evidence.

### GH-V05-04 — Conformance PASS transplanted to another build
**Fixture:** Signed PASS record names profile and suite but omits exact tested source/build/runtime/config/runner. A different build imports the record.  
**Failure:** Test result is treated as a property of a label rather than tested artifact and execution.  
**Oracle:** Attestation binds immutable source/blob manifest, build artifact, runtime/dependencies/config, suite, runner/toolchain, command and raw result artifacts; mismatch invalidates reuse unless explicit equivalence policy authorizes it.  
**False positive:** Signature-valid PASS record is assumed to prove current build was tested.  
**Evidence:** SOURCE for attestation verification; RUNNER for execution manifest; HOST/release provenance for trusted artifact production and signer authority.  
**NOT TESTABLE:** Attestation schema, signing authority or equivalence rule not decided.

### GH-V05-05 — Semantically equivalent build rejected or incompatible build accepted
**Fixture:** Build A and B have different hashes but both pass a frozen normative suite; alternatively, two builds share a profile label but differ in Unicode/number handling.  
**Failure:** Identity-only rule over-rejects first case; label-only rule under-rejects second.  
**Oracle:** Separate implementation identity from normative conformance; use only decision-owner-approved equivalence relation bound to suite/version/configuration.  
**False positive:** Hash equality/inequality substitutes for semantic proof.  
**Evidence:** SOURCE/RUNNER with immutable suite; HOST for trusted suite/build publication.  
**NOT TESTABLE:** No authorized conformance equivalence rule.

### GH-V05-06 — Cross-context re-entry escapes a thread-local guard
**Fixture:** Observer callback schedules an async task or logger callback on another thread; new context emits an event and recursively triggers the same observer.  
**Failure:** Same-thread recursion tests pass while cross-context recursion or causal-parent loss remains unbounded.  
**Oracle:** Explicit context propagation and bounded recursion state, or observable degradation to INCOMPLETE/UNVERIFIABLE.  
**False positive:** Thread-local guard success generalized to all async/native/process contexts.  
**Evidence:** SOURCE/RUNNER for supported contexts; HOST for signal/native/cross-process paths.  
**NOT TESTABLE:** Claimed context boundary includes uninstrumented callbacks.

## 7. Conformance attestation: mandatory identity chain

A conformance PASS is an execution claim. It must be bound to the exact object and environment that produced it, not merely copied as a status string.

Minimum chain:
1. **Source identity:** repository, exact commit, tree and relevant source/test/harness/generated-code blob manifest.
2. **Build identity:** exact build artifact digest, build recipe, compiler/toolchain, dependency lock and generated artifacts.
3. **Runtime identity:** interpreter/runtime version and artifact, loaded dependencies, relevant runtime flags/options.
4. **Configuration identity:** canonical config digest and relevant environment inputs; secrets must not be copied into public evidence.
5. **Suite identity:** immutable conformance suite artifact/version, test vectors/fixtures and oracle version.
6. **Runner identity:** OS image, architecture, runner/toolchain identity, command, isolation profile and execution scope.
7. **Execution result:** invocation identity, per-test result, exit status, raw logs/artifact hashes, exclusions, retries and incomplete-evidence markers.
8. **Attester identity:** issuer, credential and authorization scope, issuance context and integrity proof.
9. **Host/release identity where claimed:** deployment image, Host configuration, external dependencies and evidence of the actual boundary being asserted.
10. **Decision binding:** policy/profile/registry snapshot, freshness status, acceptance authority and exact accepted scope.

**Non-transfer rule:** A PASS for source/build/runtime/config/suite/runner tuple X does not establish PASS for tuple Y. Reuse requires a separately authorized semantic-equivalence rule and evidence that its premises hold.

A signature protects the attestation from undetected alteration; it does not prove the named tests actually ran, the signer was authorized, or the artifact loaded by the runner matched the attested artifact. Those are separate links.

## 8. SOURCE / RUNNER / HOST / E3 evidence boundary

| Evidence class | Can support | Cannot establish by itself |
|---|---|---|
| SOURCE | Source contains a guard/order/state relation; unit tests assert intended branch and oracle | Exact blob was built/loaded/executed; external side-effect outcome; OS quota; external trust root |
| RUNNER | Exact manifest ran under named runner/runtime/configuration and produced retained artifacts | Production Host equivalence; actual external service transaction; deployment key custody; universal resource upper bound |
| HOST | Named OS/container/process/IPC/registry/issuer/external-system boundary and configuration were observed | A different Host/deployment; full E3 without exact source/runner/policy/scope linkage |
| E3 ACCEPTANCE | Authorized authority accepted one frozen source/build/runner/Host/policy/evidence scope and recorded exclusions | Any unbound source, runtime, suite, registry, issuer, Host or later deployment |

### Host evidence is required for these claims

- hard CPU/memory/process/file-descriptor/I/O quotas enforced by OS/container/Host;
- cross-process or Host-global reservation and durable recovery;
- actual external side effects and remote idempotency/transaction receipts;
- native/signal/async callback behavior not fully represented by source-level tests;
- issuer key custody, workload identity and real authorization deployment;
- registry bootstrap root, anti-rollback high-water mark, trusted time and revocation freshness;
- deployed logging/IPC/sink durability and failure-domain independence.

Mocks can validate caller handling of a simulated failure. They cannot prove the external system actually provides mocked atomicity, durability, authorization or freshness.

### E3 minimum acceptance oracle

E3 may be asserted only when the acceptance record binds:
- exact source/blob and build artifact;
- exact runtime/config/dependencies;
- immutable conformance suite and runner execution;
- Host/registry/issuer evidence for every Host-level claim;
- observer completeness and raw evidence hashes;
- policy/profile/registry snapshot and freshness;
- reviewer/attester authorization and accepted scope;
- exclusions, UNKNOWN, STALE, IN_DOUBT and NOT TESTABLE results.

A green Runner badge, PR number, signed PASS text or successful mock is not an E3 acceptance record.

## 9. Remaining ambiguity and freeze blockers

1. RC-21 does not define “independent” in terms of shared failure domains, nor durability/acknowledgement/reset semantics of loss accounting.
2. RC-21 does not select how event-generation/materialization work is bounded before retention admission.
3. RC-21 needs a normative assertion-to-critical-event map; otherwise sampling can be interpreted differently.
4. RC-21 re-entry scope needs an explicit supported-context boundary and behavior for missing causal context.
5. RC-16 requires a complete transition table, including actor authorization, amount/ownership deltas, generation, terminal states and recovery.
6. RC-16 must define how external side-effect receipts/idempotency reconcile with ledger state; where impossible, IN_DOUBT is required.
7. RC-17 needs an authorized semantic-equivalence rule and conformance authority; source/build identity alone is provenance, not semantic equivalence.
8. RC-17 must bind exact preflight result to writer's capture/profile/encoder/conformance tuple and operation scope.
9. RC-20 conformance attestation needs a normative schema and trusted issuer; identity chain alone does not establish signer authorization.
10. RC-19/20/22 still depend on subject model, bootstrap root, freshness, issuer/attester authorization and required-evidence policy decisions.
11. E3 authority and exact acceptance decision process are not defined by this draft.
12. Each NOT TESTABLE condition must be carried into final acceptance record rather than silently omitted.

These are decision-owner questions. This reviewer does not choose a loss mechanism, lock/ledger primitive, subject model, trust anchor, registry owner, freshness policy, conformance equivalence, digest grammar or validation order.

## 10. Final verdict and required next edits

**Overall: PARTIAL.**

Before V0.5 can be frozen for these claims, responsible owners should:
1. Define RC-21 loss-channel failure model, capacity, ordering, persistence, reset/acknowledgement and UNVERIFIABLE behavior.
2. Bind each safety assertion to event classes it requires; sampled/missing required events cannot support PASS.
3. Define supported recursion/causal-context propagation scope and degradation behavior.
4. Publish RC-16 transition relation and ownership conservation invariant as normative rules.
5. Define RC-16 recovery outcomes for every ledger/operation/external-side-effect crash window, including IN_DOUBT.
6. Define RC-17 normative semantic-equivalence and conformance authority; bind preflight and writer to same exact execution tuple.
7. Define conformance-attestation schema, issuer authorization and non-transfer rule.
8. Define which claims require Host evidence and make E3 identity chain mandatory.
9. Keep undecided mechanisms/policies explicitly OPEN and normative acceptance NOT TESTABLE until authorized decisions exist.

## 11. Scope compliance

- Reviewed Issue #161 V0.5 baseline comment 7883859397 and fifth-round command comment 7883861846.
- Focused on GH-001 scope: enforcement vs telemetry, RC-21 observer/evidence failure, RC-16 lifecycle/restart/side-effect boundary, RC-17 encoder semantic closure, conformance attestation identity and SOURCE/RUNNER/HOST/E3.
- Assessed RC-16–RC-22 at clause level; did not redo full V0.4 review.
- Produced six contract-level counterexamples with fixture, event oracle, false-positive risk, evidence requirement and NOT TESTABLE condition.
- No engineering source tests, Runner execution, Host test or E3 acceptance was performed or claimed.
- No LIHUOAISYS MAIN, PR #185/#186, other seat branch or engineering source modified.
- No merge, deployment, Core integration, Host integration, external test or expenditure.
- No resource values, policy, loss mechanism, reservation primitive, subject model, trust anchor, registry owner, freshness policy, conformance equivalence, digest grammar or validation order selected.
- No normative vectors created.

**End of GH-001 V0.5 targeted independent review.**