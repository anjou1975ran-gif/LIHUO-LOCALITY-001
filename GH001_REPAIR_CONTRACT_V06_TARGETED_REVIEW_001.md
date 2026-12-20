# GH001_REPAIR_CONTRACT_V06_TARGETED_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001
**Authority:** LIHUOAISYS Issue #161 comment 7884068858
**Baseline:** LIHUOAISYS Issue #161 comment 7884066224
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97 branch

## 1. Executive verdict

**Overall: PARTIAL.** V0.6 is a meaningful contract-structure improvement, but is not yet an executable acceptance contract.

V0.6 corrects a drafting defect in V0.5: it names required artifacts rather than only saying that matters must be defined. It also lists useful minimum fields and makes missing artifacts visible as NOT TESTABLE.

These are distinct claims:
1. A requirement names an artifact.
2. The artifact is actually delivered as a versioned, immutable, authority-bound object.
3. A deterministic validator can check its fields, relations and semantics.
4. The implementation and Host boundary enforce it.
5. Evidence binds the exact artifact to the tested/deployed execution and an authorized E3 decision.

V0.6 substantially improves item 1, partially specifies items 2 and 3, and does not itself establish items 4 and 5.

No engineering source test, Runner execution, Host test, deployment inspection or E3 acceptance was performed. This is contract review and oracle design only.

## 2. Normative Artifact Register — judgments

Status meanings: AGREE = principle sufficiently clear; PARTIAL = fields or intent named but material semantics remain open; DISAGREE = internally unsafe/inconsistent; UNVERIFIABLE = insufficient material to judge. An artifact named but not delivered remains NOT TESTABLE for its guarantee.

| RC | Artifact | Judgment | Remaining blocker |
|---|---|---|---|
| 16 | Reservation Transition Table | PARTIAL | No exhaustive state/transition inventory, actor-authority vocabulary, uniqueness rule or machine-checkable row schema. |
| 16 | Ownership Conservation Oracle | PARTIAL | Dimensions, scope composition, in-flight ownership and linearization/recovery oracle are not instantiated. |
| 16 | Partial Consumption Ledger | PARTIAL | Event ordering, dimensional accounting, irreversible consumption and reconciliation semantics remain open. |
| 16 | Crash/Side-Effect Outcome Matrix | PARTIAL | Four axes and result labels are named, but crash-point enumeration and unique result mapping are absent. |
| 16 | Idempotency & Parent-Child Lifecycle Contract | PARTIAL | Namespace, generation, retention and retry are required, but lifecycle/expiry/reclamation and cross-restart uniqueness are not closed. |
| 17 | Execution Tuple Schema | PARTIAL | Canonical tuple identity, required/optional fields, binding grammar and exact writer invocation comparison are unspecified. |
| 17 | Capture Lifetime Contract | PARTIAL | Backing-store/alias/lifetime concerns are identified; no enforceable snapshot rule or runtime oracle is delivered. |
| 17 | Conformance Applicability Matrix | PARTIAL | Suite-to-profile/runtime coverage is required; no row schema, coverage semantics or invalidation oracle is delivered. |
| 17 | Equivalence Authority | AGREE in principle; decision NOT TESTABLE | Correctly prohibits implementer self-selection; authorized predicate and evidence remain OPEN. |
| 18 | Scan Mode/Work Unit Contract | UNVERIFIABLE | Named, but required fields and executable work-unit oracle are not supplied. |
| 18 | Diagnostic/Evidence Degradation Rule | PARTIAL | Degradation is required, but triggers and deterministic result mapping are absent. |
| 19 | Subject/Generation Schema | PARTIAL | Generation lifecycle, namespace uniqueness, reuse, revocation and capture/content relation are not closed. |
| 19 | Issuer Delegation/Claim Authorization Schema | PARTIAL | Credential chain, delegation constraints, claim scope and revocation proof remain OPEN. |
| 19 | Derived Graph Schema | PARTIAL | Parent/fan-in/fan-out/transform are named; edge identity, cycle, replay and partial-graph outcomes are unspecified. |
| 19 | Atomicity Binding | UNVERIFIABLE | Named without a concrete schema or testable binding relation. |
| 20 | Bootstrap/Root Lifecycle | PARTIAL | Root authority and rotation/overlap/rollback/compromise recovery transitions are not supplied. |
| 20 | Freshness/High-Water Mark Contract | PARTIAL | Monotonicity oracle, replica/fork resolution and offline decision mapping are absent. |
| 20 | Conformance Attestation | PARTIAL | Signer authorization, exact loaded-artifact proof and verification procedure remain incomplete. |
| 20 | Digest/Unknown-Field Matrix | PARTIAL | No actual versioned binding matrix or unique reject/preserve/negotiate rule. |
| 21 | Observer Component Register | PARTIAL | Actual component inventory, ownership, overlap attribution and completeness are absent. |
| 21 | Aggregate Cost Envelope | PARTIAL | No compositional accounting rule proving shared costs are counted exactly once. |
| 21 | Failure-Domain/Loss Matrix | PARTIAL | Actual fault model, failure inventory, injection oracle and acknowledgement/reset transition are absent. |
| 21 | Assertion/Event Coverage Matrix | PARTIAL | No complete assertion inventory or authority-bound criticality mapping. |
| 21 | Causal Context Contract | PARTIAL | Cross-context identity and ordering oracle are not delivered. |
| 22 | Global Dependency Graph | PARTIAL | No canonical node/edge schema, authority validation or global graph verification artifact. |
| 22 | Unique Dispatch Rule | AGREE in principle; decision NOT TESTABLE | Correctly states DAG acyclicity is insufficient; priority or multi-solution rejection remains OPEN. |
| 22 | Attester Authorization | PARTIAL | Credential/scope/revocation verification schema and trust-root evidence are absent. |
| 22 | Required-Evidence Matrix | PARTIAL | No actual matrix or contradiction/UNKNOWN/STALE/REVOKED/IN_DOUBT precedence. |
| 22 | Partial-State Transition Table | PARTIAL | No exhaustive state/event/authority/recovery relation. |
| Cross-RC | SOURCE/RUNNER/HOST/E3 evidence package | PARTIAL | No single package schema, verifier, provenance graph or E3 decision record. |

**Register conclusion:** the inventory is directionally sound, but is not evidence that its artifacts exist. No completed V0.6 normative artifact package was supplied in the baseline comment. Guarantees depending on those artifacts remain NOT TESTABLE.

## 3. Minimum executable-oracle standard

Each normative artifact needs:
- stable artifact ID, schema/version, immutable content identity and supersession relation;
- accountable owner/issuer, authority scope, approval evidence and revocation/freshness rule;
- exact subject/profile/operation/consumer scope;
- closed required/optional fields, types, uniqueness and unknown-field handling;
- cross-artifact references, namespace, cardinality, ordering and referential integrity;
- transition/edge semantics, preconditions, linearization/causal point and terminal behavior;
- deterministic failure mapping;
- exact predicate/fixture/independent verifier;
- evidence class and its limits;
- source/build/runtime/config/suite/runner/Host binding where execution is claimed.

A source assertion proves only that a branch exists in inspected source. It does not prove callers cannot bypass it, authority input is authentic, or deployed processes loaded that source. A mock proves behavior against the mock contract, not the real external service. Post-hoc telemetry does not prove a hard pre-operation bound.

### 3.1 Missing artifact is not the universal failure result

| Situation | Correct result |
|---|---|
| Required artifact not delivered, so no property can be evaluated | NOT TESTABLE |
| Delivered artifact malformed, duplicate identities, forbidden edge/transition or closed-schema violation | REJECT / FAIL |
| Authority missing, untrusted or unverifiable | UNKNOWN / UNVERIFIABLE / HOLD under authorized policy |
| Freshness/high-water mark cannot be established | STALE / UNKNOWN |
| External side-effect or ledger outcome unresolved after crash | IN_DOUBT |
| Required event sampled/dropped without completeness proof | Dependent assertion UNVERIFIABLE |
| Evidence conflicts with another authoritative item | HOLD / REJECT / UNKNOWN under authorized conflict policy |

**Judgment:** V0.6's “undelivered = NOT TESTABLE” is correct as the default for an absent artifact. It is not a universal replacement for REJECT, FAIL, UNKNOWN, STALE, REVOKED, IN_DOUBT or HOLD after an artifact/evidence item has actually been evaluated. RC-22 must bind result precedence; this reviewer does not choose it.

## 4. RC-21 — Aggregate observer budget and loss evidence

The five classes (Generation, Materialization, Transport, Retention, Evidence Integrity) are useful, but component classification does not prove an aggregate bound. One event can cross several components; one component can incur multiple classes. Shared allocations, copies, retries, cleanup and accounting overhead need a canonical cost-event identity and attribution rule.

A sum of component maxima is not automatically a total upper bound if scopes differ or concurrency multiplies shared resources. Unknown/unattributed work must prevent a total HARD_BOUNDED claim. The oracle must distinguish enforced pre-operation quota from a measured envelope observed after work occurred.

The loss matrix also needs a declared fault model. Separate queues can still share process fate, memory pressure, scheduler, kernel, filesystem, host restart, credentials or consumer acknowledgement. V0.6 does not yet provide the full loss-marker lifecycle: sticky-state creation, bounded coalescing, loss-of-loss handling, terminal consumer acknowledgement, ACK replay/loss, reset authority, restart recovery and trace/loss-epoch binding.

Criticality must be derived from an authorized assertion/policy mapping, not caller metadata. If a required event is sampled/dropped, the dependent assertion cannot PASS. Missing parent, sequence gap, unknown context generation and lost terminal marker need equivalent degradation semantics.

Per-thread sequence is not global causal order. The causal contract must distinguish observed, propagated and inferred edges and define loss-of-handoff behavior.

### GH-V06-01 — Individually bounded components, unbounded aggregate under concurrency
- **Fixture:** Two components report finite per-operation envelopes, but concurrent operations share allocator/worker/transport resources and aggregate use grows with concurrency; no global concurrency scope or Host quota is specified.
- **Oracle:** Aggregate claim includes concurrency cardinality and shared resource domain. Without a proven global bound, total cannot be HARD_BOUNDED.
- **False positive:** Summing component maxima while omitting concurrent multiplicity/shared work.
- **Evidence:** SOURCE for accounting relations; RUNNER for concurrency/saturation; HOST for actual process/container quotas and shared resource behavior.
- **NOT TESTABLE:** No component inventory, scope, concurrency envelope or Host evidence.

### GH-V06-02 — Loss marker reset before durable acknowledgement is bound
- **Fixture:** Loss marker is set; consumer ACK is delayed/lost or belongs to an earlier trace epoch; producer resets and restarts.
- **Oracle:** Reset only after verifiable ACK bound to exact trace, loss epoch and terminal incomplete state. Otherwise old trace remains INCOMPLETE/UNVERIFIABLE.
- **False positive:** Treating an in-memory flag or unbound ACK as durable proof.
- **Evidence:** SOURCE for reset state machine; RUNNER for crash/retry/replay; HOST for durable sink/storage and restart guarantees.
- **NOT TESTABLE:** No ACK schema, epoch binding, reset authority or durability evidence.

### GH-V06-03 — Caller downgrades a safety event to non-critical
- **Fixture:** Caller labels reserve-before-write event non-critical; assertion depends on it; sampling/drop removes it while other events remain.
- **Oracle:** Criticality derives from authorized assertion/policy mapping. Missing required event forces dependent assertion UNVERIFIABLE.
- **False positive:** Trusting producer metadata or treating absence as proof of no event.
- **Evidence:** SOURCE/RUNNER for policy binding and sampling; HOST if policy is centrally issued/enforced.
- **NOT TESTABLE:** No immutable assertion inventory, criticality authority or coverage matrix.

**RC-21: PARTIAL.**

## 5. RC-16 — Transition, conservation, partial consumption and crash recovery

The transition row fields are a sound start, but there is no complete state/transition enumeration, invalid-transition rule, actor/delegation authority vocabulary, race conflict rule, observable linearization point, generation reclamation rule or deterministic recovery for partially persisted state.

The conservation invariant also needs dimension-specific semantics. CPU is cumulative consumption; memory may be peak/retained; I/O may be bytes/operations; external actions may be count/value with unknown outcome. These cannot share one generic arithmetic/refund rule.

The categories reserved, consumed, committed, released and remaining/in-flight need an explicit disjointness/overlap relation. A committed operation may also be consumed; those are different lifecycle facts, not necessarily mutually exclusive numeric buckets. Otherwise the ledger may double-count or erase costs.

The four crash axes are appropriate, but actual crash points/commit boundaries are not enumerated. Local ledger idempotency cannot prove remote exactly-once behavior. Unknown external outcome must remain IN_DOUBT where no authoritative receipt/idempotency/transaction protocol exists.

### GH-V06-04 — Parent/child ownership duplicated during concurrent partial consumption
- **Fixture:** Parent splits to child while a parent operation partially consumes the same remainder. Inject crash between parent debit, child record creation and evidence persistence; retry split with same request ID.
- **Oracle:** Each amount unit has one spend-authorized owner; transfer and partial consumption have one linearization result; retry cannot recreate child authority; recovery yields one authoritative state or IN_DOUBT.
- **False positive:** Final sum is conserved after reconciliation while transient double-spend existed.
- **Evidence:** SOURCE for atomic transition/conservation; RUNNER for races, duplicate requests and crash points; HOST for shared durable multi-process ledger/restart.
- **NOT TESTABLE:** No exhaustive transition table, owner generation, linearization point or crash matrix.

### GH-V06-05 — Partial external operation consumed, ledger reports uncommitted and refunds all
- **Fixture:** External operation performs irreversible partial action, then process crashes before ledger commit/evidence write. Recovery treats entire reservation as unused.
- **Oracle:** Consumed/in-flight/committed/released remain distinct; unresolved outcome becomes IN_DOUBT/UNKNOWN; no refund or duplicate retry without authoritative reconciliation.
- **False positive:** Mock models only all-or-nothing success/failure and hides partial completion/uncertain acknowledgement.
- **Evidence:** SOURCE/RUNNER for modeled windows; HOST and actual external receipt/idempotency semantics for real side effects.
- **NOT TESTABLE:** No external protocol proof, partial-consumption model or crash mapping.

**RC-16: PARTIAL.**

## 6. RC-17 — Execution tuple and conformance applicability

V0.6 correctly adds capture identity/generation/content, captured bytes/reference and lifetime, profile/spec, encoder/effective options, runtime/compiler/dependencies, suite/coverage/result, reservation and writer invocation.

Still needed: canonical tuple encoding and identity; required/optional and unknown-field rules; exact loaded executable/module and resolved dependency identities; effective configuration after defaults/environment/runtime overrides; backing-store mutation/alias/reuse evidence during the entire writer read; operation binding against replay; invalidation/re-preflight rules; and proof that the runner actually loaded/executed the attested artifact.

A source/build digest is provenance, not proof of loaded bytes. Runner evidence must bind actual execution to the digest; Host/Release evidence is required when the claim extends to deployment.

A suite PASS applies only to exact suite version and declared coverage. Until an authorized equivalence predicate, scope, expiry and revocation rule exist, cross-build semantic equivalence remains NOT TESTABLE. This reviewer does not select it.

### GH-V06-06 — Attested tuple names build A, runner executes build B
- **Fixture:** Preflight names build A; mutable module/plugin/dependency resolution loads B; Runner logs declared package version but not loaded artifact digest; writer consumes B.
- **Oracle:** Execution result binds actual loaded module/dependency/config and writer invocation. Mismatch invalidates applicability or requires separately authorized equivalence. Unobservable loaded identity means UNVERIFIABLE.
- **False positive:** Signed manifest and successful suite run are treated as proof deployed writer loaded attested bytes.
- **Evidence:** SOURCE for tuple comparison; RUNNER for loaded module/build/runtime/config; HOST/Release for deployed image/dynamic loading.
- **NOT TESTABLE:** No tuple schema, loaded-artifact attestation or capture-lifetime proof.

**RC-17: PARTIAL.**

## 7. Conformance attestation and E3 evidence package

V0.6 names source/blob, build, runtime/config/dependencies, suite/coverage, runner/toolchain, execution result, signer identity/authorization and provenance. This is a sound minimum list, but an E3-verifiable attestation also needs immutable schema/version and attestation ID; signer credential chain and authorized claim/scope; revocation/freshness and trusted-time basis; exact claim/subject tuple; source-to-build provenance; Runner invocation and actual loaded artifact identity; raw result/log hashes and exclusions; Host/Release evidence for deployment claims; policy/profile/registry snapshot; and reviewer authority, accepted scope, exceptions and expiry/revalidation.

A valid signature proves integrity under a key. It does not prove signer authorization, actual test execution or that Host deployment corresponds to the tested Runner tuple.

A list of references is not a verifiable E3 package. It needs a root identity committing to a closed manifest of required evidence objects and exact content identities. Every edge must state what it proves and which claim consumes it. The decision must preserve exact source/build/runtime/runner/Host/policy scope and exclusions, UNKNOWN, STALE, REVOKED, IN_DOUBT and NOT TESTABLE.

### GH-V06-07 — Individually authentic evidence objects refer to different builds/epochs
- **Fixture:** Package includes source commit for build A, Runner result for build B, Host image C, registry epoch N+1 and reviewer approval for policy epoch N. Each object has a valid digest/signature.
- **Oracle:** Verifier checks exact subject/epoch/scope consistency on every required edge. Mismatch cannot produce E3 PASS; result follows authorized REJECT/HOLD rule.
- **False positive:** Individually signed objects are mistaken for one coherent provenance chain.
- **Evidence:** SOURCE for package verifier; RUNNER for build/loaded identity; HOST for deployed image/registry/issuer; E3 for authorized final decision.
- **NOT TESTABLE:** No closed package schema, edge semantics, signer authorization or acceptance authority.

### Evidence classes cannot be upgraded by assertion
- **SOURCE:** source control-flow/dataflow and test assertions; not proof that exact code was built or loaded.
- **RUNNER:** named manifest executed in named runner/runtime/config; not production Host equivalence or real remote-service semantics.
- **HOST:** named OS/container/process/IPC/registry/issuer/external-service boundary; not another Host/deployment.
- **E3:** only the frozen scope accepted by an authorized reviewer with complete evidence; no upgrade of missing evidence or later artifacts.

## 8. Cross-artifact identity consistency

The following relations need mechanical validation:
1. RC-17 capture identity/generation/content = RC-19 subject/generation and RC-21 event subject/context. Equal content digest must not collapse distinct capture events.
2. RC-16 reservation ID/generation/scope = RC-17 preflight tuple, observer events, external receipts and recovery evidence.
3. RC-17 profile/spec = RC-20 registry snapshot and RC-22 required-evidence matrix under compatible policy epochs/consumer classes.
4. RC-17 applicability matrix and RC-20 attestation reference the same immutable suite and coverage map, not display labels.
5. RC-19 delegation, RC-20 registry root and RC-22 attester authorization compose without self-authorization or unverified delegation.
6. Attestation, Runner manifest and Host/Release record refer to one provenance chain; declared runtime version is not loaded runtime identity.
7. RC-21 loss marker, ACK, trace, assertion and E3 manifest bind the same trace/loss epoch and consumer decision.
8. All artifacts share a versioned closed-field policy for security-relevant identity. A consumer cannot ignore an unknown field another component treats as authenticated context.

## 9. Register sufficiency and required next edits

**As inventory of deliverable types: PARTIAL-to-AGREE. As an acceptance oracle: PARTIAL.**

The register itself needs a closed, versioned schema and authority binding. Each row should carry stable artifact ID/schema version, accountable owner/authority slot, subject scope, identity references, validator/oracle reference, failure mapping, evidence class and status. Actual owner names, mechanisms and policy values may remain OPEN; the authority slot cannot be omitted.

Before normative freeze:
1. Version and authority-bind the Normative Artifact Register itself.
2. Classify each item as schema, inventory, state machine, relation, proof/oracle, runtime evidence or decision record.
3. RC-21: add canonical cost-event attribution, overlap semantics, concurrency scope, aggregate oracle and UNKNOWN propagation.
4. RC-21: define loss lifecycle, trace/loss epoch, durable consumer ACK, reset authority and restart recovery.
5. RC-21: bind criticality to authorized assertion/policy inventory.
6. RC-16: supply exhaustive transitions and machine-checkable conservation, including in-flight/partial consumption.
7. RC-16: enumerate crash points and unique recovery results; preserve IN_DOUBT where remote outcome is unproven.
8. RC-17: define canonical tuple identity/comparison/invalidation and actual loaded artifact/effective config/capture lifetime proof.
9. RC-17/20: bind suite, coverage, signer authorization and applicability; equivalence remains NOT TESTABLE until authorized.
10. RC-19/20/22: use one global identity/edge schema.
11. RC-22: define authorized conflict/partial-state mapping and distinguish missing from malformed, stale and unresolved evidence.
12. E3: define closed manifest/root identity and verifier; require Host/Release proof for deployment claims.

No mechanism, budget value, root owner, namespace grammar, equivalence predicate, dispatch priority or evidence policy is selected.

## 10. Scope compliance

- Read Issue #161 V0.6 baseline comment 7884066224 and sixth-round command comment 7884068858.
- Reviewed the Normative Artifact Register and RC-16/17/18/19/20/21/22 artifact requirements.
- Assessed every named artifact with AGREE/PARTIAL/DISAGREE/UNVERIFIABLE, distinguishing requirement quality from actual artifact delivery.
- Produced seven contract-level counterexamples with fixture, oracle, false-positive risk, evidence class and NOT TESTABLE condition.
- Assessed missing-artifact NOT TESTABLE separately from REJECT/FAIL/UNKNOWN/STALE/IN_DOUBT/HOLD.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance was performed or claimed.
- No LIHUOAISYS MAIN, PR #185/#186, other seat branch or engineering source modified.
- No merge, deployment, Core integration, Host integration, external test or expenditure.
- No resource values, policy, loss mechanism, reservation primitive, subject model, trust anchor, registry owner, freshness policy, digest grammar, semantic-equivalence rule, dispatch priority or evidence policy selected.
- No normative vectors created.

**End of GH-001 V0.6 sixth-round targeted contract review.**