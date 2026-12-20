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
