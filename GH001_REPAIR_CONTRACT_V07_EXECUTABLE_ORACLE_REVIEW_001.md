# GH001_REPAIR_CONTRACT_V07_EXECUTABLE_ORACLE_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Authority:** LIHUOAISYS Issue #161, Comment 7884194754  
**Baseline:** Repair Contract V0.7 design draft; V0.6 Comment 7884066224; GH-001 V0.6 report  
**法位：** DESIGN REVIEW / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97 branch  
**Scope:** Minimum executable oracles for V0.7 envelope/readiness/runtime taxonomy, typed identity/trust graph, RC-16/17/21 accounting and execution, loss lifecycle, crash/restart recovery, SOURCE/RUNNER/HOST enforcement and E3 evidence.

---

## 1. Executive verdict

**Overall: PARTIAL — V0.7 materially improves the contract architecture, but its named schemas still need executable acceptance predicates and authority-bound lifecycle evidence before normative freeze.**

V0.7 directly addresses several findings from the sixth round:
- it separates artifact existence, authorization, effectiveness, testability and runtime disposition;
- introduces a common immutable normative-artifact envelope;
- requires typed global identities rather than relying on same-name strings;
- binds RC-16 reservation charges and RC-21 observer charges to a common accounting operation identity;
- expands RC-21 into resource dimensions, charge ownership, aggregate envelope and loss epoch lifecycle;
- requires RC-17 writer-read proof rather than treating a handle/generation as proof of unchanged bytes;
- expands the global trust graph, root lifecycle, derived graph completeness and dispatch/evidence decisions.

These are substantial improvements. The remaining gap is not primarily another list of fields. It is the absence of a fully specified, deterministic oracle that can consume the actual artifact set and decide:
1. whether each object is structurally valid;
2. whether its issuer/authority and effective interval are valid for the consumer;
3. whether cross-artifact references resolve to the same typed subject, operation, epoch and scope;
4. whether exactly one allowed transition/disposition applies;
5. whether the implementation enforced the accepted rule at the actual boundary;
6. whether the evidence package proves the exact execution/deployment being claimed.

The V0.7 document explicitly remains DESIGN DRAFT / DECISIONS OPEN / NOT ACCEPTED / NO IMPLEMENTATION AUTHORITY. This review does not promote it to an accepted contract.

**No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance were performed.** The oracles below are contract-level acceptance designs and counterexamples, not claims about current implementation behavior.

## 2. V0.7 clause assessment

| V0.7 area | Judgment | Minimum remaining oracle/acceptance gap |
|---|---|---|
| §1 Normative Artifact Envelope | **PARTIAL** | Immutable content and mutable lifecycle status need separation. Status transitions need append-only, authority-bound records with a unique transition oracle. |
| §2 Readiness vs Runtime taxonomy | **AGREE in principle / PARTIAL as executable rule** | The separation is sound. Mapping still needs a closed, versioned decision table, precedence, consumer scope and a totality/ambiguity validator. |
| §3 Typed Global Identity | **PARTIAL** | Typed namespace is sound; equality, generation reuse, issuer rotation, cross-namespace resolution and collision/replay behavior need executable predicates. Canonical wire grammar may remain OPEN. |
| §4.1 Resource Dimension Ontology | **PARTIAL** | Dimensions are correctly separated; unit compatibility, interval/aggregation semantics and version migration/conversion oracle remain OPEN. |
| §4.2 Charge Ownership & Aggregate Envelope | **PARTIAL** | Shared operation identity is necessary but insufficient: unique charge identity, ownership transfer, exactly-once settlement, deduplication and missing-charge reconciliation need a ledger oracle. |
| §4.3 Failure-Domain Claim | **PARTIAL** | Fault-model binding is correct; graph closure, covered/excluded fault-set semantics and evidence adequacy need validation. |
| §4.4 Loss Epoch Lifecycle | **PARTIAL** | Lifecycle fields are appropriate; ACK durability level, watermark, trace/consumer binding, reset preconditions and crash recovery result need deterministic rules. |
| §4.5 Assertion/Event Coverage | **AGREE in principle / PARTIAL as executable rule** | Caller cannot authorize criticality; policy authority, complete required-event inventory, sampling semantics and assertion degradation mapping need an oracle. |
| §5.1 Multi-generation Ownership | **PARTIAL** | Arbitrary-depth graph is the right scope; unique active spend authority and atomic transfer across generations need a concurrency/recovery oracle. |
| §5.2 Multi-dimensional Partial Consumption | **PARTIAL** | Separate dimensions and lifecycle counters are correct; overlap/disjointness, in-flight measurement and reconciliation semantics are not yet fixed. |
| §5.3 Crash Outcome Matrix | **PARTIAL** | Correct axes; needs reachable-state coverage, one result per recovery observation, precedence and proof against duplicate external effects. |
| §5.4 Cross-contract Charge Binding | **PARTIAL** | Typed relationships are needed; same operation ID alone does not prevent duplicate or missing charge records. |
| §6 Capture Lifecycle / Writer Read Proof | **PARTIAL** | Stronger than V0.6, but proof must bind the exact bytes consumed throughout the actual writer read, not just a pre/post hash or stable handle. |
| §6 Conformance Applicability | **PARTIAL** | Correctly binds suite/profile/runtime/config/loaded artifact; freshness, revocation, effective configuration and authorized equivalence decision need a verifier. |
| §7 Global Trust Graph | **PARTIAL** | Typed edges are appropriate; graph completeness and authorization path must be validated against a trusted root and exact snapshot. |
| §7 Root Lifecycle | **PARTIAL** | Rotation/rollback/compromise cases are named; transition authority, epoch continuity and conflicting snapshot disposition remain OPEN. |
| §7 Derived Graph Completeness | **PARTIAL** | Expected parent set is necessary; completeness commitment must be authenticated and scope-bound, not inferred from supplied nodes. |
| §7 Digest/Unknown Fields | **PARTIAL** | Critical unknown fields must not be silently ignored; compatibility/negotiation behavior and authenticated-context semantics need a closed matrix. |
| §7 Dispatch / Required Evidence | **PARTIAL** | Deterministic tie-break and evidence rows are required; unresolved multiple orderings or missing/contradictory rows must not yield ACCEPT. |
| §8 Artifact Register | **PARTIAL** | Better row fields; exact artifact instances, lifecycle records, consumer applicability and register self-validation remain to be delivered. |
| §9–10 Review boundary | **AGREE** | Scope correctly keeps implementation and policy decisions outside this review. |

## 3. Core minimum executable-oracle pattern

Every V0.7 artifact needs a validator that can operate on a frozen input set. The validator must not fill in missing policy or resolve ambiguity by implementation preference.

Minimum result shape for each validation claim:

- **subject:** typed identity of the exact artifact/operation/capture/trace/graph being evaluated;
- **rule:** immutable rule/schema/policy identity and version;
- **scope:** consumer, profile, operation and validity interval;
- **inputs:** exact artifact identities/digests and provenance references;
- **predicate:** deterministic structural, authority, relation, transition or execution check;
- **result:** one authorized disposition, with reasons and failed predicates;
- **evidence:** SOURCE/RUNNER/HOST/E3 class, raw object identities and limitations;
- **replay identity:** validator version, invocation identity and exact input snapshot.

For each rule, the acceptance suite must contain:
1. at least one valid fixture;
2. one minimal invalid fixture;
3. one boundary/expiry/replay fixture;
4. one missing-evidence fixture;
5. one conflicting-evidence fixture where relevant;
6. one restart/concurrency fixture where state or side effects are involved.

A test suite that exercises only valid fixtures cannot demonstrate rejection behavior. A validator that returns a result without recording the exact input snapshot cannot be independently replayed.

### 3.1 Artifact envelope: immutable content vs lifecycle

V0.7 calls the envelope immutable while listing a status that moves through DRAFT, SUBMITTED, AUTHORITY_ACCEPTED, EFFECTIVE, SUPERSEDED and REVOKED, plus validation and acceptance references. If status is mutated in-place, the envelope is not immutable. If the envelope is immutable, the lifecycle cannot be represented by editing the same object.

**Minimum oracle:** freeze the artifact payload and content digest once issued; represent every lifecycle change as a separate immutable, typed, authority-signed transition/decision record referencing the exact artifact ID, schema version and digest. Verify allowed predecessor/successor transitions, actor authority, effective time, revocation/supersession references and no conflicting terminal states. A current-status view is a deterministic projection of the append-only records, not the authority source itself.

This does not prescribe a signature algorithm, timestamp primitive or root owner. Those remain OPEN.

### 3.2 Readiness/runtime mapping must be total and non-ambiguous

The taxonomy is materially better than using NOT TESTABLE for all failures. However, the mapping needs a closed decision table per consumer/profile. For every applicable input condition, the validator must identify one result or explicitly return a non-accepting ambiguity disposition.

**Minimum oracle:** for each consumer class and policy version, check that:
- every required condition combination is covered or explicitly classified as unresolved;
- no input matches two incompatible terminal results without an authorized precedence rule;
- no missing/invalid/stale/revoked/unknown/in-doubt evidence path can map to ACCEPT;
- NOT TESTABLE is a readiness status, never a runtime success;
- the returned result includes the exact rule and evidence snapshot used.

When precedence is OPEN, the correct result is NOT TESTABLE/HOLD/UNKNOWN as authorized by the still-applicable contract; no consumer may invent ACCEPT.

## 4. Seven concrete counterexamples and oracles

### GH-V07-01 — Immutable artifact envelope with mutable status or conflicting lifecycle histories

- **Fixture:** One artifact payload has a fixed content digest. Two lifecycle records are presented: one says AUTHORITY_ACCEPTED then EFFECTIVE; another, issued by an unauthorized or stale actor, says REVOKED or changes effective interval. Alternatively, the same envelope is edited in place to change status without changing its declared identity.
- **Oracle:** Artifact payload digest remains stable. Lifecycle projection accepts only authority-valid, correctly ordered transitions for the exact artifact identity and validity interval. Conflicting/unverifiable transition histories cannot produce EFFECTIVE/ACCEPT.
- **False-positive risk:** Treating a mutable status field, PR approval, file existence or self-declared acceptance as authority acceptance.
- **Evidence:** SOURCE for envelope/lifecycle validator; RUNNER for replay, ordering and expiry fixtures; HOST for trusted authority/credential and durable status-record boundary; E3 for the exact authorized acceptance decision.
- **NOT TESTABLE:** No lifecycle transition schema, authority record, validity/freshness rule or deterministic conflict mapping.

### GH-V07-02 — One operation is charged twice or omitted across RC-16 and RC-21

- **Fixture:** A single operation consumes a reservation and generates observer materialization/transport/retention work. RC-16 records a resource debit; RC-21 emits two overlapping charge records from different components. In a retry variant, one record is replayed. In a loss variant, the reservation debit exists but the observer charge event is missing.
- **Oracle:** The accounting reconciler binds all records to one typed accounting operation, but distinguishes unique charge IDs, resource dimensions, charge owners and stage intervals. Every charge has one authoritative owner/settlement state; duplicate charge IDs or repeated settlement are rejected; missing required meter coverage makes aggregate result UNKNOWN/UNVERIFIABLE, not zero. Reservation and observer accounting neither double-count the same charge nor erase distinct real costs.
- **False-positive risk:** Using a shared operation ID as if it were a deduplication key for all charges; summing component totals without overlap semantics; treating absent observer telemetry as zero cost.
- **Evidence:** SOURCE for ledger/reconciliation invariants; RUNNER for retry, duplicate event, partial write and loss schedules; HOST for actual shared resource meters, process/allocator behavior and durable ledger boundary; E3 for accepted accounting policy and exact scope.
- **NOT TESTABLE:** No charge identity/ownership-transfer/settlement schema, resource ontology or complete meter coverage evidence.

### GH-V07-03 — Writer reads mutated bytes after Preflight capture

- **Fixture:** Preflight captures a subject reference and computes a digest. Before or during Writer consumption, the backing store changes. Include ABA mutation (bytes change and are restored), alias reuse, concurrent mutation and multi-chunk streaming read. The handle, ID or generation label remains unchanged.
- **Oracle:** The execution record proves the exact byte sequence/reference generation actually consumed by the Writer is the one bound to the accepted capture, over the complete read interval. A handle or pre/post digest alone is insufficient if mutation can occur between checks or during reads. If exact consumed bytes cannot be established, conformance is UNVERIFIABLE and cannot ACCEPT.
- **False-positive risk:** Hash-before/hash-after, same pointer, same object ID or same generation label is treated as proof of read immutability; ABA or chunk mutation escapes detection.
- **Evidence:** SOURCE for capture/read contract and writer dataflow; RUNNER for concurrent mutation/alias/ABA and multi-chunk fixtures; HOST for actual memory-mapping/shared-memory/file/IPC behavior where relevant; E3 for accepted capture model and exact execution claim.
- **NOT TESTABLE:** No capture lifecycle state machine, immutable-read guarantee, read receipt/proof schema or actual loaded writer identity.

### GH-V07-04 — Loss acknowledgement replayed across epochs or consumer identities

- **Fixture:** Trace T1/loss epoch E1 receives an ACK. The ACK is replayed for trace T2/epoch E2, or an ACK from consumer C1 is reused for C2. Producer restarts between ACK receipt and durable acknowledgement persistence, then clears the loss marker.
- **Oracle:** ACK is bound to exact trace identity, loss epoch, terminal marker identity/sequence watermark, consumer identity and required acknowledgement durability level. Reset is permitted only after the required ACK is durably verified for that same epoch. Restart preserves any unacknowledged loss as incomplete.
- **False-positive risk:** Treating ACK presence or an in-memory boolean as durable consumer receipt; ACK replay clears a different trace's loss.
- **Evidence:** SOURCE for epoch/ACK/reset state machine; RUNNER for replay, crash, duplicate and reordered ACK; HOST for durable sink and restart/storage semantics; E3 for fault model and accepted completeness claim.
- **NOT TESTABLE:** No terminal-marker schema, ACK durability semantics, epoch binding or reset authority.

### GH-V07-05 — Multi-generation parent/child transfer creates transient double spend authority

- **Fixture:** Reservation P is split to child C1; C1 is split to C2 while P or C1 has an in-flight consumption. Inject concurrent transfers, duplicate request replay, parent close and crash between ownership update and evidence persistence.
- **Oracle:** Across the entire parent-child graph, every spendable amount has at most one active spend authority at every linearization point. Transfer consumes the source authority exactly once; stale generation/replayed request cannot recreate it. Recovery returns one authoritative owner graph or a non-accepting IN_DOUBT/UNKNOWN state.
- **False-positive risk:** Checking only final aggregate conservation after reconciliation; transient overlap permits concurrent spend before reconciliation.
- **Evidence:** SOURCE for ownership/transition logic; RUNNER for race, crash and replay schedules; HOST for multi-process durable ledger/locking/transaction behavior; E3 for accepted reservation semantics.
- **NOT TESTABLE:** No exhaustive multi-generation transition table, generation reuse rule, linearization proof or crash recovery matrix.

### GH-V07-06 — Signed trust graph is incomplete or rooted in a rolled-back snapshot

- **Fixture:** Every presented node/edge has a valid signature, but a required delegation parent is omitted; a child claim exceeds the parent's scope; a revoked issuer appears through an old registry snapshot; or a locally acyclic subgraph is part of a cyclic global graph. In a rollback variant, a previously valid root/registry epoch is replayed.
- **Oracle:** Verifier starts from an authorized root snapshot and validates graph completeness commitment, typed node/edge references, grantor authority, grantee/claim/scope, validity/revocation and global cycle/ambiguity conditions. Missing required parents or unverifiable root freshness cannot produce ACCEPT. Individually valid signatures do not substitute for a valid complete authorization path.
- **False-positive risk:** Verifying signatures independently, accepting a caller-supplied partial graph as complete, or checking cycles only within a local module.
- **Evidence:** SOURCE for graph/authority-path validator; RUNNER for omitted-parent, overbroad-delegation, cycle and rollback fixtures; HOST for root provisioning, registry persistence/freshness and issuer revocation boundary; E3 for the authorized trust snapshot and acceptance decision.
- **NOT TESTABLE:** No effective trust root, root lifecycle evidence, graph completeness commitment, delegation schema or freshness oracle.

### GH-V07-07 — Crash recovery matrix has overlapping rows or omits a reachable external outcome

- **Fixture:** External side effect may have partially completed; local reservation is durable but operation commit/evidence write are not. Recovery observation matches two matrix rows with different dispositions, or matches no row. Repeat with lost response, delayed receipt, process restart and idempotent retry.
- **Oracle:** For every reachable recovery observation, exactly one authorized disposition is selected. No row overlap with contradictory outcomes; no reachable state is uncovered. External outcome unknown remains IN_DOUBT/UNKNOWN; refund/retry/commit cannot be inferred from local ledger state alone. Exactly-once claim requires independently verifiable external idempotency/receipt/transaction semantics.
- **False-positive risk:** Testing only all-or-nothing mock responses, or relying on matrix prose without mechanically checking coverage and uniqueness.
- **Evidence:** SOURCE for transition/matrix validator; RUNNER for enumerated crash cuts, partial completion and retry schedules; HOST for real external receipt/idempotency/durability behavior; E3 for the exact accepted side-effect guarantee.
- **NOT TESTABLE:** No exhaustive reachable-state inventory, unique-result oracle or real external protocol evidence.

## 5. Enforcement vs telemetry vs evidence

V0.7 improves the language, but acceptance must still distinguish four levels:

1. **Declared rule:** schema/policy says a limit, authorization or transition is required.
2. **Source enforcement:** inspected source makes the required check unavoidable on all relevant paths. A branch existing in source is not sufficient if callers can bypass it.
3. **Runtime/Host enforcement:** actual process, IPC, shared memory, filesystem, allocator, external service or deployment boundary enforces the property under the named configuration.
4. **Evidence/attestation:** retained records prove which rule, build, runtime, Host, operation and policy snapshot were actually used.

Telemetry is not enforcement. A meter that reports an overrun after the operation does not prove a hard pre-operation bound. A loss event written to the same failed channel does not prove independent loss reporting. A signed manifest does not prove the process loaded the signed bytes. A passing mock does not prove an external service's receipt semantics.

Minimum per-claim evidence binding:
- **SOURCE:** source commit/blob, relevant entry points and bypass analysis, test/oracle version.
- **RUNNER:** exact loaded artifact/dependency/config/runtime, invocation ID, fixture/suite identity, raw output and exit/result.
- **HOST:** named OS/container/process/IPC/storage/registry/issuer/external service, effective configuration and boundary-specific test/evidence.
- **E3:** immutable evidence manifest, authorized attester, accepted claim/scope, exceptions, freshness and exact cross-reference graph.

Evidence classes must not be upgraded by assertion. SOURCE+RUNNER does not imply HOST. HOST evidence for one environment does not imply all environments. E3 can accept only its frozen scope and evidence snapshot.

## 6. Cross-artifact consistency oracles

V0.7's shared identity and accounting direction should become explicit validators:

1. **Artifact envelope ↔ lifecycle record:** lifecycle transition references exact artifact ID/type/schema/digest; no status mutation detached from an authorized event.
2. **Identity ↔ authority graph:** every typed identity resolves under the correct namespace/issuer/epoch and has valid provenance, scope and revocation state.
3. **RC-16 ↔ RC-21 accounting:** reservation, operation, execution tuple, observer event and charge records share a typed operation relation while retaining distinct charge identities and unique ownership/settlement.
4. **RC-17 ↔ RC-21 evidence:** writer-read proof, execution tuple and observer causal context refer to the same capture, operation and read interval.
5. **Loss epoch ↔ assertion result:** assertion result binds trace ID, loss epoch, required-event set and terminal ACK/completeness status.
6. **RC-19/20/22 trust ↔ conformance:** issuer, root, registry snapshot, attester, profile, dispatch rule and required-evidence matrix refer to compatible epochs and authority scopes.
7. **SOURCE/RUNNER/HOST ↔ E3:** each evidence edge identifies exactly what claim it supports; no package-level pass if any required edge is missing, stale, revoked, contradictory or bound to a different subject/build/Host/policy epoch.

The validator must report the exact failed edge/predicate; it must not silently normalize distinct identity types or epochs into one matching string.

## 7. Required next edits before V0.7 normative freeze

1. Separate immutable artifact payload/envelope identity from append-only lifecycle/acceptance/revocation transition records.
2. Deliver a closed lifecycle transition schema and verifier for authority, predecessor/successor, validity interval and conflicting histories.
3. Deliver versioned Readiness-to-Runtime decision tables per consumer class, with totality/ambiguity checks and non-accepting behavior for unresolved mappings.
4. Deliver typed identity equality/resolution/reuse/revocation predicates; wire canonicalization may remain OPEN until authorized.
5. RC-21: define unique charge identity, owner transfer, duplicate/replay handling, settlement and missing-meter reconciliation in addition to shared operation identity.
6. RC-21: define meter-root/self-cost treatment and how unknown/unattributed work prevents a HARD_BOUNDED claim.
7. RC-21: bind fault-model coverage to an explicit dependency snapshot and enumerate shared failure cuts.
8. RC-21: define loss ACK durability level, trace/epoch/consumer/terminal-watermark binding, reset preconditions and restart persistence.
9. RC-16: define arbitrary-depth ownership transfer and unique spend authority at each linearization point, including in-flight consumption and stale generation replay.
10. RC-16: mechanically validate reachable crash-state coverage and exactly-one disposition; preserve IN_DOUBT for unresolved external effects.
11. RC-17: provide exact Writer read proof for bytes consumed across the full read interval; explicitly reject handle-only, ID-only and pre/post-hash-only proof where mutation/ABA remains possible.
12. RC-17/20: bind actual loaded artifact/effective config, suite coverage, freshness/revocation and authorized equivalence decision.
13. RC-19/20/22: deliver graph completeness commitment, global authority-path validator, root rollback/freshness handling and required-evidence matrix verifier.
14. E3: bind exact subject, artifact, build, loaded runtime, Host, policy/root epoch and raw evidence manifest to the authorized acceptance record.

No primitive, owner person, resource value, fault policy, root, digest grammar, semantic-equivalence predicate, dispatch priority or normative vector is selected by this report.

## 8. Scope compliance

- Read Issue #161 V0.7 design draft, Comment 7884194754.
- Reviewed V0.7 §§1–10 and mapped the new requirements to GH-001's V0.6 findings.
- Assessed envelope/readiness/runtime, typed identity, RC-16/17/19/20/21/22 and E3 evidence requirements.
- Produced seven concrete counterexamples, each with fixture, oracle, false-positive risk, evidence class and NOT TESTABLE condition.
- Explicitly examined source/runtime/Host enforcement versus telemetry and evidence.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance was performed or claimed.
- No engineering source, LIHUOAISYS MAIN, PR #185/#186 or another seat's branch was modified.
- No merge, deployment, Core/Host integration, external test or expenditure.
- No policy, resource value, primitive, root, owner person, digest grammar, dispatch priority, semantic-equivalence predicate or normative vector was selected.
- PR #97 remains the existing GH-001 reporting destination; this report is an independent review artifact only.

**End of GH-001 Repair Contract V0.7 seventh-round executable-oracle review.**