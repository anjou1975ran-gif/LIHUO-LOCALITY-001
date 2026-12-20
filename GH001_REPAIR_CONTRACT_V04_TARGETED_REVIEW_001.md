# GH001_REPAIR_CONTRACT_V04_TARGETED_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Task:** Repair Contract V0.4 fourth-round targeted independent review  
**Authority:** LIHUOAISYS Issue #161 comment 7883489135  
**Baseline:** LIHUOAISYS Issue #161 comment 7883486960  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 independent PR #97 branch

---

## 1. Executive verdict

**Overall: PARTIAL — V0.4 materially improves the contract model, but does not yet provide a complete, deterministic acceptance contract for RC-16–RC-22.**

The draft correctly separates observer boundedness from operation correctness; reservation identity/state from actual resource consumption; subject identity from a mutable object reference; descriptor integrity, issuer authenticity, provenance and atomicity; artifact identity, publisher authenticity, registry authorization, conformance identity and revocation/freshness; and semantic validation, canonicalization and digest verification.

The remaining gaps are primarily about converting named properties into observable, reproducible acceptance oracles:

1. RC-21 can retain bounded traces yet lose the exact event needed to prove enforcement ordering. It does not fully define when evidence loss blocks the protected operation versus merely downgrades the evidence.
2. RC-16 names a linearization point and reservation states but does not yet define a complete legal transition matrix, durability scope or the exact boundary between reserved capacity and already-incurred cost.
3. RC-17 requires the same immutable subject, but does not define how capture identity proves that the writer consumes the exact captured bytes rather than rereading mutable source.
4. RC-19 improves subject binding and lifecycle, but issuer authorization, key compromise/revocation timing, transformation lineage and atomicity evidence still depend on unselected trust/capture mechanisms.
5. RC-20 registry authority, freshness, rollback/fork handling and historical verification remain decision-dependent. Artifact digest is not release authorization.
6. RC-22 binds subject/policy/validator fields, but validator authority, policy-registry freshness, attestation replay and acceptance ordering remain open.
7. SOURCE/RUNNER/HOST/E3 are separated conceptually, but the acceptance package needs mandatory binding of exact source, runner, Host, policy/registry snapshot, artifacts and acceptance decision.

No source implementation was tested. No policy, mechanism, resource value, profile, registry owner, descriptor model or validation order is selected.

## 2. V0.4 module-by-module judgment

| Module / clause | Judgment | Reason |
|---|---|---|
| RC-21 Bounded Observer & Evidence Integrity | **PARTIAL** | Bounded retention, drop/sampling, recursion and evidence degradation are required. Missing-event detection and observer-failure action still need deterministic semantics. |
| RC-16 Linearizable Budget Reservation | **PARTIAL** | Reservation identity, ownership and linearization are correctly introduced. Complete state transitions, durability scope and commit/release accounting remain incomplete. |
| RC-17 Same-Source Preflight | **PARTIAL** | Same subject/profile semantics and pre-cost comparator charging are correct requirements. Identity/capture proof and exact byte reuse remain unspecified. |
| RC-19 Snapshot Descriptor Provenance | **PARTIAL** | Integrity/authenticity/provenance/atomicity are correctly separated. Trust roots, issuer authorization, lifecycle rules and atomic capture proof remain OPEN. |
| RC-20 Profile / Registry / Digest Binding | **PARTIAL / NOT TESTABLE for normative acceptance** | The property matrix is better, but registry authority, publisher authorization, freshness, revocation and wire grammar remain unselected. |
| RC-22 Validation Attestation | **PARTIAL** | Exact subject/policy/validator binding is required, but attestation trust, replay/freshness, registry consistency and acceptance state machine are not closed. |
| Evidence Visibility / Evidence Ladder | **AGREE in principle; PARTIAL operationally** | No-promotion rules are correct. Executable evidence-package completeness and E3 authority/scope binding remain incomplete. |

No module is DISAGREE. These are contract-completeness findings, not claims that an implementation has already violated V0.4.

## 3. RC-16–RC-22 minimum executable test plans

### RC-16 — Linearizable Budget Reservation

**Fixtures**
1. Two or more concurrent reservations whose combined amount exceeds the same remaining budget.
2. Two child reservations racing against one parent reservation.
3. Same reservation ID submitted concurrently; then repeated commit, release, cancel and expiry.
4. RELEASED then COMMITTED; COMMITTED then RELEASED; EXPIRED then commit; ABORTED then replay.
5. Parent release while child is active; parent commit while child is uncommitted; child commit after parent closes.
6. Exception after reservation but before cost; after partial work; after irreversible I/O; after peak allocation; after commit but before acknowledgement.
7. Stale reservation replay into a different budget scope or operation ID.
8. Process restart between reserve, cost, commit and acknowledgement if durability is claimed.

**Required event oracle**
- Stable operation ID, budget-scope ID, reservation ID, parent ID, owner identity, requested amount, remaining-before/after, state-before/after, monotonic sequence and linearization evidence.
- Exactly one successful transition for each reservation ID and one authoritative result for each competing reservation.
- Active plus committed reservations cannot exceed the scope's available amount.
- Child reservations are covered by the parent and cannot outlive or outspend its permitted state.
- State transition is atomically checked against prior state; client-side read-then-write is not proof of linearizability.
- Rollback may return unused reserved capacity only. It cannot erase incurred work, peak allocation, I/O or external side effects.
- Lost-ACK retry returns the original authoritative result or rejects; it cannot create a second spend.
- If crash durability is claimed, recovery reconstructs one consistent state from durable evidence.

**False-positive risks**
- Sequential tests miss overcommit races.
- A mutex test in one process does not prove cross-process or Host-wide scope.
- A correct final total does not prove charge preceded the protected operation.
- In-memory uniqueness does not prove uniqueness after restart or across replicas.
- Balance rollback can falsely refund CPU, peak memory or external effects.

**Evidence:** SOURCE for transition/pre-cost/idempotency assertions; RUNNER for repeated concurrency and crash/restart schedules; HOST for shared multi-process/Host budget, durable ledger or OS quota claims.

**NOT TESTABLE when:** budget scope is undefined; concurrency is claimed without an observable atomicity boundary; legal state transitions are not enumerated; or the cost boundary cannot be instrumented before execution.

### RC-17 — Same-Source Preflight and Online Work

**Fixtures**
1. Preflight subject A then writer subject B with identical length but different bytes.
2. ABA schedule: source changes A→B→A while a version counter is reused, omitted or bypassed.
3. Same bytes but changed profile artifact, encoder version, runtime option or normalization behavior.
4. Long common-prefix comparator keys, with budget exceeded inside a comparison chunk.
5. Mutable mapping/list/object changed between preflight and writer.
6. Failure after reservation but before write; partial output; bounded fallback; cleanup failure.
7. Preflight calls a hidden full encoder or materializes complete temporary output before returning length.
8. Writer output differs from estimate due to escaping, Unicode or numeric representation.

**Required event oracle**
- Preflight binds exact captured subject identity, capture/version evidence, profile ID/version, profile artifact, encoder identity/options, computed length and result identity.
- Writer consumes that exact subject and semantics and references the same preflight result/reservation.
- Subject or profile drift invalidates reservation; writer rejects or re-preflights a new immutable capture.
- Capture identity cannot be reused across ABA/restore without incarnation/version evidence.
- Every bounded comparator chunk is charged before execution; post-hoc comparison counts are telemetry only.
- Actual output cannot exceed reservation; fallback and cleanup are included in the ledger scope.
- Event ordering proves reserve/charge precedes materialization, comparison and append.

**False-positive risks**
- Matching object IDs or labels do not prove immutable content.
- Hash equality proves byte equality only for the bytes actually hashed; it does not prove capture authenticity.
- Pre/post version checks can miss ABA or writers bypassing the counter.
- Same function name does not prove same encoder configuration/runtime semantics.
- Measuring length then rereading mutable source is TOCTOU, not same-subject proof.

**Evidence:** SOURCE for capture ownership/encoder flow/pre-cost hooks; RUNNER for mutation/ABA/profile-drift/long-prefix tests; HOST for shared memory, external ingress or cross-process writers; hard CPU deadline requires Host enforcement.

**NOT TESTABLE when:** capture mechanism is undefined; mutability cannot be excluded/detected; profile semantics are not frozen; or native comparator/encoder has no observable pre-cost boundary.

### RC-18 — Bounded Diagnostic Scan

**Fixtures**
1. Exactly N, N+1 and many more unknown members under STOP_AT_N_PLUS_1.
2. Just below, at and above selected scan/work limit under BOUNDED_FULL_SCAN.
3. Long/common-prefix keys, large nested unknown values and hostile hooks if accepted types permit them.
4. Input-order permutations and duplicate/ambiguous keys.
5. Diagnostic output reaches its own byte/entry limit.
6. Observer drops the event at the scan stop boundary.

**Required event oracle**
- Selected mode; members visited; unknowns discovered; diagnostics retained; key bytes/code units examined; comparisons/hash calls; work units; output bytes; termination reason; observer completeness.
- STOP_AT_N_PLUS_1 stops at N+1 discovery and does not claim all unknowns were classified.
- BOUNDED_FULL_SCAN stops at its declared scan/work boundary even when retained output is full.
- No unbounded set, sort, join, repr or serialization of all unknown keys precedes truncation.
- If observer loses the stop event, evidence is incomplete, not silently reconstructed as a complete scan.

**False-positive risks**
- Retaining N diagnostics does not prove only N+1 entries were visited.
- Member count does not bound long-key comparison cost.
- Plain dict/string tests do not prove safety for accepted custom protocols.
- Trace gaps can hide continued scanning.

**Evidence:** SOURCE for iteration/termination hooks and closed accepted types; RUNNER for adversarial stress and pinned runtime; HOST only for claimed CPU deadlines, process quotas or external parser behavior.

**NOT TESTABLE when:** scan mode, accepted type surface or work-unit definition remains OPEN, or actual iteration/termination cannot be observed.

### RC-19 — Snapshot Descriptor Subject, Issuer and Lifecycle

**Fixtures**
1. Valid descriptor for subject A paired with subject B of same size/schema/version.
2. Descriptor copied through serialization, cache, storage, IPC, export/re-import and re-envelope.
3. Descriptor stripped, altered, unknown-version, replayed or replaced by caller-created self-consistent descriptor.
4. Parse, normalize, filter, canonicalize, merge, truncate, re-encode and export; attempt to reuse old descriptor unchanged.
5. Issuer key revoked before issue, after issue, after proof-of-existence, or with unknown effective time.
6. Atomic-only consumer receives OBSERVED_NON_ATOMIC, missing proof or untrusted capture route.
7. Issuer authorized for one subject type/scope attempts issuance for another.
8. Legacy consumer strips unknown descriptor capabilities.

**Required event oracle**
- Exact subject identity/domain; descriptor version; issuer identity; issuer authorization scope; integrity/signature result; provenance chain; transformation identity; atomicity claim/evidence; verification time/trust snapshot; consumer decision.
- Integrity, authenticity, provenance and atomicity are separate results; one TRUSTED boolean cannot hide partial/unknown dimensions.
- Non-identity transformation creates a derived identity/descriptor or follows an explicitly approved transformation rule.
- Caller-created descriptor does not become trusted merely because its digest verifies.
- Unknown, missing, revoked or unauthenticated state fails closed for consumers requiring that property.
- Atomic-only consumers reject absent/inadequate atomicity evidence.

**False-positive risks**
- Hash binding is not issuer authentication.
- Signature validity is not issuer authorization for the subject/scope.
- Signed descriptor does not prove the capture adapter observed an atomic source state.
- Preserved descriptor may be semantically stale after transformation.
- Revocation checked against stale cache may accept an unauthorized issuer.

**Evidence:** SOURCE for binding/lifecycle/consumer gates; RUNNER for tamper/substitution/replay across supported serialization and IPC; HOST for key custody, workload identity, policy trust, revocation freshness and source-writer boundary.

**NOT TESTABLE when:** exact subject model, issuer trust/authorization, provenance rules, transformation contract or atomicity proof route remains undecided. Metadata-only propagation can be tested only as DOCUMENTED_METADATA_ONLY.

### RC-20 — Profile, Registry, Release and Digest Binding

**Fixtures, conditional on policy freeze**
1. Exact artifact bytes/digest match but publisher is unauthenticated or unauthorized.
2. Authorized publisher maps a different artifact to an existing profile ID.
3. Stale registry snapshot after revocation/deprecation; offline verifier without freshness proof.
4. Conflicting replicas, forked mapping, rollback or cache poisoning.
5. Conformance suite changes while profile/spec identity remains unchanged.
6. Profile ID, spec identity, algorithm ID, format ID or envelope metadata mutation.
7. Unknown/revoked profile/algorithm/format silently falls back to default/legacy implementation.
8. Historical signature verification after revocation versus current acceptance after revocation.
9. Double-hash or nested envelope confuses inner/outer preimages.

**Required event oracle**
- Exact artifact bytes/digest; release identity; publisher authentication; authorization decision/scope; registry authority/snapshot/version; freshness proof/time; conformance suite identity; revocation/deprecation; profile dispatch; canonical bytes; digest preimage; algorithm; envelope record; final digest.
- Artifact identity, publisher authenticity, registry authorization, conformance identity and current acceptance are separate checks.
- Every field has an explicit binding rule: digest preimage, approved equivalent protection, dispatch-only, or intentionally excluded with reason.
- Unknown, revoked, stale or conflicting registry state cannot silently ACCEPT/downgrade.
- Historical cryptographic verification and current policy acceptance return different results when criteria differ.
- Compare intermediate bytes and dispatch decisions, not only final digest.

**False-positive risks**
- Digest identifies bytes; it does not authorize publisher/profile mapping.
- Local registry fixture does not prove production registry authority.
- Matching final digest does not prove same preimage grammar or conformance suite.
- Offline verifier cannot infer freshness from a valid old snapshot.
- Signature may remain mathematically valid after signer/release loses current authorization.

**Evidence:** SOURCE for artifact loading/dispatch/no-fallback; RUNNER for independent runtimes and stale/fork/rollback tests; HOST for registry authority, publisher key custody, release authorization, replica/cache consistency, trusted time and revocation.

**NOT TESTABLE now:** registry owner, publisher authorization, trusted time/freshness, profile, wire grammar, digest algorithm and conformance governance remain OPEN. Normative RC-20 acceptance is NOT TESTABLE until authorized decisions and immutable artifacts/vectors exist. This review creates no normative vectors.

### RC-21 — Bounded Observer and Evidence Integrity

**Fixtures**
1. Event density at capacity−1, capacity, capacity+1 and sustained overflow.
2. Variable-size/attacker-controlled fields exceed fixed record size.
3. Sink backpressure, blocked flush, write error, disk full, disconnect and partial write.
4. Re-entrant callback triggers another observation; recursive error reporting.
5. Sampling/drop mode with deterministic event IDs and sequence gaps.
6. Observer disabled/degraded while protected operation is attempted.
7. Observer allocation/formatting failure immediately before/during protected operation.
8. Buffer wraparound, process restart and trace export.
9. Required causal event dropped while unrelated events remain.

**Required event oracle**
- Observer identity/version; event schema; max record size; max retained count/bytes; sequence/event ID; operation ID; observer state; drop/sample counters; truncation marker; sink outcome; recursion state; overhead accounting.
- Boundedness covers observer allocations, formatting, labels, locks, queues, I/O buffers and failure paths—not just retained list size.
- Drop/sampling is detectable by sequence/counter or equivalent completeness mechanism. Missing events cannot be interpreted as events that did not happen.
- Evidence artifact explicitly states COMPLETE, INCOMPLETE, SAMPLED or UNAVAILABLE and reason/scope.
- If safety acceptance depends on an observed event, missing event/order prevents verified status.
- Operation outcome and evidence outcome are separate: operation may reject, abort safely or continue under weaker claim, but cannot be called evidence-complete without required observations.
- Recursion has bounded failure behavior; error reporting cannot recurse through the same unbounded path.
- Observer overhead is included in finite accounting or explicitly excluded with declared blind spot and measured envelope.

**False-positive risks**
- Bounded retained list can hide unbounded transient allocations.
- Drop counter can itself be lost/reset.
- Trace with no violation may have dropped violation event.
- Sampling may preserve aggregate counts but destroy causal ordering.
- External sink success does not prove local observer memory bounded.
- Instrumentation-on/off timing comparison quantifies perturbation but does not prove absence of semantic observer effects.

**Evidence:** SOURCE for bounded records/counters/recursion/failure semantics; RUNNER for saturation/backpressure/failure/re-entry/restart and completeness tests; HOST for sink durability, process quotas, filesystem/IPC/network buffers and deployed logging pipeline.

**NOT TESTABLE when:** no event-completeness mechanism exists; required causal event cannot be observed; observer-failure behavior is unspecified; or observer hot-path costs cannot be bounded or declared UNKNOWN.

### RC-22 — Validation Attestation and Acceptance State Machine

**Fixtures**
1. Attestation for subject A replayed with subject B of same length/schema shape.
2. Same subject under schema/policy v1 then v2; replay old attestation under v2.
3. Validator implementation/version mismatch, compromised or unauthorized validator identity.
4. Subject mutation between semantic validation and canonicalization/digest verification.
5. Canonicalizable but semantically invalid input: missing required field, domain-invalid value, policy-invalid combination.
6. Semantic validation passes but canonicalization fails; canonical bytes exist but digest fails; digest matches but semantic validation is absent.
7. Policy registry changes/revokes policy between validation and acceptance.
8. Attestation replay after expiry, validator revocation, policy deprecation or trust-root rotation.
9. Validation under one profile reused under another.
10. Acceptance retry after lost acknowledgement or partial persistence.

**Required event oracle**
- Exact subject identity/version; schema/policy identity/version; validator identity/version and authorization; validation result; canonical profile identity; canonicalization result; digest algorithm/preimage identity and verification; registry/trust snapshot; issue/expiry/revocation/freshness; acceptance state/transition.
- SEMANTIC_VALIDATED, CANONICALIZED and DIGEST_VERIFIED remain independent; none implies another.
- Attestation binds exact subject and policy/schema/validator; caller-supplied validated=true is not authority.
- If subject can change after validation, use immutable capture/common linearization or revalidate/reject before canonicalization/acceptance.
- Acceptance requires exact policy-selected evidence states; missing/UNKNOWN cannot become PASS implicitly.
- Policy/validator revocation or version drift follows explicit freshness rules; stale state cannot silently accept.
- Transitions and retries are idempotent/auditable; lost ACK cannot create a second/different acceptance.

**False-positive risks**
- Correct subject hash can come from unauthorized validator.
- Validator version string does not prove loaded implementation bytes.
- Validation A and canonicalization B may pass locally while referring to different subjects.
- Digest match does not prove semantic validity.
- Policy ID without registry snapshot/freshness does not prove policy current at acceptance.
- Boolean validated=true hides which schema/policy/validator/subject was checked.

**Evidence:** SOURCE for binding/dispatch/state transitions; RUNNER for multi-runtime replay, mutation, policy drift, invalid-but-canonicalizable and lost-ACK tests; HOST for policy authority/freshness, validator identity, key custody, revocation and trusted time.

**NOT TESTABLE when:** policy/schema governance, validator trust, attestation authenticity/freshness or acceptance ordering remains undefined.

## 4. Concrete cross-clause counterexamples

These are reproducible contract-level counterexamples/test designs, not claims that V0.4 implementation has exhibited them.

### GH-V04-01 — Observer drops the only pre-charge event
**Fixture:** Observer reaches capacity immediately before a protected allocation. The event recording RESERVE_BEFORE_ALLOCATE is dropped; allocation occurs; later events remain.  
**Failure:** Retained trace is bounded but cannot establish whether reservation preceded allocation. Treating the missing event as no-cost or reporting the operation verified confuses telemetry with enforcement.  
**Oracle:** Sequence-gap detection, explicit INCOMPLETE/SAMPLED status, operation/evidence separation, and rejection of causal claims whose required event is missing.  
**False positive:** A dropped-events counter is insufficient if it can reset, be lost or is not bound to the exported trace.  
**Evidence:** SOURCE pre-cost/completeness logic; RUNNER saturation/drop injection; HOST sink durability/logging pipeline.  
**NOT TESTABLE:** No trustworthy completeness mechanism or observable pre-cost hook.

### GH-V04-02 — Reservation locally linearizable, duplicate spend after restart
**Fixture:** Process reserves R and performs work; crashes after cost but before durable commit/receipt. Restarted worker uses a fresh in-memory ledger and grants R again.  
**Failure:** Each process passes local tests while combined scope overspends. State labels alone do not define durable idempotency.  
**Oracle:** Reservation/operation identity survives recovery; durable linearization is authoritative; replay returns prior result or rejects; incurred cost is not refunded.  
**False positive:** Two threads against one in-memory ledger do not prove restart or cross-process uniqueness.  
**Evidence:** SOURCE recovery/idempotency; RUNNER crash/restart/replay; HOST durable store and replica consistency.  
**NOT TESTABLE:** Claimed durability/cross-process scope without authoritative durable ledger.

### GH-V04-03 — Same subject label, different writer bytes
**Fixture:** Preflight captures object labelled subject-42 and reserves capacity. Mutable source changes; writer rereads new bytes while preserving same label/version string.  
**Failure:** Preflight and writer report same ID but do not consume same immutable subject.  
**Oracle:** Identity binds exact captured subject consumed by writer; writer uses captured bytes/reference rather than rereading mutable source; drift invalidates reservation.  
**False positive:** Object IDs, version labels or equal lengths do not prove exact byte identity/immutability.  
**Evidence:** SOURCE capture ownership/data flow; RUNNER mutation/ABA; HOST shared memory/ingress/cross-process boundary.  
**NOT TESTABLE:** No immutable capture or source-writer linearization mechanism.

### GH-V04-04 — Valid signature, unauthorized snapshot issuer
**Fixture:** Caller has a valid signing key but lacks authority for the source/scope. It creates a descriptor bound to exact bytes and signs it. Integrity/signature pass.  
**Failure:** Consumer collapses signature validity into authorization and accepts unauthorized issuer.  
**Oracle:** Separate signature validity from issuer authorization, subject/scope delegation, provenance and atomicity.  
**False positive:** Signature valid/hash matches does not prove issuer was authorized.  
**Evidence:** SOURCE authorization gate; RUNNER unauthorized-scope/substitution; HOST trust root/key custody/workload identity.  
**NOT TESTABLE:** Issuer authorization registry/trust root undefined.

### GH-V04-05 — Historical signature valid, current profile revoked
**Fixture:** Offline verifier loads old signed registry snapshot mapping profile P to artifact A. P was later revoked; no freshness proof exists; digest matches old profile.  
**Failure:** Historical signature verification is confused with current acceptance.  
**Oracle:** Separate HISTORICAL_CRYPTOGRAPHICALLY_VALID from CURRENTLY_ACCEPTED; stale/unknown freshness returns STALE/UNKNOWN or policy-defined rejection, never implicit current ACCEPT.  
**False positive:** Valid signature and exact digest do not prove current authorization.  
**Evidence:** SOURCE state distinction/no fallback; RUNNER stale/fork/rollback; HOST registry authority/time/revocation/replica freshness.  
**NOT TESTABLE:** Registry authority/freshness/revocation timing OPEN.

### GH-V04-06 — Validation attestation replayed after policy change
**Fixture:** Subject S passes P-v1 and receives attestation. P-v2 changes a constraint. Old attestation is replayed against P-v2; consumer checks subject identity and validated=true only.  
**Failure:** Exact subject binding exists but policy identity/version binding is missing or ignored.  
**Oracle:** Attestation binds schema, policy, validator and subject; acceptance checks exact policy identity/freshness; mismatch requires revalidation.  
**False positive:** Subject hash equality does not prove same validation rules.  
**Evidence:** SOURCE policy-bound attestation; RUNNER policy drift/replay; HOST policy registry authority/freshness.  
**NOT TESTABLE:** Policy lifecycle, validator trust or acceptance freshness undefined.

## 5. SOURCE / RUNNER / HOST / E3 evidence chain

| Class | Minimum claim it can support | Cannot establish alone |
|---|---|---|
| SOURCE PASS | Inspected source contains guard/order/state transition and source tests assert it | That exact blob ran; OS/Host quotas; production ingress; external issuer/registry trust |
| RUNNER EXECUTION VERIFIED | Frozen source manifest ran under named OS/runtime/configuration with retained execution artifacts | Production Host equivalence; upstream proxy buffering; external registry/key authority; universal hard bounds |
| HOST VERIFIED | Named deployment Host/IPC/registry/issuer boundary and configuration were independently observed | Full E3 acceptance without policy/source/runner/scope gates |
| E3 ACCEPTANCE | Authorized authority accepted exact frozen scope/evidence package and recorded exclusions | Any different source, runner, Host, policy snapshot, profile, issuer or deployment |

**Minimum binding package**
- Repository, exact commit SHA and tree identity; branch name is navigation only.
- Exact source/test/harness/generated-code blob manifest.
- Runner OS image, interpreter/compiler, dependencies and lockfile.
- Command, configuration and relevant environment.
- Host identity/configuration snapshot, IPC/process scope and external trust dependencies where claimed.
- Policy/profile/registry snapshot identity and freshness evidence.
- Observer configuration, completeness status and raw artifact hashes.
- Fixtures, expected oracle, actual result, exclusions and NOT TESTABLE items.
- Independent reviewer identity and acceptance authority/decision record.

A PR number, branch name, green badge or commit message is not source/execution identity.

**Evidence completeness rule**
- Missing required event is not a zero-cost event.
- Truncated artifact is not complete.
- Sampled trace cannot prove causal ordering unless required events are guaranteed preserved.
- Runner success means execution completed, not every oracle passed.
- Contract PASS is not E3 acceptance.
- E3 applies only to named source, runner, Host, policy and evidence scope.

## 6. Hard upper bound vs measured envelope

- **PROVEN_UPPER_BOUND:** finite reviewed model plus enforcement before every in-scope cost, assumptions/exclusions explicit.
- **MEASURED_ENVELOPE:** measured result for named workload, runner, runtime, allocator, observer configuration and measurement method.
- **HOST_QUOTA_BOUNDED:** actual OS/container/Host enforcement with configuration and runtime evidence.
- **SOURCE_OBSERVED:** exact source-path counters/events; unobserved native/async/Host work remains outside the claim.
- **UNKNOWN:** relevant cost/boundary not adequately observed or bounded.

Event count/retained bytes may be source-level bounds only if every path is closed and precharged. RSS peak is a measured envelope, not mathematical maximum. Work-unit count is not wall-clock deadline. Process-local ledger is not multi-process quota. Descriptor signature validity is not Host key custody. Registry snapshot validity is not freshness. Validation attestation integrity is not validator authorization.

The observer must appear in the resource model. If its cost is excluded, the exclusion and narrowed evidence claim must be explicit.

## 7. Cross-clause ambiguities that can produce different implementations

1. Observer failure: does drop/backpressure abort the protected operation or allow it to continue with evidence downgraded?
2. Observer completeness: are sequence numbers, durable counters, independent sink receipts or another mechanism authoritative?
3. RC-16 transition matrix: the named states do not enumerate all permitted transitions and terminal-state behavior.
4. Reservation vs spend: does COMMITTED mean capacity consumed, work accepted or transaction finalized? What is released after partial work?
5. RC-17 subject identity: content digest, immutable buffer handle, versioned object, capture receipt or combination prove different properties.
6. RC-17 profile freshness: if registry changes after preflight but before write, is old profile valid for this operation?
7. RC-18 inherited scan mode: V0.4 says selected mode explicit but does not select STOP_AT_N_PLUS_1 or BOUNDED_FULL_SCAN.
8. RC-19 transformation: derived identity vs approved transformation contract lacks defined equivalence classes and provenance updates.
9. RC-19 revocation: revocation may affect new issuance, current acceptance, historical verification or all three; effective-time rules remain OPEN.
10. RC-20 offline freshness: no trusted time/current registry proof means a verifier cannot infer a signed snapshot is current.
11. RC-20 suite drift: compatibility criteria for a non-normative conformance-suite update remain undefined.
12. RC-22 validation freshness: policy version may be bound but how current it must be at acceptance is unspecified.
13. RC-22 validator trust: implementation/version binding does not prove validator authorization, integrity or expected loaded artifact.
14. E3 authority: evidence package is described, but authority and exact decision process to declare E3 ACCEPTED are unspecified.
15. Cross-clause replay: reservation IDs, descriptor identities, registry snapshots and validation attestations all need operation/subject/scope binding.

These are decision-owner questions; this reviewer does not choose mechanisms.

## 8. Required additions before V0.4 can be frozen

1. Add complete RC-16 legal state-transition table, terminal-state semantics and retry/recovery rules.
2. Define budget concurrency/durability scope; separate reservation, actual spend, peak resource and irreversible side effects.
3. Define RC-17 subject-capture proof and require writer to consume captured object/bytes, not reread mutable source.
4. Select RC-18 scan mode and exact work units before acceptance.
5. Define RC-19 issuer authorization/trust checks, transformation lifecycle and revocation semantics.
6. Define RC-20 current-vs-historical verification, registry freshness/rollback and conformance governance before normative tests.
7. Define RC-21 evidence completeness, sequence-gap authority and operation behavior under observer failure.
8. Define RC-22 validator authorization, attestation freshness/replay, policy consistency and acceptance states.
9. Make exact source/runner/Host/policy/artifact binding mandatory in E3 evidence package.
10. Every test report states fixture, oracle, failure condition, scope, false-positive risk, evidence class and NOT TESTABLE reason.
11. Incomplete/truncated/sampled evidence fails any acceptance criterion requiring complete causal ordering.
12. Preserve UNKNOWN rather than filling undecided mechanisms with assumptions.

## 9. Final verdict

| Requirement | Verdict | Acceptance readiness |
|---|---|---|
| RC-16 Linearizable Budget Reservation | **PARTIAL** | After state-transition matrix, budget scope and recovery semantics are frozen |
| RC-17 Same-Source Preflight | **PARTIAL** | After subject capture/identity and profile semantics are fixed |
| RC-18 Bounded Diagnostic Scan | **PARTIAL** | After mode, accepted types and work units are selected |
| RC-19 Snapshot Descriptor Provenance | **PARTIAL** | After issuer trust, transformation lifecycle and atomicity proof route are defined |
| RC-20 Profile/Registry/Digest Binding | **NOT TESTABLE for normative acceptance** | Requires authorized profile, registry, freshness, conformance and wire decisions |
| RC-21 Bounded Observer & Evidence Integrity | **PARTIAL** | After evidence completeness and observer-failure semantics are explicit |
| RC-22 Validation Attestation | **PARTIAL** | After validator trust, policy freshness and acceptance state machine are frozen |

**Overall: PARTIAL.** V0.4 is a materially stronger design draft, but not yet a fully executable normative acceptance contract. The remaining weakness is the gap between a named property and a reproducible oracle at the actual cost, trust or state-transition boundary.

## 10. Scope compliance

- Reviewed Issue #161 V0.4 baseline and fourth-round task only.
- Assessed every V0.4 added/rewritten module.
- Produced minimum plans for RC-16–RC-22 with fixtures, event oracles, false-positive risks, SOURCE/RUNNER/HOST requirements and NOT TESTABLE conditions.
- Documented six concrete counterexamples and cross-clause ambiguities.
- No engineering source test executed; no SOURCE PASS or RUNNER execution claim made.
- No LIHUOAISYS MAIN, PR #185/#186, other seat branch or engineering source modified.
- No merge, deployment, Core integration, Host integration, external test, expenditure or publication.
- No policy, resource value, parser, lock primitive, profile, wire grammar, registry owner, descriptor mechanism, revocation policy or validation order selected.
- No normative vectors created.
- Prior GH-001 V0.2/V0.3 reports and historical evidence remain unchanged.

**End of GH-001 V0.4 targeted independent review.**
