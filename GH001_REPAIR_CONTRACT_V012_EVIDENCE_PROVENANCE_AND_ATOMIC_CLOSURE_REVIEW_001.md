# GH001_REPAIR_CONTRACT_V012_EVIDENCE_PROVENANCE_AND_ATOMIC_CLOSURE_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Authority:** LIHUOAISYS Issue #161, Comment 7884766415  
**Baseline:** Repair Contract V0.12, Comment 7884763759  
**Prior seat report:** V0.11, Commit bf1125b0af45fbce8c718bf818907c0480410c84, Blob bfa37870df098c9eb2b005b17a013bef82a6d487  
**法位：PARTIAL / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION / NOT ACCEPTED / NOT READY TO FREEZE**  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97, branch gh001/repair-contract-oracle-review-20261220  
**Review scope:** Evidence provenance, bootstrap/custody independence, recursive complete-frontier, writer single-cut completeness, transfer global commit, actual-consumption coverage and attempt-to-publication, transaction-bound DURABLE ACK and failure-set coverage, immutable canonical claim manifest, predicate-specific evidence independence and atomic join.

---

## 1. Executive verdict

**Overall: PARTIAL. V0.12 is a material contract improvement, but it still specifies many required evidence fields without fully specifying how an independent verifier proves the truth and completeness of those fields.**

The draft correctly separates five questions that must not be conflated:

1. **Evidence integrity:** Are the bytes and their identity protected against undetected alteration or substitution?
2. **Producer authority:** Was the producer/attester authorized for this subject, operation, scope and time?
3. **Measurement truth:** Does the evidence actually measure the claimed event or runtime behavior?
4. **Source-universe completeness:** Does the evidence cover every required source, event, replica, dependency or frontier member?
5. **Semantic relevance:** Does the evidence support this exact predicate and exact claim, rather than merely being valid evidence about something adjacent?

A valid signature can support evidence integrity but cannot alone establish the other four. A provenance record containing all five labels does not prove their truth. V0.12 recognizes this distinction in substance, but its normative oracle requirements need adversarial treatment of the mechanisms that could make each assertion self-referential, incomplete, or detached from the final decision.

### Overall residual findings

- Provenance can be complete as a data structure but false as a measurement statement.
- A custody chain can be intact while its original capture was incomplete or forged.
- A complete frontier can be complete relative to a source manifest that itself omitted a shard or late event.
- A single cut can be internally consistent but stale, or can fail to include an event that was concurrent with cut establishment.
- A global transfer witness can be unique in the submitted evidence while a competing witness exists outside the enumerated ledger universe.
- A consumption manifest can list every known channel while a runtime path bypasses the measurement hook.
- ACK, receipt, generation and read-back can carry matching identifiers while referring to different physical durability domains or recovery histories.
- An immutable manifest can be immutable after creation yet be substituted before the verifier selects it, or can omit a required field under a permissive schema.
- Predicate evidence can have distinct producers but share the same upstream measurement, registry, compromised host or incomplete source universe.
- An atomic join can atomically join five proofs that are each individually incomplete or semantically irrelevant.

The report therefore marks the V0.12 modules **AGREE in direction / PARTIAL in closure**. It does not select any open root, owner, policy, primitive, numerical threshold, precedence, time mechanism, failure model, digest grammar or normative vector.

## 2. V0.12 module disposition

| Module | Judgment | Reason |
|---|---|---|
| Evidence Provenance Closure | **PARTIAL** | Required provenance fields are useful, but provenance completeness and measurement truth need independently verifiable capture and source-universe evidence. |
| Bootstrap provisioning/custody independence | **PARTIAL** | Correctly rejects graph self-authorization; independence of the provisioning basis itself remains a governance and evidence problem. |
| Recursive Authority Complete Frontier | **PARTIAL** | Frontier accounting is necessary; the source universe and its completeness witness can still be incomplete or stale. |
| Writer Single-Cut Completeness | **PARTIAL** | Membership, append, replica, checkpoint and late events are identified; proving a coherent authoritative cut and its closure remains unresolved. |
| Historical time / reinstatement dependency universe | **PARTIAL** | Correctly demands causal evidence and transitive closure; source coverage and hidden downstream consumers can still be omitted. |
| RC-16 Global Transfer Commit | **PARTIAL** | Correctly requires a global witness; uniqueness over a complete ledger/replica universe and owner interval recovery remain unproven. |
| RC-17 Actual-consumption / attempt-to-publication | **PARTIAL** | Correctly distinguishes attempt identity from measurement completeness; instrumentation bypass and hidden consumption paths remain. |
| RC-21 Transaction-bound DURABLE ACK | **PARTIAL** | Exact transaction binding is required; matching identifiers do not prove physical durability across the full failure set. |
| Immutable Canonical Claim Manifest | **PARTIAL** | Immutability and digest binding are necessary; canonicalization, required-field completeness and selection/substitution resistance remain. |
| Predicate-specific evidence / atomic join | **PARTIAL** | Separate predicates and same-manifest join are sound; shared upstream dependencies and semantic relevance remain possible false assurances. |
| Normative Artifact Register V0.12 | **AGREE in principle / PARTIAL** | The listed artifact families are relevant; a name or schema does not prove delivery, authority, coverage or effective acceptance. |
| End-to-end ACCEPT | **PARTIAL** | ACCEPT must be withheld on any incomplete closure; the completeness of the evidence universe and verifier's own measurement basis must be established. |

No unresolved policy is treated as implicitly decided. Where a required rule is not supplied by an authorized source, the outcome remains NOT TESTABLE or otherwise non-accepting.

## 3. Cross-cutting executable-oracle contract

Each test should be deterministic and replayable against an exact frozen evidence bundle. The oracle should produce a machine-readable disposition and a human-readable reason. At minimum, it must distinguish:

- INTEGRITY_INVALID
- PRODUCER_UNAUTHORIZED
- MEASUREMENT_UNVERIFIABLE
- SOURCE_UNIVERSE_INCOMPLETE
- FRONTIER_UNRESOLVED
- STALE_OR_REPLAYED
- TRANSACTION_OR_ATTEMPT_MISMATCH
- CLAIM_MANIFEST_MISMATCH
- PREDICATE_EVIDENCE_NOT_INDEPENDENT
- SEMANTICALLY_IRRELEVANT
- CONFLICT_OR_AMBIGUOUS
- TIMEOUT / RESOURCE_LIMIT / SOURCE_UNAVAILABLE
- NOT_TESTABLE

A successful signature check, schema validation, hash match, page fetch, local restart, unique ID, or successful join must never by itself yield ACCEPT.

**Completeness must be independently anchored.** The oracle must identify who defines the expected universe, under which authority and cut, how omissions are detected, and what proves that the source used to enumerate the universe is itself complete and current. If this cannot be shown, the result is non-accepting.

**Monotonic safety:** adding a required but omitted event, revoked authority, conflicting replica, hidden read path, stale generation, unknown critical field, competing transfer witness or shared evidence dependency must never improve the disposition to ACCEPT.

## 4. Concrete adversarial fixtures and executable oracles

### GH-V12-01 — Signed evidence with forged capture provenance

**Fixture:** A measurement producer signs a record stating that all reads for invocation X were captured. The capture agent's key is valid, but the agent was not authorized for the target runtime or scope. Variants: the agent signs after receiving a user-supplied summary rather than observing the runtime; custody records are generated by the same producer; a valid evidence record is copied from another subject and its subject label is changed; a measurement is replayed from an earlier invocation.

**Oracle:** Independently verify evidence bytes, producer identity, authority grant, scope, effective interval, revocation state, capture method, runtime identity, invocation/attempt, subject binding, custody lineage and freshness. Then verify that the producer's authority source and capture basis are not solely asserted by the evidence producer or the graph under review. Recompute exact subject/operation/attempt bindings from the frozen evidence. Reject a valid signature when the signer lacks the required scope or when capture provenance is only self-attested. A copied or replayed measurement must not validate for a different subject or invocation.

**False-positive risk:** Treating signature validity as producer authority; treating custody continuity as proof that original capture was truthful; accepting a signed self-description as observed measurement.

**Evidence classes:** FORMAL for the distinction between integrity and authority; SOURCE for verifier enforcement and identity/scope checks; RUNNER for forged custody, wrong-scope signer, subject substitution and replay; HOST for actual capture agent identity, runtime binding and custody controls; E3 for exact provenance and subject scope across the complete evidence bundle.

**NOT TESTABLE:** No independently verifiable producer authority, capture mechanism, runtime identity or custody provenance exists.

### GH-V12-02 — Complete-looking provenance omits a measurement channel

**Fixture:** A read-to-output measurement manifest enumerates file reads and network reads. The transform also consumes a memory-mapped region, plugin-provided value, asynchronous callback, native extension, cache/prefetch buffer or late-bound alias not represented in the manifest. All listed reads are correctly signed and complete relative to the logger's own event stream.

**Oracle:** Compare the measurement coverage claim against the complete runtime consumption boundary required by the contract. Exercise each declared/available consumption channel and attempt to bypass the capture mechanism. Verify that every value influencing the published output is represented by an attributable consumption event or an explicit non-accepting unknown. Bind the measurement to the exact successful attempt and publication. A complete log of an incomplete logger must return MEASUREMENT_UNVERIFIABLE, not PASS.

**False-positive risk:** Confusing logger completeness with runtime consumption completeness; hidden dependency changes output while all recorded reads remain unchanged; output is published after an unmeasured asynchronous or native read.

**Evidence classes:** FORMAL for the coverage implication being claimed; SOURCE for instrumentation placement and bypass paths; RUNNER for deterministic hidden-channel and bypass fixtures; HOST for effective runtime, native/plugin loading, cache and asynchronous behavior; E3 for exact runtime-to-consumption-to-output lineage.

**NOT TESTABLE:** No trusted observation boundary covers all relevant consumption paths, or no evidence can establish that unobserved channels are impossible or non-influential.

### GH-V12-03 — Bootstrap custody is intact but the provisioning basis is circular

**Fixture:** A bootstrap anchor is provisioned through a custody channel whose authorization certificate chains to the same registry whose authority graph is being checked. Every custody transfer is signed and hash-linked. Variants: the channel's root snapshot is rollbackable; a newer revocation is omitted; a replacement anchor is installed through the old anchor without independent transition evidence; provisioning evidence is valid but scoped to another domain or epoch.

**Oracle:** Trace provisioning authority, channel authority, custody events, anchor identity/domain/scope/epoch, freshness, rotation and revocation to an independently justified basis. Detect cycles between the candidate graph and provisioning/custody authorization. Verify that the claimed independence is not merely a label or a second file backed by the same revocable source. Replay old snapshots and alternate-domain anchors. If the trust basis cannot be independently established, return UNTRUSTED_BOOTSTRAP / NOT_TESTABLE.

**False-positive risk:** A perfect custody hash chain is mistaken for independent trust; two stores are assumed independent despite sharing one rollback authority; a valid anchor for another domain is accepted.

**Evidence classes:** FORMAL for non-circular trust assumptions; SOURCE for bootstrap loading and rotation/revocation enforcement; RUNNER for cyclic provisioning, rollback, stale revocation and scope mismatch; HOST for real trust-store distribution and custody controls; E3 for independently grounded provisioning and exact anchor scope.

**NOT TESTABLE:** No authorized and independently auditable provisioning/custody basis is available. This review does not choose what that basis must be.

### GH-V12-04 — Complete-frontier proof is complete only relative to an incomplete source universe

**Fixture:** A recursive authority source reports all pages and a final cursor, but the source manifest omitted a shard, replica, newly enrolled issuer or late revocation event. Alternatively, a cursor is reused across a changed source epoch, or a page is marked final while a concurrent append occurs. The traversal visits every item returned and has no unresolved local frontier.

**Oracle:** Validate the authority and freshness of the source-universe definition itself, its exact epoch/cut, shard/replica membership, pagination/cursor lineage, expected node/edge commitment and late-event closure. Mutate the source universe while preserving a locally complete traversal. Inject omitted shard, changed epoch, late revocation, duplicate cursor, cursor rollback, partial page and inconsistent replica. Require the frontier proof to bind both the expected universe and the actual enumerated set to one authorized cut. Local traversal completion with an unproven expected universe is SOURCE_UNIVERSE_INCOMPLETE.

**False-positive risk:** “All pages fetched” is treated as “all required pages exist”; cursor completion is trusted without source epoch binding; a newly required shard is invisible to the manifest.

**Evidence classes:** FORMAL for set-completeness conditions; SOURCE for pagination, cursor, shard and epoch enforcement; RUNNER for omission, race, replay and partial-page fixtures; HOST for actual source/replica inventory and freshness; E3 for independently authorized expected-universe commitment and full frontier accounting.

**NOT TESTABLE:** No independently authorized source-universe manifest or no verifiable completeness/freshness witness for it.

### GH-V12-05 — Writer single cut is assembled from individually valid but non-coincident snapshots

**Fixture:** Membership snapshot M is from epoch E; append snapshot A is later; replica inventory R is older; checkpoint C is created before a late append; each artifact is individually signed and internally consistent. A verifier combines them into one apparent canonical head. Variants include concurrent enrollment/removal, append during cut creation, delayed replica propagation and stale checkpoint replay.

**Oracle:** Require membership, expected writer set, append universe, replica/source inventory, checkpoint ancestry, late-arrival horizon and selected head to be causally compatible with one authorized cut. Reorder events and snapshots, inject an append concurrent with cut establishment, omit a replica, and replay a stale checkpoint. The oracle must either prove a coherent cut and complete event frontier under an already authorized ordering rule or return CONFLICT / STALE / INCOMPLETE_CUT / NOT_TESTABLE. It must not infer a global head by combining the newest timestamp from each source.

**False-positive risk:** All artifacts pass local signature checks but describe different system states; a late append or replica is absent from the selected head; timestamp sorting creates a fictional common snapshot.

**Evidence classes:** FORMAL for single-cut and causal-compatibility assumptions; SOURCE for snapshot selection and head acceptance; RUNNER for concurrent membership/append/replica/checkpoint permutations; HOST for actual replication and checkpoint behavior; E3 for one exact authoritative cut with complete membership, append and replica coverage.

**NOT TESTABLE:** No authorized single-cut construction, event-order semantics or completeness evidence for all relevant writers/appends/replicas.

### GH-V12-06 — Two global transfer commit witnesses exist outside the submitted evidence set

**Fixture:** The submitted bundle contains one valid global commit witness W1 and shows a single owner interval. A second ledger replica, restored backup, delayed coordinator or replayed recovery journal contains a competing commit W2 for the same operation with a different recipient or interval. The submitted ledger inventory omits that source. Variants: crash after one local commit, restore from divergent replica, duplicate retry under a new operation identifier, delayed correction and owner interval gap/overlap.

**Oracle:** Bind transfer identity, ledger universe, replicas, coordinator/recovery sources, prepare/release/accept/commit events, charge lineage and owner intervals to one complete authorized source cut. Search for duplicate or conflicting commit witnesses across all required sources and recovery generations. Verify exactly one globally valid linearization result and no double-owner or ownerless settled interval across every declared crash/restore/retry/replica split. A unique witness in a partial evidence set is not proof of global uniqueness. If the universe or recovery history is incomplete, retain IN_DOUBT.

**False-positive risk:** One witness is called unique because the competing replica was omitted; local COMMITTED is projected to global COMMITTED; retries split one logical transfer into two IDs.

**Evidence classes:** FORMAL for global uniqueness and ownership interval invariants; SOURCE for operation identity, recovery and deduplication; RUNNER for crash cuts, split replicas, replay, retry and late correction; HOST for actual durable ledgers/coordinator/replica recovery; E3 for complete transfer-source universe and exact global commit/owner interval.

**NOT TESTABLE:** No complete ledger/replica/recovery universe, no authorized linearization semantics or no reliable evidence for all ownership intervals.

### GH-V12-07 — Attempt-to-publication proof binds the attempt ID but not all causal inputs

**Fixture:** Attempt A has a valid measurement record and output O. During execution, an asynchronous callback or plugin reads a late-bound source not included in the consumption manifest; output O is published. Alternatively, an attestation is generated for A but publication is retried or replaced, or the same output digest is attached to a different publication event/claim.

**Oracle:** Verify exact invocation, attempt, all actual consumption events, dependency/capture coverage, transformation, runtime configuration, output identity and publication event. Test measurement-hook bypass, late-bound dependencies, asynchronous/native/plugin reads, output replacement, delayed attestation, duplicate publication and cross-attempt output reuse. The successful publication must causally descend from the measured successful attempt, and the measurement must cover every input that can affect the output. Same attempt ID or output digest alone is insufficient.

**False-positive risk:** Attempt identity is treated as measurement truth; an output with matching digest but different publication lineage inherits proof; hidden late input influences output without a recorded read.

**Evidence classes:** FORMAL for causal binding requirements; SOURCE for runtime instrumentation and publication gate; RUNNER for hidden path and substitution fixtures; HOST for actual runtime consumption and publication store; E3 for exact attempt-to-measurement-to-output-to-publication chain.

**NOT TESTABLE:** No trusted actual-consumption boundary or no immutable publication lineage can be observed.

### GH-V12-08 — DURABLE ACK fields match, but durability evidence spans different physical generations

**Fixture:** ACK, commit receipt and recovery read-back all contain the same logical transaction identifier. The receipt was committed on replica generation G1; ACK was emitted by consumer generation G2; read-back is served by a cache or replica that still has G1 data, while the declared failure set includes loss of G1's storage domain. Variants: stale generation alias, receipt replay, cross-attempt reuse, producer closure after ACK, consumer membership change and recovery from a snapshot predating the commit.

**Oracle:** Validate that ACK, commit receipt, storage generation, replica identity, attempt/transaction, producer terminal marker, consumer obligation and recovery read-back refer to the same actual committed event and durability domain. Test every failure class in the declared failure set using the exact recovery path; ensure the read-back is from the required post-failure state rather than a cache or surviving correlated copy excluded by the failure model. Require producer closure and consumer membership closure for the same epoch/cut. Matching text identifiers are not sufficient if physical generation and causal lineage differ.

**False-positive risk:** Logical IDs hide different storage generations; a cache makes lost data appear durable; same-node restart is counted as evidence for a broader failure set; ACK precedes final producer closure.

**Evidence classes:** FORMAL for failure-set and durability implications; SOURCE for transaction binding and ACK state machine; RUNNER for generation mismatch, replay, stale read-back and producer/consumer races; HOST for physical storage, replica domains and actual recovery; E3 for exact transaction/attempt/replica/failure-set attestation.

**NOT TESTABLE:** No authorized failure model, no complete failure-set coverage evidence, no trustworthy physical generation identity or no post-failure recovery/read-back proof.

### GH-V12-09 — Immutable manifest is substituted before selection or omits a required field

**Fixture:** Two manifests share a human-readable claim ID but have different required-evidence matrices or dependency universes. Manifest M1 is signed and immutable; a verifier resolves the claim ID to M2 through a mutable alias or registry. Alternatively, a schema treats an unknown critical field as optional/default, or canonicalization permits two encodings with different semantics to share a digest interpretation.

**Oracle:** Require the exact immutable manifest identity/digest to be selected by an independently authorized claim reference, and bind every predicate proof directly to that digest. Verify schema/version, required-field presence, unknown-critical-field handling, canonical encoding, dependency universe, attempt/output publication and policy/schema versions. Mutate alias resolution, manifest ordering, omitted fields, duplicate keys, unknown fields and canonicalization representations. A valid digest for M1 cannot authorize M2; same claim label is not a manifest identity. Missing or ambiguous canonicalization semantics are NOT TESTABLE, not guessed.

**False-positive risk:** Hash correctness is mistaken for correct manifest selection; mutable alias substitution changes the manifest after proof creation; permissive schema silently drops required semantics.

**Evidence classes:** FORMAL for canonical identity and non-substitution assumptions; SOURCE for schema/canonicalization/selection enforcement; RUNNER for alias, field omission, duplicate-key and encoding differential tests; HOST for actual manifest registry and immutable storage; E3 for exact claim reference and manifest digest binding across all proofs.

**NOT TESTABLE:** No authorized canonical encoding/schema or no immutable and independently selected manifest reference.

### GH-V12-10 — Five predicates are separately signed but share one incomplete upstream measurement

**Fixture:** Five predicate reports have different producers and valid signatures. All rely on the same upstream registry snapshot or capture agent, which omitted a required source or was stale. Alternatively, four predicates use distinct reports generated from one measurement result, while the fifth uses another epoch. The atomic joiner sees one manifest digest in all reports but does not inspect upstream dependency identity.

**Oracle:** For each predicate, verify its exact input universe, producer authority, measurement provenance, dependency graph, scope and semantic relevance. Build a provenance dependency graph and identify shared upstream sources, common-mode failure domains and duplicated measurements. Shared dependencies are not automatically invalid, but must be explicitly disclosed and shown sufficient for each distinct predicate; relabelling one proof is not independence. Verify every predicate proof directly binds the same immutable manifest digest and exact claim fields, and that all dependencies are compatible with one claim cut. Reject missing provenance edges, undisclosed shared sources, cross-epoch evidence, semantically irrelevant evidence and atomic joins over incomplete inputs.

**False-positive risk:** Different signers are mistaken for independent evidence; same manifest digest masks a shared stale source; five PASS labels are accepted despite one predicate lacking its own proof basis.

**Evidence classes:** FORMAL for independence/non-implication and join rules; SOURCE for predicate-specific verifier and provenance traversal; RUNNER for proof reuse, shared-source omission, epoch mismatch and irrelevant-evidence fixtures; HOST for actual producer/source independence and common failure domains; E3 for complete provenance dependency graph and same-manifest atomic join.

**NOT TESTABLE:** No predicate-specific evidence requirements, no provenance dependency graph, no way to assess shared-source/common-mode dependence or no independently verifiable claim manifest.

## 5. Required negative-result semantics

The oracle must preserve distinctions that are easy to collapse:

- **UNKNOWN** is not MISSING; the source may not have been observed.
- **MISSING** is not EMPTY; a required item may be absent.
- **EMPTY** is a positive claim requiring an authorized complete-universe proof.
- **TIMEOUT / RESOURCE_LIMIT** means the computation did not finish; it is not successful termination.
- **PARTIAL_PAGE / UNKNOWN_FRONTIER** means enumeration is incomplete even if all returned items pass.
- **STALE** and **REVOKED** are distinct from invalid signatures.
- **IN_DOUBT** is not settled and cannot be projected to COMMITTED.
- **UNOBSERVED_CONSUMPTION** is not proof of no consumption.
- **NOT_TESTABLE** is not PASS and must not be converted to a favorable default.
- **SHARED_PROVENANCE** is a dependency fact requiring evaluation, not automatic proof of independence or automatic proof of failure.

A verifier should report both the failed predicate and the exact omitted/unknown frontier or provenance dependency that prevented closure.

## 6. Evidence-class boundary

| Class | Can support | Cannot establish alone |
|---|---|---|
| FORMAL | Properties under explicit model assumptions | That deployed code or Host satisfies the model |
| SOURCE | Exact inspected source behavior and static gates | Runtime measurement truth, effective Host state or uninspected paths |
| RUNNER | Exact fixture outcomes for recorded source/build/configuration | Untested Host, storage, deployment, native runtime or failure domains |
| HOST | Observed runtime, storage, replica, capture and recovery behavior in the tested environment | Universal correctness outside the tested environment and declared failure set |
| E3 | Scoped end-to-end attestation over an exact frozen subject and evidence bundle | Broader claims outside attester authority, source universe, environment or time scope |

No evidence class is upgraded by aggregation. Five RUNNER reports do not become HOST evidence. A formal model does not prove that an instrumentation hook observes all actual consumption. A HOST observation does not prove an unobserved replica or source universe is absent. E3 must itself identify its authority, evidence provenance and scope.

## 7. Open decisions retained

This review intentionally does not choose or infer:

1. Bootstrap provisioning authority, custody trust basis, root lifecycle or trust-store governance.
2. Authoritative owners and expected-universe definitions for evidence producers, authority graph, writer membership, append events, replicas, ledgers, consumers and dependencies.
3. Single-cut construction, global ordering, fork resolution, late-event horizon and checkpoint finality.
4. Historical time source, causal ordering, uncertainty and interval-boundary policy.
5. Global transfer linearization/commit and recovery authority.
6. Actual-consumption instrumentation, hidden dependency boundary and retry-equivalence policy.
7. DURABLE failure model, failure set, storage/replica domain and recovery/read-back requirements.
8. Canonical claim schema, canonicalization/digest grammar, required fields and schema evolution.
9. Predicate independence criteria, permitted shared dependencies and common-mode failure treatment.
10. Host/IPC enforcement and E3 attester authority/scope.

Any ACCEPT-critical conclusion that depends on an unresolved item remains NOT TESTABLE or otherwise non-accepting. No new normative numeric threshold, root, owner, policy, primitive, precedence, time mechanism, failure model, digest grammar or vector is introduced.

## 8. Scope and execution declaration

- Read Issue #161 Comment 7884766415 and the V0.12 baseline Comment 7884763759.
- Confirmed V0.11's three-seat intake and the prior GH-001 V0.11 report identity.
- Reviewed all V0.12 modules within the assigned GODHUNTER scope.
- Produced ten concrete adversarial fixtures, each with an event/state oracle, false-positive risk, FORMAL/SOURCE/RUNNER/HOST/E3 boundary and NOT TESTABLE condition.
- Explicitly separated evidence integrity, producer authority, measurement truth, source-universe completeness and semantic relevance.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance performed or claimed.
- No LIHUOAISYS MAIN, Issue #13, Issue #97, PR #96/#99, PR #185/#186, another seat's branch or engineering source modified.
- No merge/deploy/Core/Host integration; no Issue or PR closed.
- No owner, root, policy, primitive, numerical value, precedence, time mechanism, failure model, digest grammar, scope policy or normative vector selected.
- Report is an independent GH-001 artifact on the existing PR #97 branch; PR remains OPEN / DRAFT / NOT MERGED.

**End of LH-N-110｜Repair Contract V0.12 independent targeted review.**


---

## 9.1 Supplemental targeted coverage — Authority-at-Time and Reinstatement Closure

The V0.12 order explicitly includes RC-20 Authority-at-Time and Reinstatement Closure. The following two fixtures make that scope executable rather than treating it as background context. They add no time primitive, ordering policy, owner, dependency policy or numeric threshold.

### GH-V12-11 — Concurrent grant/revocation with uncertain historical ordering

**Fixture:** A grant G and revocation R refer to the same authority subject and overlapping scope. Their records carry individually valid signatures and timestamps that are equal or whose uncertainty intervals overlap. One registry snapshot contains G before R; another contains R before G. A verifier is asked whether operation X was authorized at historical time T. Variants: the registry snapshot is stale; a later correction changes event lineage; a delegation's effective interval differs from its issuance time; a verifier silently uses local wall-clock ordering.

**Oracle:** Bind issuance, effective interval and verification claims to the exact historical subject, operation, scope, event identities and registry/revocation cut. Validate the authority and freshness of the time/causal evidence and preserve its uncertainty. Apply only an already authorized interval-boundary and concurrent-event ordering rule. If the evidence cannot establish a unique order under that rule, return AMBIGUOUS / IN_DOUBT / NOT_TESTABLE; never select a favorable tie-break, infer order from receipt time, or treat current validity as proof of historical validity. Replay with reversed arrival order and stale snapshots; the result must remain non-accepting whenever the causal relation is unresolved.

**False-positive risk:** A valid signature and timestamp are mistaken for an authoritative event order; issuance time is confused with effective time; stale registry state hides a revocation; different verifiers silently choose different tie-breaks.

**Evidence classes:** FORMAL for interval and causal-order properties under explicit assumptions; SOURCE for historical decision and revocation-snapshot enforcement; RUNNER for equal-time, overlapping-uncertainty, reordered-arrival and stale-snapshot fixtures; HOST for actual registry history, time-source provenance and correction behavior; E3 for exact historical subject/scope/event/cut binding.

**NOT TESTABLE:** No authorized time/causal evidence basis, interval-boundary semantics, concurrency ordering rule or fresh historical registry/revocation cut is available. This review does not select any of them.

### GH-V12-12 — Reinstatement misses a transitive consumer or resurrects a revoked derived claim

**Fixture:** Authority A is revoked in epoch E1. A downstream chain contains direct grants, a derived compatibility artifact, a schema/policy registry entry, a replica, a cache, a consumer decision and a previously published output. Reinstatement creates epoch E2 and revalidates the known direct grant, but the dependency inventory omits one transitive cache/consumer or an offline replica. The omitted node continues to serve the E1 ACCEPT, or the E1 revoked ACCEPT is overwritten by the E2 ACCEPT record. Variants: the dependency graph is paginated incompletely; an edge is added during enumeration; a consumer reconnects after the claimed closure; a derived artifact is not linked back to its source authority.

**Oracle:** Require an independently authorized and complete transitive dependency universe for the reinstated subject/scope/epoch, including direct and transitive claims, derived artifacts, compatibility artifacts, schema/policy registries, caches, replicas, consumers and published outputs. Bind each dependency node to the exact source claim and epoch, and require evidence of INVALIDATED, REVALIDATED or AUTHORIZED_NOT_AFFECTED for every enumerated node. Verify that the enumeration frontier and source universe are complete at the claimed cut, and that late-arriving/reconnected consumers cannot silently inherit stale E1 state. Preserve E1 revocation and prior ACCEPT as immutable historical records; E2 must create a new decision lineage and must not rewrite or resurrect E1. Omitted/unknown dependencies, partial pagination, stale replicas or unresolved consumers yield INCOMPLETE_DEPENDENCY_CLOSURE / NOT_TESTABLE, never global reinstatement success.

**False-positive risk:** “All known caches cleared” is mistaken for complete downstream invalidation; a hidden/offline consumer retains revoked authority; a new E2 ACCEPT overwrites the E1 history; a direct-grant revalidation is projected to all derived artifacts and published outputs.

**Evidence classes:** FORMAL for transitive closure and immutable historical-lineage requirements; SOURCE for dependency enumeration, invalidation/revalidation and epoch checks; RUNNER for omitted-edge, late-edge, stale-cache, offline-replica, reconnect and history-overwrite fixtures; HOST for actual cache/replica/consumer inventory and invalidation behavior; E3 for complete dependency-universe commitment and per-node disposition across the exact reinstatement epoch.

**NOT TESTABLE:** No authorized dependency-universe owner/source, complete transitive enumeration proof, consumer/replica coverage evidence or immutable epoch lineage is available. This review does not choose the dependency owner or invalidation policy.

### Supplemental disposition

These two modules remain **PARTIAL**. The contract correctly identifies historical time/causal evidence and transitive reinstatement closure as required, but the actual authority for time ordering, dependency-universe completeness and invalidation policy remains OPEN. Neither fixture was executed against engineering source, Runner, Host or E3; they are contract-level adversarial oracles only.


---

# 10. V0.13 Thirteenth-Round Independent Review — GH-001

**Review target:** LIHUOAISYS Issue #161, Comment 7885024480 (Repair Contract V0.13).  
**Order:** Issue #161, Comment 7885027433.  
**Reviewer:** LH-N-110｜GODHUNTER｜GH-001.  
**Disposition:** AGREE WITH DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.  
**Authority boundary:** REVIEW ONLY. No implementation authority; no engineering Source modification; no Runner/Host/E3 execution.

## 10.1 Scope and evidence boundary

This review addresses all eight GODHUNTER attack surfaces in the order: recursive source-universe completeness; single-cut consistency; global transfer witness uniqueness; producer/consumer closure and failure-set authority; measurement-channel coverage and semantic consumption; manifest semantic lock and predicate evidence laundering; atomic join lifecycle; external consumer/reinstatement anti-resurrection.

V0.13 materially improves the V0.12 contract by making relative completeness, bootstrap premises, snapshot-bound enumeration, cut compatibility, common-mode dependencies and non-accepting outcomes explicit. This review does **not** treat those textual requirements as proof that a real source universe, independent trust root, global witness service, instrumentation boundary, storage failure universe or consumer inventory exists.

Evidence classes:
- **FORMAL:** logical oracle under explicitly stated assumptions; no implementation claim.
- **SOURCE:** static inspection of exact source revision and its actual enforcement paths; not performed.
- **RUNNER:** executed deterministic fixtures against an identified build/source snapshot; not performed.
- **HOST:** observed deployed host/provider state, external channels and real recovery/egress behavior; not performed.
- **E3:** independently bound end-to-end evidence with exact source, operation, attempt, transaction, replica and cut; not performed.

No result below is a discovered production vulnerability. Fixtures are adversarial contract oracles, not observations of deployed behavior.

## 10.2 Findings

### GH-V13-01 — Recursive frontier proves returned pages, not the expected universe

**V0.13 mapping:** §§2–3; Normative Artifact Register items 1–3.

**Fixture:** A source-universe authority manifest declares shards S1 and S2. The page service returns all pages for S1, exhausts its cursor, and signs a final enumeration commitment. S2 is omitted from the authority manifest itself, or a new S3 membership edge is committed while the manifest is being enumerated. A verifier sees no page gap and accepts the frontier as complete.

**Minimal oracle:**
1. Supply expected-universe commitment U0, with page coverage complete relative to U0.
2. Supply an independently authorized meta-universe commitment M0 that either omits a required shard or changes during enumeration.
3. Assert complete(U0) does **not** imply complete(global expected universe).
4. If the authority/cut for M0 is absent, mutable, revoked or inconsistent, assert UNIVERSE_UNAUTHORIZED, META_UNIVERSE_UNKNOWN, SOURCE_MUTATED_DURING_ENUMERATION or UNKNOWN_FRONTIER, never ACCEPT.
5. Replay with reordered pages, repeated cursor, omitted shard and late membership edge; no permutation may turn an unresolved frontier into ACCEPT.

**False-positive risk:** Cursor exhaustion, page signatures and gap-free page indexes are mistaken for proof that the page source represents every required shard/member.

**Evidence:** FORMAL oracle specified here. SOURCE requires verifying that implementation binds expected-universe and meta-universe commitments. RUNNER requires omitted-shard, late-member, cursor-replay and mutation fixtures. HOST/E3 require actual authority and source cut.  
**NOT TESTABLE:** No authorized bootstrap premise, meta-universe source, membership authority or source-cut proof is available. The contract correctly leaves these OPEN; it does not identify an effective authority.

**Disposition:** PARTIAL. Relative-completeness warning is sound, but a verifier still needs an externally authorized premise and an explicit failure mapping for the premise itself.

### GH-V13-02 — Snapshot-bound pagination can still mix cuts through cursor continuation

**V0.13 mapping:** §§3–4.

**Fixture:** Page 1 is read from source cut C1. A source mutation occurs. The continuation token is accepted by a replica now serving C2, and page 2 is individually signed and internally valid. A verifier checks each page signature and sees a cursor chain with no duplicate IDs, but combines C1 and C2.

**Minimal oracle:**
1. Create two source snapshots C1 and C2 with a membership/edge difference.
2. Return page 1 with source/cut C1 and page 2 with source/cut C2.
3. Assert per-page signature validity is insufficient; require equality of committed source/cut/epoch or an already-authorized, verifiable delta-closure relation.
4. If neither condition holds, assert SNAPSHOT_MISMATCH / INCOMPLETE_CUT.
5. Repeat with page order reversed, duplicate continuation, cursor replay and a late append. All incompatible-cut variants remain non-accepting.

**False-positive risk:** A cryptographically valid continuation token is treated as a promise that the next page came from the same immutable snapshot.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER needed for cursor binding and mutation behavior. HOST/E3 needed for replica routing, source epoch and actual snapshot guarantees.  
**NOT TESTABLE:** The contract does not define the authority that issues snapshot identity or whether continuation tokens are snapshot-pinned; these remain OPEN and must not be inferred from token syntax.

**Disposition:** PARTIAL. V0.13 states the invariant but needs exact negative behavior for cross-replica continuation and unavailable historical snapshots.

### GH-V13-03 — Single-cut witness can be internally consistent but stale relative to a late append

**V0.13 mapping:** §4.

**Fixture:** A witness binds membership, writer set, append universe, replica inventory and checkpoint to cut C. After C is issued, a late append with an event timestamp earlier than the apparent horizon becomes visible on a replica omitted from the snapshot. All witness fields still agree on C.

**Minimal oracle:**
1. Construct a complete-looking witness for cut C and bind all listed components to C.
2. Add a late event or newly visible replica whose causal position is before the claimed terminal horizon but whose publication is after witness creation.
3. Assert matching cut labels alone do not prove finality; the witness must include an authorized late-event horizon/finality premise and source-universe coverage at that horizon.
4. If late-event disposition or replica universe is unknown, assert INCOMPLETE_CUT / UNKNOWN_FRONTIER, not terminal closure.
5. Reorder arrival and publication across replicas; any event causally within the claimed horizon must not disappear solely because it arrived after witness assembly.

**False-positive risk:** Same-cut identifiers are mistaken for a complete temporal boundary, while delayed visibility is ignored.

**Evidence:** FORMAL for causal compatibility assumptions; SOURCE/RUNNER for late-append and replica-order behavior; HOST/E3 for real replication, publication and finality guarantees.  
**NOT TESTABLE:** No authorized cut/finality or late-arrival policy is selected by this review.

**Disposition:** PARTIAL. Single-cut binding is necessary, not sufficient, unless the cut closure horizon is itself justified.

### GH-V13-04 — Global transfer witness set can be unique only inside a truncated recovery universe

**V0.13 mapping:** §6 RC-16.

**Fixture:** A transfer from predecessor P to successor S1 is recorded in the primary ledger. During partition/recovery, a replica or restored backup emits a second valid witness for P→S2. The queried witness registry returns only the primary ledger record and reports one result. Both witnesses are signed by an issuer valid at the presented local cut.

**Minimal oracle:**
1. Seed a witness registry with one valid witness W1 for operation O and predecessor P.
2. Add a second valid witness W2 for the same O/P but a different successor, on a replica/recovery branch omitted from the enumerated universe.
3. Assert count(returned witnesses)=1 does not establish global uniqueness.
4. If replica/recovery universe authority or coverage is incomplete, assert IN_DOUBT; do not assign a settled owner or infer that W1 is globally unique.
5. Repeat with replayed W1, restored older generation, reordered witness arrival and competing successors. Any unresolved conflict remains non-accepting.

**False-positive risk:** A single returned witness is treated as a unique global linearization result even though the search universe is incomplete or an older recovery generation can reappear.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER required for conflict detection and generation binding. HOST/E3 required for actual ledger, replica, restore and issuer authority behavior.  
**NOT TESTABLE:** No authorized global witness universe, recovery-generation authority, fencing rule or linearization policy is selected here.

**Disposition:** PARTIAL. V0.13 correctly requires non-equivocation/fencing but leaves actual witness-universe and recovery authority OPEN.

### GH-V13-05 — Producer and consumer closures can match a trace label while referring to different obligation histories

**V0.13 mapping:** §7 RC-21.

**Fixture:** Producer closure for trace T is complete through epoch E2. Consumer obligation closure for the same trace label T is complete through E1, where one consumer was removed or restored between E1 and E2. ACK and commit receipt are each valid, but ACK refers to a different attempt or replica generation than commit/read-back.

**Minimal oracle:**
1. Supply producer closure (trace T, epoch E2, cut C2).
2. Supply consumer closure (trace T, epoch E1, cut C1) and individually valid ACK/commit/read-back records with mismatched attempt or replica-generation identifiers.
3. Assert equal trace labels and local closure PASS are insufficient.
4. Require exact same terminal epoch/cut or a pre-authorized, verifiable causal-compatibility relation, plus exact transaction/attempt/replica binding across ACK, commit and read-back.
5. If any binding differs or consumer/failure universe is incomplete, assert non-terminal INCOMPLETE_CLOSURE / NOT_TESTABLE.

**False-positive risk:** A shared trace identifier masks divergent membership histories, or individually valid receipts are assembled from different transactions.

**Evidence:** FORMAL oracle specified; SOURCE/RUNNER for binding enforcement and epoch permutations; HOST/E3 for actual consumer registry, ACK durability and replica generation.  
**NOT TESTABLE:** The contract leaves causal compatibility, consumer membership authority and transaction identity semantics OPEN.

**Disposition:** PARTIAL. Required bindings are identified, but no normative rule yet determines compatibility or the complete consumer universe.

### GH-V13-06 — Failure-set coverage is vacuous when the declared failure universe excludes the failure under test

**V0.13 mapping:** §7 RC-21 durability paragraph.

**Fixture:** A test declares failure universe F={process restart}. Every member of F is tested and passes. Actual storage topology also has replica rollback, stale-volume restore and region-level loss, none of which are in F. The test report says all failure cases passed.

**Minimal oracle:**
1. Provide caller-defined failure set F0 and complete PASS evidence for every member of F0.
2. Provide an independently authorized failure-domain universe F1 where F0 is a strict subset, or leave F1 authority unknown.
3. Assert coverage(F0) cannot imply coverage(F1).
4. If F1 is unknown or not authorized, assert durability result NOT_TESTABLE; if a known member of F1 is omitted, assert FAILURE_UNIVERSE_INCOMPLETE.
5. A process restart result must not be generalized to storage/replica/region failure.

**False-positive risk:** Exhaustive testing of a self-selected list is presented as exhaustive durability coverage.

**Evidence:** FORMAL oracle specified; SOURCE/RUNNER for failure-matrix enforcement; HOST/E3 for real topology, storage and recovery domains.  
**NOT TESTABLE:** The responsible authority for failure-domain universe and its scope is not selected by V0.13 and remains OPEN.

**Disposition:** PARTIAL. Fail-closed language is correct; actual failure-universe authority and scope remain unresolved.

### GH-V13-07 — Measurement coverage can be complete for declared channels while a semantically relevant path bypasses observation

**V0.13 mapping:** §8 RC-17.

**Fixture:** Measurement covers all declared file/network APIs. The writer obtains input through a plugin/native extension or shared-memory/device path that bypasses the measured API boundary. Publication digest is valid and bound to attempt ID, but the consumed input set is incomplete.

**Minimal oracle:**
1. Declare measured channel universe M and provide complete measurements for every m∈M.
2. Inject a semantically relevant input through path H outside M that changes output.
3. Assert measurement completeness relative to M does not establish actual consumption completeness.
4. Require an independently justified expected-channel universe or a proof that H is impossible/irrelevant to the claimed operation.
5. If H cannot be observed or excluded, assert COVERAGE_UNKNOWN / non-accepting; a valid attempt ID and output digest do not override it.
6. Repeat with aliases, prefetch/cache, asynchronous callback and late-bound plugin paths.

**False-positive risk:** API-level coverage or signed instrumentation reports are mistaken for semantic consumption truth.

**Evidence:** FORMAL oracle specified; SOURCE/RUNNER for code-path and fixture coverage; HOST for native/plugin/IPC/device and runtime behavior; E3 for exact input-to-attempt-to-publication binding.  
**NOT TESTABLE:** No authorized runtime/input-channel universe or semantic-relevance policy is supplied. The review does not choose one.

**Disposition:** PARTIAL. V0.13 explicitly names hidden channels, but proof of channel-universe completeness and semantic irrelevance remains open.

### GH-V13-08 — Manifest bytes are stable while verifier semantics drift through schema alias/default migration

**V0.13 mapping:** §9.1–9.2.

**Fixture:** Two verifiers receive identical manifest bytes and digest. Verifier A uses schema V1, where a missing field is invalid. Verifier B uses schema V2, where the same field has a default or alias mapping. Both report digest match but derive different predicate inputs and accept different evidence sets.

**Minimal oracle:**
1. Supply byte-identical manifest M and digest D to verifier A and B.
2. Supply distinct schema/canonicalization/required-field registry versions that interpret M differently.
3. Assert digest(M) equality does not imply semantic equivalence.
4. Require exact schema identity/version, canonicalization semantics, required-field authority/version, alias/unknown handling and migration lineage to be bound to the claim.
5. If any semantic component is absent, ambiguous, revoked or mismatched, assert MANIFEST_SEMANTICS_UNBOUND / non-accepting.

**False-positive risk:** Cryptographic integrity of bytes is confused with integrity of verifier interpretation.

**Evidence:** FORMAL oracle specified; SOURCE/RUNNER for schema selection, canonicalization and default handling; E3 for exact verifier/configuration and manifest binding.  
**NOT TESTABLE:** No authorized digest grammar, schema evolution authority or canonicalization policy is chosen in this review.

**Disposition:** PARTIAL. Semantic-lock direction is necessary; authority/version binding remains a required deliverable, not an established fact.

### GH-V13-09 — Predicate-specific evidence can be laundered through a shared upstream assertion

**V0.13 mapping:** §9.2.

**Fixture:** Five ACCEPT-critical predicates each receive a different signed artifact and producer identity. All five artifacts derive their decisive value from the same upstream checkpoint or measurement claim. That upstream claim is stale or false, and downstream artifacts do not independently re-observe their propositions.

**Minimal oracle:**
1. Create five distinct signed artifacts P1–P5 with distinct IDs and producers.
2. Record a shared decisive dependency D for all five.
3. Corrupt or revoke D while leaving signatures on P1–P5 valid.
4. Assert signature count and producer count do not imply five independent proofs.
5. Require each predicate to have its own proposition/premises/source universe and predicate-specific sufficiency rule; if D is common-mode and no authorized sufficiency basis resolves it, all affected predicates remain PARTIAL/non-accepting.

**False-positive risk:** Provenance diversity is mistaken for epistemic independence; a single stale source is amplified into multiple apparent confirmations.

**Evidence:** FORMAL oracle specified; SOURCE/RUNNER for dependency-graph propagation and revocation; HOST/E3 for actual producer provenance and observation independence.  
**NOT TESTABLE:** Predicate sufficiency and acceptable common-mode dependency policy remain governance decisions.

**Disposition:** PARTIAL. V0.13 properly separates disclosure from sufficiency but does not provide authority to decide sufficiency.

### GH-V13-10 — Atomic join can expose an accepted prefix during crash/retry despite a shared manifest digest

**V0.13 mapping:** §9.3.

**Fixture:** A join requires proofs P1–P5 under manifest D. The writer persists join header and P1–P3, publishes an ACCEPT-visible index entry, then crashes before P4–P5 and final audit record are durable. A retry with the same idempotency key reads the visible prefix and returns success, or a competing join for a superseding manifest publishes concurrently.

**Minimal oracle:**
1. Configure a join requiring exact set {P1,…,P5} and manifest D.
2. Inject crash after any strict subset has persisted but before all required proof references and final commit record are durable.
3. Assert no reader can observe ACCEPT for any strict prefix.
4. Retry/replay the same operation and race a competing/superseding join; assert exactly one complete authorized result may become visible, or state remains non-accepting/IN_DOUBT.
5. Verify read-after-commit and recovery bind to same operation, manifest, attempt and storage generation; partial visibility or stale replay must never be upgraded to ACCEPT.

**False-positive risk:** A shared digest or idempotency key is mistaken for atomicity; a partially durable join becomes externally visible as a complete decision.

**Evidence:** FORMAL state-machine oracle specified; SOURCE/RUNNER for crash injection, visibility and retry; HOST for storage transaction/recovery behavior; E3 for exact operation/attempt/replica and read-back binding.  
**NOT TESTABLE:** V0.13 explicitly leaves transaction semantics and primitive selection OPEN. This review does not choose a primitive or claim atomic behavior exists.

**Disposition:** PARTIAL. Lifecycle checklist is useful, but atomicity cannot be accepted until an authorized transaction contract and evidence exist.

### GH-V13-11 — Reinstatement closes the registered consumer graph but misses an egress copy that remains usable

**V0.13 mapping:** §10.

**Fixture:** A revoked ACCEPT is consumed by registered internal consumers, all of which are invalidated. An external webhook, exported signed bundle, downstream mirror or offline client holds a usable copy and reconnects after E2 reinstatement. Registry reports KNOWN-SUBGRAPH-CLOSED while external copy can still be presented as valid.

**Minimal oracle:**
1. Revoke claim A in E1 and publish a derived output to at least one registered consumer and one unregistered/egress path.
2. Reinstatement E2 invalidates every registered node and reports KNOWN-SUBGRAPH-CLOSED.
3. Attempt to consume E1 output through the unregistered/offline/reconnected path.
4. Assert KNOWN-SUBGRAPH-CLOSED must never be interpreted as GLOBAL-REINSTATEMENT-CLOSED; old E1 claims remain revoked and cannot be revalidated by E2 absent a new authorized decision lineage.
5. If egress universe or offline-consumer disposition is unknown, global closure remains NOT TESTABLE.

**False-positive risk:** Registry-local cleanup is presented as global revocation or reinstatement closure while a signed/exported copy remains actionable.

**Evidence:** FORMAL oracle specified; SOURCE/RUNNER for token/cache/epoch validation; HOST for real egress, webhook, mirror and offline consumer behavior; E3 for external-consumer universe and exact claim lineage.  
**NOT TESTABLE:** No authorized egress/consumer universe or enforcement boundary is identified. The review does not assume all external copies can be recalled.

**Disposition:** PARTIAL. Distinction between known-subgraph and global closure is correct; global consumer coverage remains an external governance and host-evidence gap.

## 10.3 Cross-cutting review matrix

| V0.13 area | GH-001 finding | Disposition | Minimum missing proof |
|---|---|---|---|
| Universe-of-universes / bootstrap | GH-V13-01 | PARTIAL | Authorized bootstrap premise and meta-universe coverage |
| Snapshot pagination/frontier | GH-V13-02 | PARTIAL | Same-cut continuation or authorized delta closure |
| Single-cut / late event | GH-V13-03 | PARTIAL | Finality horizon and late-event/replica completeness |
| RC-16 transfer | GH-V13-04 | PARTIAL | Complete witness/recovery universe and authorized fencing/linearization |
| RC-21 closure | GH-V13-05 | PARTIAL | Same epoch/cut or authorized causal compatibility; exact receipt binding |
| Failure-set authority | GH-V13-06 | PARTIAL | Independently authorized failure-domain universe |
| RC-17 measurement | GH-V13-07 | PARTIAL | Expected channel universe and semantic relevance proof |
| Manifest semantics | GH-V13-08 | PARTIAL | Authorized schema/canonicalization/required-field version binding |
| Predicate evidence | GH-V13-09 | PARTIAL | Predicate-specific sufficiency and common-mode policy |
| Atomic join | GH-V13-10 | PARTIAL | Authorized transaction semantics plus crash/recovery evidence |
| Reinstatement / egress | GH-V13-11 | PARTIAL | External consumer/egress universe and anti-resurrection evidence |

## 10.4 Overall disposition

**AGREE WITH DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.13 is a substantive improvement over V0.12: it no longer treats a complete returned set as a complete world, explicitly separates governance bootstrap premises from system-verifiable evidence, rejects page/cut splicing, rejects a lone witness as global uniqueness, distinguishes producer and consumer closure, and separates byte integrity from semantic interpretation.

The remaining blockers are not solved by adding more field names or requiring more signatures. They require authority-bearing premises and evidence that bind the expected universe, exact cut, operation/attempt/transaction/replica, semantic interpretation and external consumer boundary. Where those premises are absent, the correct outcome is NOT TESTABLE / NON-ACCEPTING. This review deliberately does not select their owners, policies, primitives, time/finality mechanisms, failure models, digest grammar or normative vectors.

**Execution statement:** 11 contract-level adversarial fixtures/oracles authored in this review. No engineering Source was inspected or modified; no Runner, Host or E3 fixture was executed. No finding is represented as a reproduced implementation defect. No other seat V0.13 report was read. No MAIN file, PR #96/#99, PR #185/#186, or another seat branch was modified. No merge, deployment, Core integration or Host integration occurred.


---

# 11. V0.14 Fourteenth-Round Targeted Independent Review — GH-001

**Review target:** LIHUOAISYS Issue #161, Comment 7885124955 (Repair Contract V0.14).  
**Order:** Issue #161, Comment 7885127696.  
**Reviewer:** LH-N-110｜GODHUNTER｜GH-001.  
**Disposition:** AGREE WITH DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.  
**Authority boundary:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.

## 11.1 Scope and evidence boundary

This round targets V0.14's new or rewritten requirements: bootstrap authority applicability; meta-universe completeness; immutable snapshot content and pagination; cross-domain cut-witness issuer authority and causal compatibility; shared control-plane/rollback dependencies; RC-16 offline recovery and finality; RC-21 claim-scope/failure-universe mapping and closure/ACK lineage; RC-17 semantic channel coverage and non-influence; manifest/verifier authority freshness; atomic join visibility/recovery; and reinstatement across external/offline egress.

The review supplies contract-level adversarial fixtures and executable-style oracles (inputs, predicates and expected result classes). It does **not** claim these were run against an implementation. No engineering Source was inspected or modified; no Runner, Host or E3 execution was authorized or performed.

Evidence classes:
- **FORMAL:** logical counterexample/oracle under explicitly stated premises.
- **SOURCE:** inspection of exact source revision and enforcement paths; NOT PERFORMED.
- **RUNNER:** execution against an identified source/build snapshot; NOT PERFORMED.
- **HOST:** observation of deployed control planes, replicas, storage, egress and recovery; NOT PERFORMED.
- **E3:** independently bound end-to-end evidence with exact authority, source, operation, attempt, transaction, replica and cut; NOT PERFORMED.
- **GOVERNANCE:** institutionally authorized premise, scope or policy; cannot be inferred from technical signatures or this review.

No item below is a reproduced implementation vulnerability. The fixtures are contract oracles only.

## 11.2 Module-level dispositions

| V0.14 module | Direction | Acceptance disposition | Principal unresolved condition |
|---|---|---|---|
| §2 Bootstrap Authority Applicability | AGREE | PARTIAL | Issuer-universe authority and authority-at-time evidence |
| §3 Immutable Snapshot & Pagination | AGREE | PARTIAL | Content commitment semantics and independently grounded expected universe |
| §4 Cross-Domain Cut Witness | AGREE | PARTIAL | Issuer scope plus verifiable causal/finality relation |
| §5 Independence Graph | AGREE | PARTIAL | Dependency-universe completeness and predicate sufficiency |
| §6 RC-16 Finality | AGREE | PARTIAL | Offline branch universe and authorized fencing/finality |
| §7 RC-21 Claim Scope / Closure | AGREE | PARTIAL | Claim-profile mapping and compatible obligation cuts |
| §8 RC-17 Semantic Coverage | AGREE | PARTIAL | Independent semantic completeness/non-influence evidence |
| §9 Manifest / Atomic Join | AGREE | PARTIAL | Verifier authority snapshot and externally observable atomic lifecycle |
| §10 Reinstatement / Egress | AGREE | PARTIAL | Authorized external consumer universe and reconnect enforcement |
| §11 Negative Oracle States | AGREE | PARTIAL | Complete, non-collapsing state semantics and propagation |

V0.14 is directionally sound. None of the above modules is accepted as operationally closed merely because the contract names the required fields or negative states.

## 11.3 Findings and executable-style oracles

### GH-V14-01 — Expired or scope-narrowed bootstrap authority remains falsely applicable through a stale cache

**V0.14 mapping:** §2; §11 (STALE_OR_REVOKED, SCOPE_MISMATCH).

**Fixture:** Authority A is valid for domain D1, subject S, scope X, epoch E1 until T1. At T1 it expires; alternatively, revocation or scope narrowing is issued. A verifier with cached registry state from before T1 evaluates a claim for D1/S/X at T2 or for scope Y. The signature and document digest remain valid.

**Oracle:**
~~~text
authority A: valid_interval=[T0,T1), scope=X
claim: time=T2, scope=Y, registry_snapshot=R0_before_expiry
assert signature_valid(A) == true
assert applicable(A, claim) != ACCEPT
assert result in {STALE_OR_REVOKED, SCOPE_MISMATCH, NOT_TESTABLE}
~~~
Repeat with revocation, supersession, narrowing, clock-boundary equality, conflicting issuers, stale replica and cache rollback. No valid document signature may override claim-time applicability.

**False-positive risk:** Authenticity of the authorization instrument is confused with continuing applicability to this exact claim/time/scope.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would verify authority-at-time, expiry, revocation and cache behavior. HOST/E3 would need authoritative registry freshness and exact claim-time evidence. GOVERNANCE must establish the actual issuer, instrument and applicability rules.  
**NOT TESTABLE:** No effective issuer universe, clock/freshness authority or revocation source is selected by this review.

**Disposition:** PARTIAL. V0.14 correctly separates existence from applicability but does not itself supply an authoritative freshness/anti-rollback basis.

### GH-V14-02 — Meta-universe omission survives a complete issuer registry and all local issuer signatures

**V0.14 mapping:** §§2–3; META_UNIVERSE_INCOMPLETE.

**Fixture:** Registry R lists issuers I1 and I2, both valid and fully enumerated. A third issuer I3 has authority over a required domain but is absent from R because the registry's own membership source omitted it. Every page of R is correctly signed and cursor-complete.

**Oracle:**
~~~text
assert complete_pages(R) == true
assert valid(I1) and valid(I2)
assert expected_issuer_universe(R) == UNKNOWN
assert result != ACCEPT
assert result in {META_UNIVERSE_INCOMPLETE, UNIVERSE_UNAUTHORIZED, NOT_TESTABLE}
~~~
Mutation variants: add I3 after enumeration begins; split I3 into an omitted shard; revoke the registry publisher; present a valid but stale meta-registry snapshot. Absence of I3 from R must never prove I3 does not exist.

**False-positive risk:** Complete enumeration of a self-declared issuer list is mistaken for proof that the issuer list itself is complete.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would verify recursive membership binding and omission behavior. HOST/E3 would require actual issuer-registry lineage and cross-domain authority evidence. GOVERNANCE must authorize the meta-universe boundary.  
**NOT TESTABLE:** V0.14 identifies the need for a meta-universe boundary but does not identify its authoritative source.

**Disposition:** PARTIAL. Recursive authority is recognized, but the root of completeness remains an external premise.

### GH-V14-03 — Snapshot ID and page signatures remain valid while immutable content has changed

**V0.14 mapping:** §3; SNAPSHOT_CONTENT_MISMATCH, PAGE_REPLAY, PAGE_GAP, SOURCE_MUTATED.

**Fixture:** Snapshot label S and source epoch E are reused after a page body is replaced. Page 0 is from content version V1; page 1 is replayed from V0; both carry valid signatures from a signer authorized at their respective issuance times. Cursor indexes are contiguous, but the pages do not belong to one content root.

**Oracle:**
~~~text
p0 = signed_page(S, content_root=R1, index=0)
p1 = signed_page(S, content_root=R0, index=1)
assert signature_valid(p0) and signature_valid(p1)
assert p0.snapshot_id == p1.snapshot_id
assert p0.content_root != p1.content_root
assert verify_snapshot([p0,p1]) in
  {SNAPSHOT_CONTENT_MISMATCH, PAGE_REPLAY, SOURCE_MUTATED}
assert verify_snapshot([p0,p1]) != ACCEPT
~~~
Also test duplicate page with different body, same index/different hash, cursor gap, overlap, replay after revocation, late mutation, source epoch rollback and a complete cursor over an incomplete expected universe.

**False-positive risk:** Stable snapshot label, valid signatures and gap-free page numbers are treated as immutable content identity.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would verify content-root binding, cursor lineage and replay detection. HOST/E3 would verify source immutability and read-back from actual replicas.  
**NOT TESTABLE:** V0.14 intentionally leaves digest grammar and commitment primitive OPEN; no construction is selected here.

**Disposition:** PARTIAL. The required binding is correct; without authorized commitment semantics, the clause is not yet an executable acceptance contract.

### GH-V14-04 — Cross-domain witness issuer is valid in each domain but unauthorized to assert causal compatibility

**V0.14 mapping:** §4; WITNESS_SCOPE_INSUFFICIENT, NON_COINCIDENT_SNAPSHOTS.

**Fixture:** Issuer W is authorized to sign source A's checkpoint and source B's checkpoint independently, but has no demonstrated authority to assert a causal relation between A and B. It signs one witness containing both digests and labels them a single cut. A late append on B is causally prior to the claimed terminal state on A.

**Oracle:**
~~~text
assert authorized(W, source_A, claim_A)
assert authorized(W, source_B, claim_B)
assert cross_domain_authority(W, relation_A_B) == UNKNOWN
assert witness_contains(digest_A, digest_B)
assert result in {WITNESS_SCOPE_INSUFFICIENT, NON_COINCIDENT_SNAPSHOTS, NOT_TESTABLE}
assert result != ACCEPT
~~~
Repeat with incompatible epochs, delayed event, replica lag, checkpoint ancestry mismatch, issuer revoked at claim time and a witness that only attests to the digest list.

**False-positive risk:** A signer authorized to attest to component snapshots is assumed authorized and competent to attest to their causal relation.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would test issuer-scope and compatibility enforcement. HOST/E3 would need independent source-domain observations and late-event evidence. GOVERNANCE must establish cross-domain witness authority.  
**NOT TESTABLE:** No witness issuer, domain authority or causal-compatibility policy is selected.

**Disposition:** PARTIAL. V0.14 correctly distinguishes common packaging from common state; it does not provide the authority or evidence closing the causal relation.

### GH-V14-05 — Shared control-plane rollback creates common-mode failure despite distinct services, keys and registries

**V0.14 mapping:** §5; DEPENDENCY_UNIVERSE_INCOMPLETE.

**Fixture:** Services A and B have different names, endpoints, signing keys and registry IDs. Both load trust roots and freshness state from control plane C and restore from backup generation G. C is rolled back to an older configuration that re-enables a revoked issuer. A and B independently report PASS using their local service identities.

**Oracle:**
~~~text
assert service_id(A) != service_id(B)
assert key_id(A) != key_id(B)
assert registry_id(A) != registry_id(B)
assert dependency(A,C) and dependency(B,C)
rollback(C, old_generation)
assert common_mode(A,B,C) == true
assert independence_claim(A,B) != ACCEPT
assert result in {DEPENDENCY_UNIVERSE_INCOMPLETE, NOT_TESTABLE}
~~~
Variants include shared backup/restore authority, release pipeline, trust-store provisioning, schema registry, measurement agent and replica recovery controller. A missing dependency edge must not be interpreted as independence.

**False-positive risk:** Naming and credential diversity are counted as independent evidence while a common rollback root controls both observations.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would inspect dependency propagation and rollback fixtures. HOST would require actual control-plane, backup, release and trust-store topology. E3 would bind dependencies to tested claims. GOVERNANCE must authorize the dependency-universe boundary and sufficiency policy.  
**NOT TESTABLE:** V0.14 does not define an authorized dependency-universe source or predicate-specific sufficiency threshold.

**Disposition:** PARTIAL. The common-mode graph direction is correct; completeness and sufficiency remain unresolved.

### GH-V14-06 — Offline recovery branch returns a competing transfer after apparent settlement

**V0.14 mapping:** §6 RC-16; IN_DOUBT / NON-SETTLED.

**Fixture:** Online ledger L records transfer O from predecessor P to successor S1. Offline recovery branch B was partitioned before the transfer and later restores an older generation containing a valid competing witness P→S2. Online enumeration reports exactly one result and marks O settled before B reconnects.

**Oracle:**
~~~text
online_witnesses(O,P) = {W1(P -> S1)}
offline_branch_status(B) = UNAVAILABLE
assert count(online_witnesses) == 1
assert offline_branch_status(B) != CLOSED_BY_AUTHORIZED_FINALITY
assert settlement(O) in {IN_DOUBT, NON_SETTLED}
assert settlement(O) != GLOBAL_UNIQUE
reconnect(B, W2(P -> S2))
assert settlement(O) != ACCEPT
~~~
Also test stale restore, duplicate retry, branch-generation rollback, late correction, issuer revocation and a fencing token whose authority/scope does not cover B.

**False-positive risk:** Current online uniqueness is treated as global finality while an offline branch can still produce a competing valid history.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would test competing-witness and restore-state handling. HOST/E3 would need actual branch inventory, recovery journals, fencing and finality observations. GOVERNANCE must authorize settlement/finality boundary.  
**NOT TESTABLE:** No offline-branch universe, fencing authority or finality mechanism is selected.

**Disposition:** PARTIAL. The non-settlement rule is correct; settlement cannot be claimed until the offline universe is closed under an authorized rule.

### GH-V14-07 — DURABLE claim scope is narrower than the failure register, or the register is broader than the claim

**V0.14 mapping:** §7.1 RC-21; CLAIM_FAILURE_SCOPE_MISMATCH.

**Fixture A (under-coverage):** A DURABLE claim asserts survival across process restart and replica rollback. Its authorized failure register covers only process restart. All listed tests pass.

**Fixture B (overreach):** A claim is authorized only for process restart, but a report silently generalizes the result to region loss and storage corruption because those domains appear in a broad failure catalog.

**Oracle:**
~~~text
claim_scope = authorized_scope(claim)
register_scope = authorized_scope(failure_register)
tested_scope = observed_failure_tests
assert tested_scope <= register_scope
assert register_scope covers claim_scope
assert report_scope == claim_scope
if any assertion is false:
    result = CLAIM_FAILURE_SCOPE_MISMATCH
    assert result != DURABLE_ACCEPT
~~~
Unknown claim profile, expired topology, changed generation, missing exclusion or caller-authored failure list must yield NOT TESTABLE, not inferred scope.

**False-positive risk:** A test list is treated as authorization, or narrow authorization is silently expanded into a broader durability promise.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would verify claim-profile mapping and result scoping. HOST/E3 would require current topology/generation and actual failure-domain evidence. GOVERNANCE must authorize the DURABLE profile and exclusions.  
**NOT TESTABLE:** V0.14 does not select claim owner, scope policy or failure model; this review does not invent one.

**Disposition:** PARTIAL. Scope coverage is the right question, but normative mapping and authoritative profile remain OPEN.

### GH-V14-08 — Producer and consumer closures are locally PASS but incompatible; ACK lineage is assembled from different attempts

**V0.14 mapping:** §7.2 RC-21; CLOSURE_CUT_INCOMPATIBLE.

**Fixture:** Producer closure P is complete at cut C2 after a late event. Consumer closure C is complete at C1 before the event. ACK is from attempt A1, commit receipt from A2, recovery record from replica generation G1 and read-back from G2. Each artifact is individually signed and valid.

**Oracle:**
~~~text
assert producer_closure(P) == PASS
assert consumer_closure(C) == PASS
assert P.trace == C.trace
assert P.cut != C.cut
assert authorized_causal_compatibility(P.cut,C.cut) != true
assert ack.attempt != commit.attempt
assert recovery.generation != readback.generation
assert result in {CLOSURE_CUT_INCOMPATIBLE, NOT_TESTABLE}
assert terminal_ACK == false
~~~
Variants include consumer reconnect after closure, removal/reinstatement, late obligation, transaction ID reuse, retry alias and receipt replay.

**False-positive risk:** Matching trace labels and individually valid receipts are mistaken for one coherent causal and durable commit lineage.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would verify exact tuple and compatibility enforcement. HOST/E3 would require consumer registry, obligation history, ACK durability, replica generation and read-after-commit lineage.  
**NOT TESTABLE:** No authorized causal-compatibility relation or complete consumer-obligation universe is provided.

**Disposition:** PARTIAL. V0.14 identifies the needed bindings but does not establish the relation making differing cuts compatible.

### GH-V14-09 — Authorized channel abstraction is complete syntactically but omits an output-influencing native or asynchronous path

**V0.14 mapping:** §8 RC-17; SEMANTIC_COVERAGE_UNVERIFIABLE.

**Fixture:** Channel register M is authorized and all declared channels are measured. A plugin/native extension writes a value through shared memory after the observer's measurement point; an asynchronous callback or device path changes the published output. The observer reports complete coverage of M and a non-influence statement based on the same observer.

**Oracle:**
~~~text
assert authorized(channel_universe=M)
assert measured_all(M) == true
inject_hidden_path(H, changes_output=true)
assert H not_in M
assert independent(non_influence_proof(H), observer) == false
assert semantic_coverage in {SEMANTIC_COVERAGE_UNVERIFIABLE, NOT_TESTABLE}
assert semantic_coverage != ACCEPT
~~~
Variants include aliasing, mmap/shared memory, native/plugin calls, prefetch/cache, device I/O, async callbacks, dynamic loading and late-bound configuration. A path can be excluded only if its non-influence proof does not depend on the same blind spot.

**False-positive risk:** Authorized and exhaustive enumeration of an abstraction is confused with proof that it covers every semantically relevant output-influencing path.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would inspect path coverage and fixtures. HOST is needed for native/plugin/device/runtime behavior. E3 would bind exact input paths, attempt and output.  
**NOT TESTABLE:** No semantic abstraction, independent observer or non-influence standard is selected.

**Disposition:** PARTIAL. V0.14 correctly separates authority from semantic coverage; the independent proof obligation remains undefined.

### GH-V14-10 — Verifier uses stale authority/revocation snapshot while manifest bytes and schema ID remain unchanged

**V0.14 mapping:** §9.1; VERIFIER_AUTHORITY_STALE.

**Fixture:** Manifest M and schema ID S are unchanged. Verifier V1 evaluates using authority snapshot R1 before issuer revocation. V2 evaluates using R2 after revocation. Both report matching manifest digest and schema ID; join code combines V1's ACCEPT with V2's unrelated PASS.

**Oracle:**
~~~text
assert digest(M,V1) == digest(M,V2)
assert schema_id(V1) == schema_id(V2)
assert authority_snapshot(V1) != authority_snapshot(V2)
assert issuer_revoked_at(join_cut) == true
assert result in {VERIFIER_AUTHORITY_STALE, STALE_OR_REVOKED}
assert join_acceptance != ACCEPT
~~~
Test stale registry, rollback to old authority state, schema registry content mutation under same ID, conflicting alias/default rules, delayed revocation propagation and verifiers using incompatible authority cuts.

**False-positive risk:** Manifest byte identity is mistaken for semantic and authority-state identity across verifiers.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would inspect verifier snapshot selection and registry resolution. HOST/E3 would require actual registry freshness, revocation propagation and join-cut observations.  
**NOT TESTABLE:** No authority registry content commitment, freshness source or verifier compatibility policy is selected.

**Disposition:** PARTIAL. V0.14 correctly expands semantic identity to authority state; authoritative snapshot and acceptable compatibility relation remain OPEN.

### GH-V14-11 — Atomic join leaks partial ACCEPT to one reader and recovers a different state to another

**V0.14 mapping:** §9.2; JOIN_PARTIALLY_VISIBLE, JOIN_RECOVERY_AMBIGUOUS.

**Fixture:** Join J requires proof set {P1,P2,P3}. Writer persists P1/P2 and an index pointer, making ACCEPT visible to reader R1, then crashes before P3 and final audit commit. Recovery reconstructs J without P3, while reader R2 sees pending. Retry reuses the same idempotency key; competing join J2 uses a superseding manifest.

**Oracle:**
~~~text
required = {P1,P2,P3}
persist(J,{P1,P2})
publish_index(J, ACCEPT)
crash_before(P3, final_audit)
assert reader(R1).state != ACCEPT
assert reader(R2).state != ACCEPT
assert recover(J) in {JOIN_PARTIALLY_VISIBLE, JOIN_RECOVERY_AMBIGUOUS}
assert retry(J).state != ACCEPT unless full authorized set is durably proven
assert competing_join(J2) cannot create dual terminal winners
~~~
Inject crash before/after each persistence and visibility boundary; vary reader cache, retry order, idempotency collision, revocation/supersession race, replica rollback and audit-log lag.

**False-positive risk:** A nominal all-or-nothing statement, common manifest digest or idempotency key is treated as proof of linearizable visibility and crash-safe recovery.

**Evidence:** FORMAL state-machine oracle specified. SOURCE/RUNNER would require deterministic crash injection and multi-reader observation. HOST would require actual storage transaction and recovery behavior. E3 would bind operation, proof set, attempt, replica and read-back.  
**NOT TESTABLE:** Transaction primitive, linearization point and reader-consistency semantics remain deliberately OPEN.

**Disposition:** PARTIAL. V0.14 correctly refuses to select a primitive; atomic join remains a design obligation, not an accepted property.

### GH-V14-12 — Offline/exported output remains actionable after registered-subgraph reinstatement

**V0.14 mapping:** §10; EGRESS_UNIVERSE_INCOMPLETE, OFFLINE_CONSUMER_NOT_REVALIDATED.

**Fixture:** Claim A is revoked and all registered consumers are invalidated. A signed export E1 has already been downloaded by an offline consumer, mirrored to an unregistered endpoint or queued in webhook retry. The registry reports REGISTERED-SUBGRAPH-CLOSED. Later, the consumer reconnects and accepts E1 using cached pre-revocation authority.

**Oracle:**
~~~text
assert registered_subgraph_closed(A) == true
assert egress_universe_complete == false
assert offline_copy(E1).exists == true
reconnect(consumer,E1)
assert validate(E1,current_authority_snapshot) != ACCEPT
assert result in {EGRESS_UNIVERSE_INCOMPLETE, OFFLINE_CONSUMER_NOT_REVALIDATED, NOT_TESTABLE}
assert GLOBAL_REINSTATEMENT_CLOSED != true
~~~
Variants include webhook retries, mirror replay, stale cache, exported bundle, offline signature verification, delayed reconnect, reinstatement with a new epoch and an old artifact presented under a new wrapper.

**False-positive risk:** Registry-local invalidation is presented as global closure although an external copy remains independently usable.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would test epoch/freshness validation and cache/replay paths. HOST would require actual egress, webhook, mirror and offline-consumer observations. E3 would bind external consumer universe and claim lineage. GOVERNANCE must define external consumers in scope and meaning of revocation for exported copies.  
**NOT TESTABLE:** V0.14 correctly refuses to assume all copies can be recalled; no authorized external consumer universe or reconnect enforcement boundary is supplied.

**Disposition:** PARTIAL. Registered closure can be reported narrowly; global reinstatement closure is not established.

### GH-V14-13 — Negative states collapse into generic failure or are silently retried into ACCEPT

**V0.14 mapping:** §11 Negative Oracle States.

**Fixture:** A verifier receives SOURCE_MUTATED, then retries against a newer source and obtains a locally complete result. Another receives TIMEOUT and silently treats missing pages as empty. A third maps STALE_OR_REVOKED to a warning while retaining ACCEPT from a prior cache.

**Oracle:**
~~~text
for state in V0_14_NEGATIVE_STATES:
    assert state != ACCEPT
    assert state is preserved in audit_lineage
    assert retry cannot erase state without a new authorized claim/cut
~~~
Instantiate this for every negative state enumerated in V0.14 §11. Also test unknown/missing/empty, timeout, resource exhaustion, source unavailable, stale/revoked, scope mismatch, incompatible cut and partial recovery. Retry must create or bind a new claim lineage; it must not rewrite the prior negative result.

**False-positive risk:** Error normalization, empty defaults, stale cached ACCEPT or retry logic silently converts unresolved evidence into success.

**Evidence:** FORMAL oracle specified. SOURCE/RUNNER would inspect state mapping, retry and audit propagation. HOST/E3 would need actual timeout/resource/recovery and externally visible state behavior.  
**NOT TESTABLE:** V0.14 lists negative states but does not define complete transition algebra, precedence, retry lineage or preservation rules; this review does not select them.

**Disposition:** PARTIAL. Explicit negative labels are valuable; they must be proven non-accepting throughout every consumer and retry path.

## 11.4 Cross-cutting evidence matrix

| Finding | Primary module | Direction | Evidence presently authored | Required but not performed |
|---|---|---|---|---|
| GH-V14-01 | Bootstrap applicability | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-02 | Meta-universe | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-03 | Snapshot content | AGREE / PARTIAL | FORMAL | SOURCE, RUNNER, HOST, E3 |
| GH-V14-04 | Cross-domain witness | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-05 | Common-mode graph | AGREE / PARTIAL | FORMAL | SOURCE, RUNNER, HOST, E3 |
| GH-V14-06 | RC-16 finality | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-07 | RC-21 failure scope | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-08 | RC-21 closure | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-09 | RC-17 semantics | AGREE / PARTIAL | FORMAL | SOURCE, RUNNER, HOST, E3 |
| GH-V14-10 | Manifest authority | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-11 | Atomic join | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-12 | Reinstatement egress | AGREE / PARTIAL | FORMAL | GOVERNANCE, SOURCE, RUNNER, HOST, E3 |
| GH-V14-13 | Negative-state preservation | AGREE / PARTIAL | FORMAL | SOURCE, RUNNER, HOST, E3 |

## 11.5 Overall disposition

**AGREE WITH DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.14 materially improves the contract by separating authorization existence from applicability, requiring immutable snapshot content binding, distinguishing component signatures from cross-domain causal authority, naming common rollback dependencies, tying DURABLE claims to their actual failure scope, requiring semantic coverage beyond channel enumeration, and making verifier authority freshness and external egress explicit.

The remaining blockers are authority- and evidence-bearing, not merely syntactic:
1. A bootstrap instrument must be applicable at the exact claim time, scope and domain, and its issuer universe must itself be authorized and complete.
2. A snapshot commitment must bind actual content and page lineage, not merely a label or individually valid page signatures.
3. A cut witness must be authorized for the cross-domain relation it asserts; common packaging is not causal compatibility.
4. Independence requires a sufficiently complete common-mode dependency graph; distinct service names or keys are not proof.
5. RC-16 finality cannot be claimed while an offline branch remains capable of producing a competing witness absent an authorized finality/fencing rule.
6. RC-21 durability and closure require claim-scope mapping, compatible obligation cuts and one receipt/ACK/commit/recovery/read-back lineage.
7. RC-17 requires an independently justified semantic boundary or non-influence proof; observer self-report cannot close its own blind spot.
8. Manifest identity must include verifier authority/revocation snapshot at the join cut; atomic join remains unproven until visibility and recovery semantics are authorized and evidenced.
9. Registered-subgraph closure must not be renamed global egress closure while offline/exported copies can remain actionable.

**Execution statement:** 13 contract-level adversarial fixtures/oracles authored in this review. These are executable-style specifications only; none was run. No engineering Source was inspected or modified. No Runner, Host or E3 fixture was executed. No GOVERNANCE premise was selected. No root, owner, policy, primitive, precedence, time/finality mechanism, failure model, scope policy, numeric threshold, digest grammar, transaction primitive or normative vector was chosen. No MAIN file, PR #96/#99, PR #185/#186 or another seat's branch was modified. No merge, deployment, Core integration or Host integration occurred. No other seat's V0.14 report was read.

**Conclusion:** V0.14 is a meaningful contract refinement, not evidence of implementation closure. Every unresolved authority, universe, semantic, causal, recovery or egress premise remains PARTIAL / NOT TESTABLE / NON-ACCEPTING.


---

# 12. V0.15 Fifteenth-Round Targeted Independent Review — GH-001

**Review target:** LIHUOAISYS Issue #161, Comment 7885231354 (Repair Contract V0.15).  
**Order:** Issue #161, Comment 7885233672.  
**Reviewer:** LH-N-110｜GODHUNTER｜GH-001.  
**Disposition:** AGREE WITH DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.  
**Authority boundary:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.

## 12.1 Scope, re-entry and evidence boundary

This round targets V0.15's five recursive boundaries and their cross-module consequences: issuer authority-state and revocation/suspension/scope-narrowing publication-source universe; expected-universe authority/provenance/completeness distinct from immutable content commitment; source-read authority versus proposition-bound cross-domain witness/finality authority; dependency-universe completeness across shared backup, restore, disaster-recovery and rollback roots; verifier authority/revocation-state comparability at one exact authorized join cut; negative-state preservation through retry/recovery; and effects on RC-16, RC-17, RC-21, manifest, atomic join and reinstatement.

Re-entry reads performed for this work instance:
- Issue #161 Comment 7885233672 (order) and Comment 7885231354 (V0.15 baseline).
- Issue #13 read-only; no comment, edit or state change.
- Issue #97 issue metadata and latest comments read for OUTPUT context. Its current title/body describe PROJECT ACADEMIA; the recent comment stream contains GH-001's V0.14 delivery receipt. No unrelated Issue #97 project work was changed.
- MAIN README, 獵神行者 README and WORK_QUEUE, central address directory, announcement index, authorization index, LIHUOOS Current System and shared method database entry read.
- Existing PR #97 state checked: OPEN / DRAFT / NOT MERGED. Existing report file read from GH-001's own branch before append.

The V0.15 contract text is reviewed as supplied in Issue #161 Comment 7885231354. This review does not assert that V0.15 is deployed or that any implementation enforces its clauses.

Evidence classes:
- **GOVERNANCE:** authorized institutional premise, source universe, scope or policy. NOT ESTABLISHED by this review.
- **SPECIFICATION:** V0.15 contract language and stated obligations.
- **FORMAL:** logical fixture/oracle under explicit premises. Authored below; not an implementation test.
- **SOURCE:** exact implementation-source inspection; NOT PERFORMED.
- **RUNNER:** execution against a pinned source/build; NOT PERFORMED.
- **HOST:** observation of actual control planes, registries, replicas, storage, recovery and egress; NOT PERFORMED.
- **E3:** independently bound end-to-end evidence for exact authority, source, claim, operation, attempt, transaction, replica and cut; NOT PERFORMED.

No reproduced implementation vulnerability is claimed. All fixtures below are contract-level adversarial specifications only.

## 12.2 Module-level disposition

| V0.15 module / boundary | Design direction | Acceptance disposition | Main unresolved condition |
|---|---|---|---|
| §2 Authority-State & Revocation-Source Universe | AGREE | PARTIAL | Publication-source authority, omission boundary and exact-cut ordering |
| §3 Expected-Universe Provenance | AGREE | PARTIAL | Independent provenance/completeness of the authority defining expected members |
| §4 Proposition-Bound Witness Authority | AGREE | PARTIAL | Authorized proposition profile and evidence of causal/finality relation |
| §5 Dependency Universe / Restore Authority | AGREE | PARTIAL | Completeness of backup/restore/DR authority universe and predicate sufficiency |
| §6 Verifier State at Exact Join Cut | AGREE | PARTIAL | Authoritative cut relation and compatible state semantics across verifiers |
| §7 Negative Oracle States | AGREE | PARTIAL | Non-accepting transition, retry lineage, clearing authority and audit preservation |
| §§8–10 Cross-module / Engineering Boundary | AGREE | PARTIAL | Claim-bound closure across RC-16/17/21, join, recovery and external consumers |

No module is accepted as operationally closed. V0.15 improves the specification and names distinct failure classes; it does not establish governance roots, implementation enforcement or observed behavior.

## 12.3 Findings and executable-style contract oracles

### GH-V15-01 — Revocation is published through an authorized channel omitted from the queried revocation-source universe

**V0.15 mapping:** §2; REVOCATION_SOURCE_UNIVERSE_INCOMPLETE, AUTHORITY_STATE_INCOMPLETE, META_UNIVERSE_INCOMPLETE.

**Fixture:** Issuer I has a valid grant recorded in authority register R. The verifier queries R and every revocation channel listed by R. A separate channel C is authorized by the institution to publish suspension or scope narrowing for I, but C is omitted from the declared publication-source universe. C publishes a scope narrowing effective before the claim's join cut. All queried channels report no revocation; signatures, page commitments and local freshness checks pass.

**Oracle:**
~~~text
known_sources = enumerate_sources(R)
assert authorized_to_publish(C, SUSPENSION_OR_SCOPE_NARROWING, I)
assert C not_in known_sources
assert all_queried_sources_report_no_change(known_sources, I)
assert effective_at(C.scope_narrowing, exact_claim_cut)

assert verify_authority_state(I, exact_claim_cut) in {
  REVOCATION_SOURCE_UNIVERSE_INCOMPLETE,
  AUTHORITY_STATE_INCOMPLETE,
  META_UNIVERSE_INCOMPLETE,
  NOT_TESTABLE
}
assert result != ACCEPT
~~~
Mutations: C is temporarily unavailable; C's index is stale; C is a secondary publication channel; a valid suspension is superseded; publication order differs from ingestion order; effective time precedes observed publication time; one replica has the narrowing and another does not. "No record found" in the queried subset must not become "no revocation exists."

**False-positive risk:** A complete scan of known channels is confused with proof that all authorized publication channels were known and scanned.

**Evidence:** SPECIFICATION + FORMAL oracle authored. GOVERNANCE must establish which institutions/channels may grant, suspend, revoke, narrow or supersede authority. SOURCE/RUNNER would verify source enumeration and ordering enforcement. HOST/E3 would require actual publication logs, freshness, replica and exact-cut observations.  
**NOT TESTABLE:** V0.15 requires the universe but does not identify its institutionally authoritative root or independently verifiable omission boundary.

**Disposition:** AGREE / PARTIAL. This addresses V0.14's stale/expired-authority gap conceptually, but the recursive source-of-sources question remains open.

### GH-V15-02 — Expected-universe root and every page are valid, but an authorized shard is omitted before the root is constructed

**V0.15 mapping:** §3; EXPECTED_UNIVERSE_AUTHORITY_UNVERIFIED, EXPECTED_UNIVERSE_INCOMPLETE, KNOWN_SUBGRAPH_ONLY.

**Fixture:** Expected-universe publisher P is authorized to sign the universe manifest. P obtains shard list S from a subordinate index that omits an authorized shard S3. P constructs root R over S1 and S2; every page is immutable, correctly signed, gap-free and consistent with R. The content commitment is cryptographically correct for the members it contains. S3 contains an in-scope issuer or claim obligation.

**Oracle:**
~~~text
assert authorized(P, expected_universe_manifest)
assert valid_content_commitment(R, members={S1,S2})
assert all_pages_match_root_and_cursor(R)
assert authorized_shard(S3, exact_claim_scope)
assert S3 not_in members(R)

assert content_integrity(R) == PASS
assert expected_universe_completeness(R) != PASS
assert verify_universe(R) in {
  EXPECTED_UNIVERSE_INCOMPLETE,
  EXPECTED_UNIVERSE_AUTHORITY_UNVERIFIED,
  KNOWN_SUBGRAPH_ONLY,
  NOT_TESTABLE
}
assert result != GLOBAL_UNIVERSE_COMPLETE
assert result != ACCEPT
~~~
Mutations: omitted shard appears after manifest signing; shard is hidden by an alias; subordinate index is rolled back; shard ownership changes at the cut; a valid root is reused for a new epoch; all pages are complete for the wrong expected set. Recompute the root over the wrong set and confirm content integrity remains PASS while universe completeness remains non-accepting.

**False-positive risk:** A valid immutable commitment is mistaken for proof that the committed member set was the correct and complete expected universe.

**Evidence:** SPECIFICATION + FORMAL oracle authored. GOVERNANCE must authorize P and the expected-universe definition. SOURCE/RUNNER would verify that universe provenance and content commitment are independent predicates. HOST/E3 would require independently grounded shard inventory and cut-specific membership evidence.  
**NOT TESTABLE:** No independent authority for the expected-member boundary or shard-discovery completeness is selected.

**Disposition:** AGREE / PARTIAL. V0.15 explicitly separates provenance, completeness and content integrity, but does not prove the expected-universe source itself complete.

### GH-V15-03 — Source-read authority is valid for both domains, but the witness issuer lacks authority over the proposition it signs

**V0.15 mapping:** §4; WITNESS_PROPOSITION_UNAUTHORIZED, WITNESS_SCOPE_INSUFFICIENT, WITNESS_FINALITY_AUTHORITY_MISSING.

**Fixture:** Witness service W can read checkpoints A and B and sign source-read receipts for each. W has no grant for the proposition "A and B are causally compatible at cut C" and no finality/settlement authority. W combines two valid read receipts into a signed statement that a transfer is globally settled. A late event in B is causally prior to the claimed terminal state in A.

**Oracle:**
~~~text
assert source_read_authorized(W,A)
assert source_read_authorized(W,B)
assert witness_issuance_authorized(W,read_receipt_A)
assert witness_issuance_authorized(W,read_receipt_B)
assert proposition_authorized(W,causal_compatibility_A_B_C) != true
assert finality_authorized(W,settlement_A_B_C) != true
assert signed_witness_contains(read_receipt_A,read_receipt_B)

assert verify_witness(witness) in {
  WITNESS_PROPOSITION_UNAUTHORIZED,
  WITNESS_SCOPE_INSUFFICIENT,
  WITNESS_FINALITY_AUTHORITY_MISSING,
  NON_COINCIDENT_SNAPSHOTS,
  NOT_TESTABLE
}
assert result != ACCEPT
~~~
Mutations: W is authorized for causal compatibility but not finality; authorized for one subject but not another; proposition authority expired or narrowed before C; the witness is re-signed by a source-read key; shared trace IDs are equal but event ordering conflicts; finality is inferred from two successful reads.

**False-positive risk:** Authority to access evidence or sign a receipt is silently promoted into authority to certify the proposition inferred from that evidence.

**Evidence:** SPECIFICATION + FORMAL oracle authored. GOVERNANCE must authorize proposition types, subject/scope and any finality role. SOURCE/RUNNER would verify the grant is bound to the exact proposition, not merely signer or source. HOST/E3 would need independently observed event ordering, source state and exact cut.  
**NOT TESTABLE:** V0.15 distinguishes authority classes but does not define an authorized proposition catalogue or prove the causal/finality facts.

**Disposition:** AGREE / PARTIAL. The V0.14 component-signature counterexample is narrowed, not eliminated, until proposition-specific grants and causal evidence are independently grounded.

### GH-V15-04 — Shared backup/restore authority rolls back multiple apparently independent services and resurrects revoked trust state

**V0.15 mapping:** §5; COMMON_RESTORE_AUTHORITY_UNKNOWN, DEPENDENCY_UNIVERSE_INCOMPLETE.

**Fixture:** Services A and B have different runtime identities, keys, endpoints and registry replicas. Both restore trust roots, revocation indexes and verifier configuration from shared backup authority BR. BR restores generation G0, which predates issuer revocation and scope narrowing. The dependency graph records service, key and registry edges but omits BR and its restore approver. Both services restart successfully and independently report local PASS.

**Oracle:**
~~~text
assert service_identity(A) != service_identity(B)
assert key_id(A) != key_id(B)
assert dependency(A,BR) and dependency(B,BR)
assert BR.restore_generation == G0_before_revocation
assert restore_authority(BR) not_in declared_dependency_universe

assert common_restore_root(A,B) == true
assert authority_state_after_restore(A) != current_authority_state
assert authority_state_after_restore(B) != current_authority_state
assert verify_independence(A,B) in {
  COMMON_RESTORE_AUTHORITY_UNKNOWN,
  DEPENDENCY_UNIVERSE_INCOMPLETE,
  NOT_TESTABLE
}
assert result != INDEPENDENT_ACCEPT
~~~
Mutations: separate backup buckets but same restore approver; distinct restore approvers but shared signing root; disaster-recovery automation bypasses normal approval; key-custody backup restores an old trust anchor; replica journal rollback replays stale revocation state; egress cache is restored from a pre-revocation snapshot.

**False-positive risk:** Runtime/service/key separation is mistaken for independence while a shared restore authority can move all services to the same obsolete trust state.

**Evidence:** SPECIFICATION + FORMAL oracle authored. GOVERNANCE must define which backup/restore/DR actors and authorities are in scope. SOURCE/RUNNER would inspect dependency disclosure and rollback handling. HOST would require actual backup lineage, restore approval and generation evidence. E3 would bind the common root to the exact claim and tested services.  
**NOT TESTABLE:** V0.15 expands candidate dependencies but does not establish a complete inventory or predicate-specific independence threshold.

**Disposition:** AGREE / PARTIAL. V0.14's common-control-plane counterexample remains possible through an omitted restore authority; naming the class does not prove universe completeness.

### GH-V15-05 — Scope narrowing is effective before the exact join cut; each verifier's snapshot is locally fresh but the join combines incompatible authority states

**V0.15 mapping:** §6; VERIFIER_AUTHORITY_CUT_INCOMPARABLE, JOIN_CUT_SCOPE_CONFLICT, VERIFIER_AUTHORITY_STALE.

**Fixture:** Two predicate verifiers V1 and V2 evaluate the same manifest. V1 reads authority snapshot R1 immediately before a scope narrowing becomes effective. V2 reads R2 immediately after it. Both snapshots satisfy their own TTL/freshness policy at local read time. V1's claim scope includes X; the narrowed authority no longer covers X at the authorized join cut J. The join combines V1's PASS with V2's PASS for a different predicate and does not compare their authority states relative to J.

**Oracle:**
~~~text
assert locally_fresh(R1,V1.read_time)
assert locally_fresh(R2,V2.read_time)
assert scope_narrowing_effective_at(R1,J)
assert scope_narrowing_effective_at(R2,J)
assert applicable(R1,claim_scope_X,cut=J) != true
assert applicable(R2,claim_scope_X,cut=J) != true
assert compare_authority_state(R1,R2,exact_cut=J) != COMPATIBLE

assert verify_join_authority(V1,V2,J) in {
  VERIFIER_AUTHORITY_CUT_INCOMPARABLE,
  JOIN_CUT_SCOPE_CONFLICT,
  VERIFIER_AUTHORITY_STALE,
  NOT_TESTABLE
}
assert join_result != ACCEPT
~~~
Mutations: narrowing publication is delayed to one replica; effective time differs from observation time; supersession ordering is ambiguous; one verifier uses a stale but longer TTL; same schema/digest with different scope maps; each verifier is fresh relative to different clocks; one verifier evaluates a different subject or claim scope.

**False-positive risk:** Local freshness is mistaken for mutual comparability and claim-time applicability at one exact decision cut.

**Evidence:** SPECIFICATION + FORMAL oracle authored. GOVERNANCE must authorize exact join-cut semantics and effective-time rules. SOURCE/RUNNER would verify cross-verifier comparison and rejection. HOST/E3 would require actual clock/freshness, publication ordering, verifier snapshots and join read-back.  
**NOT TESTABLE:** V0.15 requires comparability but does not select a common time/finality mechanism or normative compatibility relation.

**Disposition:** AGREE / PARTIAL. This directly tests V0.14's verifier freshness gap. The requirement is sound; an authorized comparison rule and implementation evidence are absent.

### GH-V15-06 — Retry or recovery clears a negative state without a new authorized claim/cut, laundering an incomplete universe into ACCEPT

**V0.15 mapping:** §7; all new negative states, especially REVOCATION_SOURCE_UNIVERSE_INCOMPLETE, AUTHORITY_STATE_INCOMPLETE, EXPECTED_UNIVERSE_INCOMPLETE, KNOWN_SUBGRAPH_ONLY, COMMON_RESTORE_AUTHORITY_UNKNOWN, VERIFIER_AUTHORITY_CUT_INCOMPARABLE and JOIN_CUT_SCOPE_CONFLICT.

**Fixture:** Attempt A1 encounters a revocation-source timeout and records REVOCATION_SOURCE_UNIVERSE_INCOMPLETE. The caller retries as A2 against only the remaining reachable sources. The retry helper treats missing source as an empty list and returns PASS. A3 restores a cached partial manifest and carries forward the same claim ID while dropping A1's negative state. The final join sees only A3's PASS and emits ACCEPT.

**Oracle:**
~~~text
A1 = evaluate(claim=C, source_status={revocation_channel: TIMEOUT})
assert A1.state == REVOCATION_SOURCE_UNIVERSE_INCOMPLETE
assert A1.accepting == false

A2 = retry_same_claim(C, omit_unavailable_source=true)
assert A2.state in {
  REVOCATION_SOURCE_UNIVERSE_INCOMPLETE,
  AUTHORITY_STATE_INCOMPLETE,
  NOT_TESTABLE
}
assert A2.state != ACCEPT

A3 = recover_from_cached_partial(A2)
assert A3.claim_lineage == C
assert A3.prior_negative_states contains A1.state
assert final_join(A1,A2,A3) != ACCEPT
~~~
Repeat for unknown/missing/empty values, resource limit, source unavailable, expected-shard omission, witness proposition unauthorized, common restore authority unknown, offline branch, join-cut scope conflict and partial atomic join. A new successful attempt may establish a new claim only if it binds a newly authorized source universe, exact cut and complete evidence; it cannot rewrite the historical failure.

**False-positive risk:** Retry success, default-empty parsing, cache recovery or error normalization silently erases the reason the prior claim was non-accepting.

**Evidence:** SPECIFICATION + FORMAL state-transition oracle authored. SOURCE/RUNNER would inspect retry, recovery, cache and audit-state transitions. HOST/E3 would require actual timeout, resource exhaustion, recovery and externally visible state lineage. GOVERNANCE must specify who may supersede or clear a negative state and under what new claim/cut.  
**NOT TESTABLE:** V0.15 lists negative states but does not define a complete transition algebra, clearing authority, retry lineage or precedence rules.

**Disposition:** AGREE / PARTIAL. Negative-state names improve diagnosis; they do not prove every downstream consumer preserves them.

### GH-V15-07 — RC-16, RC-17 and RC-21 pass separate local checks but do not describe one compatible end-to-end claim

**V0.15 mapping:** §§4–8; RC-16, RC-17, RC-21, manifest and atomic join.

**Fixture:** RC-16 reports a transfer settled from online witnesses while an offline recovery branch remains unavailable. RC-17 reports complete channel coverage based on a declared abstraction whose native asynchronous path is not independently excluded. RC-21 reports durable producer/consumer closure, but its receipt and ACK lineage uses a different attempt and replica generation. Each module's local verifier returns PASS against a locally fresh authority snapshot. The manifest combines these results under one operation label.

**Oracle:**
~~~text
assert RC16.local_result == PASS
assert RC16.offline_branch_status != CLOSED_BY_AUTHORIZED_FINALITY
assert RC17.local_result == PASS
assert RC17.semantic_universe_independently_complete != true
assert RC21.local_result == PASS
assert RC21.receipt_attempt != RC21.ack_attempt
assert RC21.recovery_generation != RC21.readback_generation

assert same_claim_lineage(RC16,RC17,RC21) != PROVEN
assert authority_comparable_at_exact_join_cut(RC16,RC17,RC21) != true
assert manifest_join(RC16,RC17,RC21) in {
  IN_DOUBT, NON_SETTLED, SEMANTIC_COVERAGE_UNVERIFIABLE,
  CLOSURE_CUT_INCOMPATIBLE, VERIFIER_AUTHORITY_CUT_INCOMPARABLE,
  NOT_TESTABLE
}
assert manifest_join_result != ACCEPT
~~~
Mutations: local PASS results from different claims; same operation label but different subject; late offline witness; hidden semantic path; producer/consumer closure at incompatible cuts; retry reuses transaction ID; recovery restores pre-revocation verifier state.

**False-positive risk:** Multiple locally valid module results are treated as composable evidence without a shared claim, authority, causal cut and attempt lineage.

**Evidence:** SPECIFICATION + FORMAL cross-module oracle authored. SOURCE/RUNNER would verify exact binding and module-to-join enforcement. HOST/E3 would require observed offline branch, semantic path, consumer obligation, attempt, transaction, replica and read-back evidence. GOVERNANCE must define accepted claim profile and cross-module composition rule.  
**NOT TESTABLE:** No common normative claim profile, causal compatibility relation or atomic transaction primitive is selected.

**Disposition:** AGREE / PARTIAL. V0.15's distinctions help prevent category substitution; cross-module acceptance composition remains unproven.

### GH-V15-08 — Reinstatement closes registered consumers but a restored offline/exported artifact bypasses the current authority-state cut

**V0.15 mapping:** §§2, 5–8; RC-16/RC-21, manifest, atomic join and reinstatement.

**Fixture:** A claim is revoked or narrowed. Registered consumers are invalidated and the registered graph reports closure. An offline export, mirror or backup copy remains available. A shared restore root later restores the consumer's cached verifier authority state and exported artifact from a pre-revocation generation. On reconnect, the consumer accepts the old artifact using its locally fresh restored snapshot; no comparison is made to the current authority-state and exact reinstatement cut.

**Oracle:**
~~~text
assert registered_consumers_invalidated(claim)
assert registered_graph_closed(claim)
assert offline_export_exists(claim)
assert restore_root_generation < revocation_generation
assert restored_verifier_snapshot_locally_fresh
assert restored_verifier_snapshot_comparable_to_current_cut != true

assert reconnect_validate(old_export, exact_current_cut) in {
  OFFLINE_CONSUMER_NOT_REVALIDATED,
  COMMON_RESTORE_AUTHORITY_UNKNOWN,
  VERIFIER_AUTHORITY_CUT_INCOMPARABLE,
  JOIN_CUT_SCOPE_CONFLICT,
  EGRESS_UNIVERSE_INCOMPLETE,
  NOT_TESTABLE
}
assert GLOBAL_REINSTATEMENT_CLOSED != true
assert old_export_acceptance != ACCEPT
~~~
Mutations: webhook retry, mirror replay, backup restore, offline signature-only validation, stale cache, wrapper re-signing, consumer reconnect after a new epoch and scope narrowing between export and reconnect.

**False-positive risk:** Registered-subgraph closure and local verifier freshness are mistaken for global invalidation and current authority applicability.

**Evidence:** SPECIFICATION + FORMAL oracle authored. GOVERNANCE must define external consumer scope and revocation effect on exported copies. SOURCE/RUNNER would test epoch and reconnect validation. HOST would require actual backup, mirror, cache, egress and consumer observations. E3 would bind the external artifact to the claim and exact cut.  
**NOT TESTABLE:** V0.15 does not establish a complete external consumer universe or a universal mechanism for invalidating offline copies.

**Disposition:** AGREE / PARTIAL. V0.14's egress counterexample remains viable through restore/recovery; V0.15 makes the authority class more visible but does not close global reinstatement.

## 12.4 V0.14 counterexample disposition — eliminated, narrowed or still viable

| V0.14 counterexample | V0.15 change | Fifteenth-round result |
|---|---|---|
| Stale/expired/scope-narrowed authority accepted | Adds publication-source universe and exact-cut applicability | NARROWED; still viable if an authorized revocation channel is omitted or unavailable |
| Meta-universe / issuer omission | Adds authority-state source universe | NARROWED; still viable if source-of-sources boundary is not independently authorized |
| Snapshot content/page mutation or replay | Separates expected-universe provenance from content commitment | PARTIALLY ADDRESSED; content integrity can pass for an incomplete expected set |
| Cross-domain witness signed by component reader | Adds proposition-bound witness authority | NARROWED; still viable if proposition grant is absent, stale or not bound to exact subject/cut |
| Shared control-plane rollback | Explicitly adds backup/restore/DR authority | NARROWED; still viable if common restore root or approver is omitted |
| RC-16 offline branch finality | Adds finality authority as distinct proposition class | NOT CLOSED; offline branch/finality universe and actual fencing evidence remain absent |
| RC-21 claim scope and closure lineage | Exact join-cut comparability added to verifier state | NOT CLOSED; claim/receipt/ACK/recovery lineage and common cut still need evidence |
| RC-17 semantic completeness | No new semantic proof primitive in the five recursive boundaries | NOT CLOSED; channel abstraction can retain a hidden output-influencing path |
| Verifier locally fresh but mutually incompatible | Adds exact join-cut comparability | NARROWED; no normative comparison/finality relation selected |
| Atomic join partial visibility/recovery | Retains V0.14 atomicity constraints | NOT CLOSED; no transaction primitive, linearization point or crash evidence |
| Reinstatement / offline exported copy | Restore authority added to dependency candidates | NARROWED; external/offline consumer universe and reconnect enforcement remain open |
| Retry clears negative state | Adds negative state names | NOT CLOSED; transition/clearing authority and preservation lineage are unspecified |

**Summary:** V0.15 does more than rename V0.14 gaps: it makes five recursive boundaries explicit and separates propositions that were previously easy to conflate. However, none of the V0.14 counterexamples is eliminated at implementation/evidence level by specification text alone. Several are narrowed conceptually; omitted-source, omitted-shard, shared-restore, incompatible-cut, offline-branch and retry-laundering fixtures remain valid contract-level challenges unless an authorized completeness boundary and enforcement evidence are supplied.

## 12.5 Evidence and test status

| Evidence class | This round |
|---|---|
| GOVERNANCE | NOT ESTABLISHED; no issuer, revocation-source, expected-universe, proposition, restore or join-cut policy selected |
| SPECIFICATION | V0.15 Comment 7885231354 read and mapped |
| FORMAL | 8 adversarial executable-style fixtures/oracles authored |
| SOURCE | NOT PERFORMED |
| RUNNER | NOT PERFORMED |
| HOST | NOT PERFORMED |
| E3 | NOT PERFORMED |

All eight findings include a fixture, expected oracle, false-positive risk, evidence class and NOT TESTABLE condition. No actual implementation vulnerability, test pass, deployment property or runtime behavior is claimed.

## 12.6 Overall disposition

**AGREE WITH DIRECTION / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.15 makes an important conceptual improvement: it distinguishes not only whether a record is valid, but who can publish changes to its authority state; not only whether a content root is immutable, but who defines the expected universe; not only whether a witness can read two sources, but whether it is authorized to certify the proposition relating them; not only whether services are separate, but whether they share a restore authority; and not only whether verifier snapshots are locally fresh, but whether they are comparable at one exact join cut.

The remaining blockers are not solved by adding more fields:
1. **Authority-state closure:** institutionally authorized issuer and revocation-publication-source universes, including omission and unavailable-source behavior, must be independently grounded.
2. **Expected-universe closure:** the authority defining expected members and the omission boundary must be independent from the content root that commits those members.
3. **Proposition authority:** each witness must be authorized for the exact proposition, subject, scope and cut; source-read rights cannot be promoted to causal or finality authority.
4. **Restore independence:** backup, restore, disaster-recovery, trust-store, key-custody, registry and cache roots must be within a justified dependency universe; naming them is not proof of completeness.
5. **Join-cut comparability:** local TTL/freshness cannot substitute for an authorized common cut and compatible authority-state semantics.
6. **Negative-state preservation:** retry, recovery, cache and join transitions must not erase prior non-accepting states without a new authorized claim/cut and auditable supersession.
7. **Cross-module closure:** RC-16/17/21, manifest, atomic join and reinstatement need one compatible claim/authority/attempt/cut lineage; local PASS results do not compose automatically.

**Execution statement:** Eight contract-level adversarial fixtures/oracles authored. None was executed against source or runtime. No engineering Source was inspected or modified. No Runner, Host or E3 test was performed. No governance premise or policy was selected. No root, owner, policy, primitive, precedence, time/finality mechanism, failure model, scope policy, numeric threshold, digest grammar, transaction primitive or normative vector was chosen. No MAIN file, PR #96/#99, PR #185/#186, another seat's branch or engineering Source was modified. No merge, deployment, Core integration or Host integration occurred. No other seat's fifteenth-round report was read.

**Conclusion:** V0.15 is a stronger design draft than V0.14, but remains PARTIAL / NOT TESTABLE / NON-ACCEPTING wherever the authority universe, expected universe, proposition, restore boundary, exact join cut or negative-state lineage is not independently established.
