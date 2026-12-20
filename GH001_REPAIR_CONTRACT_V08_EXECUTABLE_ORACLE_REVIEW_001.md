# GH001_REPAIR_CONTRACT_V08_EXECUTABLE_ORACLE_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Authority:** LIHUOAISYS Issue #161, Comment 7884289154  
**Baseline:** Repair Contract V0.8, Comment 7884286760; V0.7 review, commit a15c4928084ce8a7e74c854bc7c939bdf13c23c8  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97 branch  
**Scope:** Minimum executable oracles for RC-20 immutable payload/lifecycle; RC-16/21 charge identity, lineage and reconciliation; RC-17 writer read proof; RC-21 loss ACK/epoch/consumer set; RC-19/20/22 trust graph completeness and snapshot consistency; composite readiness/runtime decision table; SOURCE/RUNNER/HOST/E3 evidence boundaries.

---

## 1. Executive verdict

**Overall: PARTIAL.** V0.8 addresses the seventh-round findings directly and materially improves the contract. In particular, it separates immutable artifact content from lifecycle history, distinguishes operation/charge/lineage/entry/evidence identities, expands writer-read proof, binds loss acknowledgement to trace/epoch/consumer-set context, requires trust-graph source-set evidence, and calls for a composite readiness/runtime table.

The remaining risk is that the new named artifacts can still be treated as descriptive documents unless each is backed by a deterministic validator, an authenticated input snapshot, a closed identity/authority relation and a non-accepting failure disposition. A schema's presence is not proof that its invariants are enforced. A locally valid record is not proof that the whole chain is complete. A successful mock or Runner is not proof of Host behavior.

**No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance were performed.** This is a contract-level review with adversarial fixtures and proposed oracles, not a claim about current implementation behavior.

## 2. Module disposition

| V0.8 module | Judgment | Minimum executable-oracle gap |
|---|---|---|
| RC-20 immutable payload | **AGREE in principle / PARTIAL** | Canonical payload identity, digest scope and immutable byte binding need deterministic verification. |
| RC-20 lifecycle records | **PARTIAL** | Ordering, fork, duplicate, missing transition, rollback, reinstatement and authority scope need a single state projection oracle. |
| RC-16/21 identity separation | **AGREE in principle / PARTIAL** | Typed IDs need explicit namespace/equality/uniqueness scope and cross-reference validation. |
| RC-16/21 charge lifecycle | **PARTIAL** | Transfer linearization, ownerless intervals, duplicate/replay, late arrival and restore need a recoverable ledger oracle. |
| RC-16/21 reconciliation | **PARTIAL** | Need a complete expected-charge/meter coverage source; absence cannot be interpreted as zero. |
| Resource Dimension Register | **PARTIAL** | Exact semantics for unit, stock/flow, interval, peak/cumulative, capacity/debit and conversion are still OPEN. |
| RC-17 writer read proof | **PARTIAL** | Proof must bind bytes actually consumed across every read and all late-bound dependencies to output lineage. |
| RC-21 loss ACK | **PARTIAL** | Consumer-set version changes and partial ACK require a unique terminal predicate and durable responsibility handoff. |
| RC-19/20/22 graph completeness | **PARTIAL** | Source-set manifest authority, anti-omission evidence and exact snapshot cut need independent verification. |
| Snapshot consistency | **PARTIAL** | All trust, policy, dispatch and evidence artifacts need a common compatible snapshot relation; local valid signatures are insufficient. |
| Composite decision table | **PARTIAL** | Must be total and non-ambiguous for compound failures, retry, override and recovery; unresolved cases remain non-accepting. |
| Evidence closure / E3 | **PARTIAL** | Every claim must bind exact subject, operation, lifecycle, authority, snapshot and raw evidence; no evidence-class promotion. |

No V0.8 item is DISAGREE solely because a design choice remains OPEN. OPEN policy choices are not defects by themselves; silently choosing one in an implementation or treating the unresolved branch as ACCEPT is the defect.

## 3. Minimum executable-oracle contract

Every V0.8 oracle should consume a frozen, authenticated input set and return:

- exact typed subject and artifact identities;
- schema/rule version and consumer scope;
- exact input snapshot IDs, digests and provenance;
- authority and delegation path for each state-changing claim;
- deterministic predicates and transition/edge semantics;
- exactly one disposition, or an explicit non-accepting ambiguity/unknown result;
- failed predicate IDs and causal references;
- evidence class and raw evidence identity;
- validator build/version and replay invocation identity.

For stateful modules, the validator must check both safety invariants and recovery invariants. For graph modules, it must validate completeness relative to an independently authorized source set, not merely consistency of the supplied subset. For accounting modules, it must reconcile expected obligations to observed entries and preserve uncertainty where evidence is absent.

A minimum fixture suite for each oracle includes valid, minimal-invalid, duplicate/replay, stale/expired, missing-evidence, conflicting-evidence and crash/restart cases where applicable. A valid-only suite cannot demonstrate rejection behavior.

## 4. Concrete adversarial counterexamples and executable oracles

### GH-V08-01 — Lifecycle fork or rollback yields two plausible current states

**Fixture:** Immutable artifact A has a valid lifecycle chain SUBMITTED → AUTHORITY_ACCEPTED → EFFECTIVE. A second signed record forks from AUTHORITY_ACCEPTED and claims REVOKED under a stale registry snapshot. Variants: duplicate record ID with different bytes; missing predecessor; reinstatement after revocation without a valid authority path; rollback to an older registry epoch; records with equal effective time but conflicting order.

**Oracle:** Validate immutable artifact digest and typed identity first. Verify every lifecycle record's unique ID, signature/attestation, actor's artifact-type and scope authority, delegation path, exact registry snapshot and predecessor reference. Build the state only from a complete, non-forked, authority-valid chain under the permitted ordering rule. If concurrent/fork resolution policy is OPEN, result is UNKNOWN/UNVERIFIABLE or other authorized non-accepting disposition—not whichever record sorts last. A stale snapshot cannot reinstate or erase a later revocation.

**False-positive risk:** Valid signature is mistaken for transition authority; timestamps alone are used to order records; last-write-wins hides forks; producer-supplied status is trusted.

**Evidence:** SOURCE for immutable payload/lifecycle validator and bypass analysis; RUNNER for fork, duplicate, missing predecessor, rollback and reinstatement fixtures; HOST for protected registry/root snapshot and durable append-only storage semantics; E3 for exact accepted lifecycle chain and attester authority.

**NOT TESTABLE:** No authoritative registry snapshot/freshness evidence, no transition authorization matrix, or unresolved fork/reinstatement semantics.

### GH-V08-02 — Cross-ledger charge transfer creates duplicate debit or ownerless interval

**Fixture:** Charge C is created by observer ledger L1 and transferred to reservation ledger L2. Inject crash after L2 records receipt but before L1 records relinquishment; reverse the write order; replay transfer request; restore L1 from a stale backup; deliver a late meter entry after settlement; submit same canonical_charge_id with conflicting amount/dimension/scope; omit a required meter shard.

**Oracle:** Distinguish operation ID, canonical charge ID, lineage ID, entry ID and evidence reference. Verify uniqueness scope for canonical charge and every entry. A transfer has one verifiable linearization point and idempotent request identity; before/after recovery exactly one owner or explicit IN_DOUBT is possible. Reconciliation compares the independently defined expected obligation/meter coverage set against observed entries. Duplicate entries cannot debit twice; conflicting contents cannot be last-write-wins; missing meter evidence cannot become zero or settled. Late arrival must trigger the specified reconciliation transition, not silently rewrite a closed ledger.

**False-positive risk:** Shared operation ID is treated as charge uniqueness; two ledgers each appear locally consistent; eventual aggregate totals hide a temporary double-spend or ownerless interval; missing telemetry is interpreted as zero cost.

**Evidence:** SOURCE for identity, ledger state machine, uniqueness and reconciliation predicates; RUNNER for crash cuts, retry, replay, stale restore, late arrival and partial-write schedules; HOST for actual durable transaction/locking/restore and meter source behavior; E3 for accepted accounting scope and the exact meter/ledger evidence snapshot.

**NOT TESTABLE:** No authoritative expected-charge inventory, meter coverage commitment, transfer linearization semantics, canonical uniqueness scope or durable ledger/restore evidence.

### GH-V08-03 — Resource dimensions are combined despite incompatible semantics

**Fixture:** Two entries use the same nominal unit but different semantics: one is a peak concurrent capacity, another is cumulative consumption over an interval. Another pair uses stock versus flow, or different interval boundaries/time bases. A reservation-capacity entry is combined with an actual debit. A conversion references an older Resource Dimension Register version.

**Oracle:** Every charge binds an exact dimension ID and immutable Register version. Validator checks dimension semantic type, unit, interval/time basis, aggregation operator and conversion provenance before aggregation. Capacity/reservation and actual consumption remain distinct measures. Incompatible dimensions cannot be scalar-added or converted by an implicit rule. If conversion/aggregation policy is OPEN, aggregate is UNVERIFIABLE, not a fabricated total.

**False-positive risk:** Same textual unit is treated as same dimension; peak and cumulative values are summed; stock and flow are mixed; reservation is counted as actual consumption; stale conversion table is accepted.

**Evidence:** SOURCE for dimension type checker and aggregate rejection paths; RUNNER for incompatible-unit/interval/stock-flow/peak-cumulative fixtures; HOST for actual meter sampling/clock/aggregation behavior; E3 for approved dimension register version and scope.

**NOT TESTABLE:** No frozen Resource Dimension Register, no authorized conversion semantics, or no meter interval/clock provenance.

### GH-V08-04 — Writer consumes mixed bytes across chunks while proof binds only a capture label

**Fixture:** Preflight captures content C. Writer reads first chunk from C, backing store mutates, then reads remaining chunks from C' through same handle. Variants: partial read followed by retry; second read from a different alias; ABA restore between checks; buffer reuse; late-bound plugin changes dependency after preflight; output is produced from bytes not covered by the capture commitment.

**Oracle:** Proof must bind the exact ordered byte sequence actually consumed by the specific writer invocation, all read ranges/chunks and their source generations, effective runtime/config/dependency closure, and output lineage. The validator verifies complete coverage (no gaps/overlaps unless explicitly modeled), byte-order/length commitment, source binding and causal relation to output. If the implementation cannot produce trustworthy evidence of consumed bytes, classify UNKNOWN/UNVERIFIABLE; do not transfer Preflight ACCEPT to the Writer invocation.

**False-positive risk:** Capture digest or stable handle is accepted as proof of consumed bytes; only first/last chunk is attested; a pre/post hash misses ABA or mid-read mutation; plugin identity is recorded but loaded plugin bytes/config are not.

**Evidence:** SOURCE for all writer read paths and proof binding; RUNNER for chunk mutation, alias, ABA, retry, partial/multiple read and late-binding fixtures; HOST for actual memory/file/IPC/buffer and loaded dependency behavior; E3 for exact invocation, loaded artifact/runtime and output-lineage attestation.

**NOT TESTABLE:** No trustworthy read receipt/byte commitment from the actual writer boundary, no complete dependency closure, or no binding between proof and output identity.

### GH-V08-05 — Partial consumer ACK or consumer-set removal incorrectly clears a loss epoch

**Fixture:** Loss epoch E has consumers {C1,C2}. C1 ACKs durable; C2 ACKs received-only or not at all. Before reset, C2 is removed from the current consumer set, or C3 is added. Process crashes after ACK is observed but before its durability record is committed. An old ACK is replayed for a new epoch with reused sequence range.

**Oracle:** Loss identity binds trace, epoch, sequence domain/range, terminal marker/watermark, policy/assertion and event coverage. ACK binds exact loss identity, consumer identity, consumer-set version, acknowledgement scope/durability domain and process/Host generation where applicable. Terminal predicate evaluates the required consumer set for that epoch and the exact required durability level. Membership change requires explicit, authority-valid responsibility handoff; removing a consumer cannot erase its unacknowledged obligation. After crash, unproven ACK durability remains UNKNOWN/UNVERIFIABLE and cannot reset loss. New epoch must not permit old ACK/sequence ABA.

**False-positive risk:** Any ACK boolean is treated as global completion; current consumer set is substituted for the epoch's original required set; ACK receipt is confused with durable processing; replay crosses epochs.

**Evidence:** SOURCE for epoch, consumer-set versioning, ACK and reset predicates; RUNNER for partial ACK, wrong consumer/epoch, add/remove, non-durable ACK, crash/restart and replay; HOST for durable sink, process generation and storage recovery; E3 for exact consumer obligations and accepted terminal claim.

**NOT TESTABLE:** No authoritative consumer-set version, terminal marker/watermark semantics, durability definition or responsibility-transfer authority.

### GH-V08-06 — Producer self-selects a smaller graph source set and obtains a false completeness result

**Fixture:** Producer submits a graph with all supplied nodes/edges signed, but omits one required registry shard or delegation parent. Producer's own manifest lists only the shards it supplied. Alternatively, shard manifests are individually valid but refer to different epochs/cuts; a root rotation or revocation occurred between snapshots.

**Oracle:** Completeness verifier obtains the required source-set/shard manifest from an independently authorized authority, validates its exact version/epoch/cut and expected shard set, then verifies every required shard identity, inclusion/omission status, edge coverage and cross-shard references. Producer cannot define its own completeness universe. All root lifecycle, delegation, revocation, policy, dispatch and required-evidence references must resolve to the same compatible snapshot or an explicitly authorized compatibility relation. Mixed snapshots cannot be stitched into an ACCEPT chain.

**False-positive risk:** Every supplied signature validates, so graph is called complete; producer controls both graph and expected set; per-shard validity hides omitted shards or epoch skew.

**Evidence:** SOURCE for source-set and snapshot consistency verifier; RUNNER for omitted shard/parent, forged smaller set, mixed epoch, root rotation and revocation propagation; HOST for authoritative registry/root snapshot distribution and freshness boundary; E3 for attested completeness manifest and exact graph closure.

**NOT TESTABLE:** No independent source-set authority, no complete shard inventory/cut, no snapshot freshness evidence or no cross-artifact epoch compatibility contract.

### GH-V08-07 — Composite decision table accepts a compound failure through precedence ambiguity

**Fixture:** Same subject simultaneously has EFFECTIVE artifact lifecycle but revoked issuer; valid schema but stale trust snapshot; valid signature but missing required evidence; or one dimension is NOT_TESTABLE while another is REVOKED/IN_DOUBT. A retry/override is presented by an actor with general signing ability but no override scope. Two table rows match and yield incompatible results.

**Oracle:** Table is versioned and mechanically checked for coverage, overlap and unique disposition for all modeled condition combinations. Every ACCEPT row requires all mandatory artifact, lifecycle, authority, policy/profile, dispatch, trust snapshot and evidence-closure predicates. Any unresolved compound branch is explicitly non-accepting. Retry/re-evaluate may recompute against a new frozen snapshot but cannot erase prior failure; override requires separately verified authority/scope and immutable audit record. No consumer-defined precedence may suppress a failed predicate.

**False-positive risk:** First-match table order silently determines outcome; a valid artifact status masks revoked authority; retry clears history; general signer identity is treated as override permission.

**Evidence:** SOURCE for table validator and runtime mapping; RUNNER for pairwise/multi-failure, overlap, gap, retry, override and recovery fixtures; HOST for actual policy/config/dispatch snapshot and enforcement point; E3 for authorized final decision and exact evidence closure.

**NOT TESTABLE:** No complete condition universe, no authority-approved precedence/override policy, or no exact snapshot-bound decision record.

## 5. Enforcement, telemetry, mocks and post-hoc inference

The evidence classes must be interpreted narrowly:

- **Declared schema/policy:** establishes what is required, not that any implementation enforces it.
- **SOURCE:** can show a check exists on inspected paths; it cannot by itself prove all runtime paths, loaded bytes, Host storage durability or external-service semantics.
- **RUNNER:** proves observed behavior only for the exact runner image, loaded source/dependencies/configuration, fixtures and invocation. A mock proves the mock boundary only.
- **HOST:** required for actual OS/process/IPC/shared-memory/filesystem/allocator/registry/key-custody/durable-sink behavior and effective runtime configuration.
- **E3:** acceptance of a precisely scoped claim against a frozen evidence manifest by an authorized attester. It does not enlarge the tested scope.

Specific distinctions:
1. A charge metric observed after the operation is telemetry, not proof of a pre-operation hard bound.
2. A mock ledger's atomic transfer does not prove production storage transaction semantics.
3. A digest of Preflight input is not proof of the bytes Writer actually consumed.
4. An ACK event is not proof of durable downstream processing.
5. Valid signatures on supplied graph nodes are not proof that no required source shard was omitted.
6. A green Runner is not proof that the deployed Host loaded the same artifacts or configuration.

No evidence class is upgraded by wording or by aggregation. SOURCE+RUNNER does not imply HOST; a HOST result for one environment does not imply other Hosts.

## 6. Cross-artifact closure invariants

Before any ACCEPT, the verifier should establish these exact joins:

1. **Payload → lifecycle:** lifecycle record references exact immutable artifact typed identity and digest; complete authority-valid chain yields one state.
2. **Lifecycle → authority:** transition actor's authority and delegation scope are valid at the transition's effective interval under the referenced registry snapshot.
3. **Operation → charge graph:** operation can own multiple canonical charges; each charge has one typed dimension, one valid lineage and no duplicate settlement.
4. **Charge → ledger entries:** all entries bind the same canonical charge and lineage; duplicates/conflicts/missing expected entries have explicit reconciliation outcomes.
5. **Charge → meter evidence:** evidence references exact meter source, interval, dimension-register version and invocation/Host scope.
6. **Preflight → Writer → output:** exact capture identity, consumed bytes, invocation, effective dependencies and output lineage form one verifiable causal chain.
7. **Loss → ACK → consumer set:** exact trace/epoch/marker and consumer-set version yield one terminal predicate; reset references that exact terminal epoch.
8. **Graph → source-set → snapshot:** graph completeness is measured against independent expected sources; all authority-bearing artifacts share a compatible frozen snapshot.
9. **Decision → evidence closure:** final decision binds exact artifact lifecycle, policy/profile, dispatch rule, trust graph snapshot and all required raw evidence.
10. **E3 → claim scope:** acceptance record identifies the exact subject, operation, build, loaded runtime, Host, authority/snapshot epoch, exceptions and raw evidence manifest.

A missing or contradictory join must return the applicable non-accepting disposition, not be silently normalized by matching display strings.

## 7. Exact missing items to resolve before normative freeze

1. RC-20: canonical byte encoding/digest scope and artifact identity uniqueness semantics (without selecting the digest primitive).
2. RC-20: lifecycle ordering/fork/concurrency rule, duplicate ID behavior, missing-record behavior, rollback/reinstatement authority and snapshot freshness.
3. RC-20: authority matrix for artifact type, scope, effective interval and delegation; valid signature alone is insufficient.
4. RC-16/21: uniqueness scope for canonical_charge_id and charge_entry_id; typed namespace and cross-reference equality predicates.
5. RC-16/21: transfer linearization and recoverable owner state across partial writes, stale restore and late arrival.
6. RC-16/21: independently defined expected-charge/meter coverage set and explicit missing-evidence reconciliation result.
7. RC-16/21: immutable lineage continuity and conflict handling; no last-write-wins for conflicting charge content.
8. Resource Dimension Register: exact semantic fields for unit, stock/flow, interval, peak/cumulative, capacity/debit and conversion provenance.
9. RC-17: complete read-range/chunk coverage, actual consumed-byte commitment, multi-read/partial-read semantics and output causal binding.
10. RC-17: binding to effective runtime, loaded dependency bytes, plugin versions/config/feature flags and late-bound dependency closure.
11. RC-21: consumer-set authority/version, ACK scope and durability semantics, membership-change responsibility handoff and reset authority.
12. RC-21: epoch/sequence ABA prevention and crash persistence proof for terminal marker and ACK.
13. RC-19/20/22: independently authorized source-set manifest, required shard inventory, snapshot cut/epoch and omission/unknown-source semantics.
14. RC-19/20/22: common snapshot or explicit compatibility proof across root lifecycle, delegation, revocation, policy, dispatch and evidence matrix.
15. Cross-cutting: mechanically validated decision-table coverage, overlap, compound failure, retry/recovery/override authority and audit record.
16. E3: evidence closure manifest binding every claim to exact subject, artifact, operation, loaded build/runtime, Host and snapshot epoch.

These are missing semantics/evidence requirements, not invitations for this seat to choose the unresolved policy or technical primitive.

## 8. Scope compliance

- Read Issue #161 Comment 7884289154 and V0.8 baseline Comment 7884286760.
- Reviewed all V0.8 additions in RC-20, RC-16/21, RC-17, RC-21 loss ACK, RC-19/20/22 trust graph and composite decision table.
- Produced seven concrete adversarial fixtures and executable-oracle designs, exceeding the minimum three.
- For every counterexample, specified fixture, oracle, false-positive risk, evidence classes and NOT TESTABLE conditions.
- Classified each module AGREE/PARTIAL/DISAGREE/UNVERIFIABLE; unresolved policy choices remain OPEN, not silently decided.
- Explicitly separated SOURCE, RUNNER, HOST and E3 evidence limits; distinguished enforcement from telemetry, mocks and post-hoc inference.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance performed or claimed.
- No LIHUOAISYS MAIN, official engineering source, PR #185/#186 or another seat's branch modified.
- No merge/deploy/Core/Host integration.
- No owner, root, primitive, resource value, policy, digest grammar, priority or normative vector selected.
- Existing GH-001 PR #97 remains OPEN / DRAFT / NOT MERGED; this is an independent review artifact on the same GH-001 branch.

**End of GH-001 Repair Contract V0.8 eighth-round executable-oracle review.**