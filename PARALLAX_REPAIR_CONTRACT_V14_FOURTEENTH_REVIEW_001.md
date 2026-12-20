# PARALLAX｜REPAIR CONTRACT V0.14｜FOURTEENTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Baseline:** LIHUOAISYS Issue #161 Comment 7885124955 (Repair Contract V0.14); order Comment 7885127696.  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing PARALLAX PR #96 branch only.  
**Scope:** RC-21 claim-scope/failure-universe mapping, producer/consumer closure compatibility and receipt/ACK/read-back lineage; RC-16 offline recovery branch/finality; RC-17 semantic coverage/non-influence; manifest authority freshness/atomic join; relevant reinstatement egress interactions.

## 0. Executive disposition

**V0.14: AGREE DIRECTION / MATERIAL CLOSURE IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.14 materially improves the contract by distinguishing authority applicability from the existence of an authority record, content identity from a snapshot label, cross-domain witness authority from a digest bundle, claim scope from a failure inventory, and semantic coverage from channel enumeration. The added negative states are useful and correctly prevent several silent downgrades.

However, the draft still mostly specifies *what evidence must be bound* rather than a complete acceptance oracle for *who authoritatively defines the binding relation, how its completeness is established, and which exact state transition makes the claim final*. The remaining gaps are not solved by adding more IDs or signatures. They require the authorized policy premises already marked OPEN to be supplied by the responsible authority; this review does not select them.

| Module | Disposition | Reason |
|---|---|---|
| Authority applicability / claim scope | AGREE / PARTIAL | The fields are right, but conflict resolution, issuer-universe completeness and applicability at the exact claim cut remain unresolved |
| Immutable snapshot / pagination | AGREE / PARTIAL | Content commitment is necessary; a commitment alone does not prove the committed source universe or page acquisition was complete |
| Cross-domain cut witness | AGREE / PARTIAL | Authority and causal compatibility are explicit, but the relation's admissible proof and late-event finality remain policy-dependent |
| Independence graph | AGREE / PARTIAL | Common-mode categories are improved; graph completeness and predicate-specific sufficiency remain open |
| RC-16 finality | AGREE / PARTIAL | Offline branches are recognized; a claim-bound finality barrier and recovery fencing authority are not defined |
| RC-21 | AGREE / PARTIAL | Claim scope is correctly joined to failure universe; scope provenance and closure-to-ACK lineage still need a decisive oracle |
| RC-17 | AGREE / PARTIAL | Semantic mapping and independent non-influence are required; completeness/common-mode of the independent observer remains open |
| Manifest / atomic join | AGREE / PARTIAL | Registry authority freshness is explicit; revocation ordering, reader visibility and crash recovery remain unclosed |
| Reinstatement / egress | AGREE / PARTIAL | Three closure levels are useful; unregistered/offline egress universe and revalidation enforcement remain NOT TESTABLE |

## 1. V14-P01 — RC-21: an authorized DURABLE profile and an authorized failure inventory can both be valid but belong to different claim scopes

**Counterexample:** A DURABLE claim is issued under profile P for service boundary S1. The failure-domain register F is signed by its authorized owner and current at generation G1, and is complete for S1. Before ACK, a topology migration or policy revision expands the claim's actual represented boundary to S2 (for example, metadata/key custody or recovery control plane becomes part of the represented service), while the producer reuses F/G1 and retains the same human-facing claim identifier. Alternatively, a verifier silently interprets the claim as S2 even though the authorized profile only promises S1. In both cases, the register is authentic and its own inventory complete, but the relationship between claim scope and failure universe is wrong. A producer/consumer closure pair can similarly be individually complete under different membership cuts; a witness that merely packages both snapshot commitments does not prove their causal compatibility.

- **Fixture:** Reuse F/G1 after a profile/topology generation change; mutate an exclusion or service boundary without changing the displayed claim label; expand verifier interpretation from S1 to S2; change producer membership or consumer obligations between their cuts; append a late event or reinstate a producer after one closure is sealed; issue ACK before the compatibility witness is refreshed.
- **Oracle:** immutable claim identity and authorized profile/version; scope and exclusions effective at claim time; authority-at-time for profile and failure register; topology/generation binding; explicit mapping from each in-scope failure domain to the claim; producer and consumer authority/membership cuts; exact trace/loss identity; authorized causal-compatibility evidence; late-event/reinstatement frontier; transaction, attempt and replica-generation identity; receipt→commit→ACK→recovery→read-back lineage.
- **False-positive risk:** A legitimate narrow DURABLE profile must not be rejected merely because it excludes a broader failure class. Nor must producer and consumer snapshots share a wall-clock timestamp. The test is whether the *authorized* scope is stable and both closures demonstrably refer to one compatible trace universe, not whether every conceivable failure is covered.
- **FORMAL:** V0.14 §§7.1–7.2 fixes the conceptual direction. It does not yet define the authoritative mapping/version transition when a profile, topology, or exclusion changes concurrently with claim creation/ACK. A shared claim label, valid failure-register signature, same transaction tuple, or two local closure PASS results cannot establish scope identity and causal compatibility by themselves.
- **SOURCE:** Would inspect claim-profile selection, scope/exclusion propagation, topology-generation binding, failure-register resolution, producer/consumer cut creation, late-event/reinstatement handling, ACK gate and commit/read-back lineage.
- **RUNNER:** Permute profile and topology changes, stale register reuse, producer reinstatement, consumer reconnect, late append, retry and ACK timing. Assert no terminal DURABLE ACK when scope mapping is stale/mismatched or closures cannot be joined by an authorized causal relation.
- **HOST:** Requires independent read-back of actual topology, metadata/key/recovery boundary, replica generation, producer/consumer membership and persisted commit/ACK lineage.
- **NOT TESTABLE:** If no authorized rule binds the exact DURABLE profile, exclusions, topology generation and failure-domain universe at the claim cut, claim coverage is NOT TESTABLE. If closure compatibility or commit-to-read-back lineage is absent, terminal ACK remains non-accepting.

## 2. V14-P02 — RC-16: a signed finality witness can be current and claim-bound while an excluded recovery branch can still create a competing successor

**Counterexample:** Transfer X is witnessed from owner A to B. The issuer is authorized for the declared domain and the witness binds claim scope, operation identity, predecessor/successor and current replica generation. The witness registry and online replica inventory are content-committed. Yet an offline recovery journal or replica is excluded from the issuer's enumerated universe because it was not registered, was in a different recovery domain, or was considered unavailable at the time. That branch contains a validly generated competing successor C, or a delayed correction that changes the predecessor chain. The current witness can therefore be unique in the committed *declared* universe without being globally final. A later reconnect exposes the competing branch after B has been treated as settled.

- **Fixture:** Create W2 on an offline replica/recovery journal; take and commit the online witness snapshot without that branch; settle W1; reconnect and replay W2; vary issuer registry authority, recovery-domain membership, restore generation and correction/reversal ordering; crash between fencing, witness publication and dual-ledger persistence.
- **Oracle:** claim/operation/retry identity; issuer authority-at-time and authorized issuer/recovery universe; snapshot content and page coverage; offline replica and recovery-journal inventory; predecessor/successor ancestry; non-equivocation evidence; recovery generation; explicit finality/fencing condition; owner-interval cardinality; late-branch disposition; correction/reversal lineage; durable read-back from both ledgers.
- **False-positive risk:** A byte-identical physical copy of W1 is not a competing successor. A retry proven idempotent against the same operation and predecessor is not equivocation. Conversely, an unavailable branch cannot be treated as harmless solely because no witness is presently readable.
- **FORMAL:** V0.14 §6 correctly requires complete competing-witness and recovery universes and keeps an unresolved offline branch IN_DOUBT. But “complete universe” and “finality/fencing barrier” still depend on an authorized issuer-universe boundary and policy for unavailable branches. A signed snapshot commitment authenticates the selected inventory; it does not prove the inventory includes every authority-bearing recovery path. The contract must not infer global finality from a snapshot whose own universe completeness is open.
- **SOURCE:** Would inspect issuer and recovery registry authority, replica enrollment/removal, offline restore, journal replay, fencing, transfer idempotency, dual-ledger settlement gate and correction/reversal paths.
- **RUNNER:** Omit a recovery branch from the enumerated inventory, generate W2 while offline, settle W1, then restore the branch. Inject crashes around fencing and both-ledger writes. Verify the transfer remains non-settled until the authorized finality condition is met and that late W2 cannot silently create a second owner.
- **HOST:** Requires actual replica/recovery inventory, journal durability, fencing enforcement, recovery generation and independent read-back of both owner ledgers.
- **NOT TESTABLE:** If the authority defining the competing-branch universe or the finality treatment of unavailable branches is unresolved, global uniqueness and settled ownership are NOT TESTABLE. No consensus/fencing primitive is selected by this review.

## 3. V14-P03 — RC-17: a separately named “independent” observer may share the exact blind spot that excludes a semantic channel

**Counterexample:** The application writer publishes a transform graph and channel universe U. A second measurement service signs an independent coverage report. Both services have different names, endpoints and signing keys, and both bind the same manifest and snapshot. However, both obtain their dependency inventory from the same build/configuration control plane or host-level instrumentation agent. A dynamically loaded native plugin, device/DMA buffer, shared-memory alias, asynchronous prefetch task or cache-reused object is absent from that shared inventory. The measurement service independently signs an incomplete graph. A non-influence proof is then generated from the same graph and used to exclude the hidden path. The evidence is cryptographically distinct but semantically common-mode.

- **Fixture:** Hide a native/plugin load, IPC/mmap/shared-memory alias, device/DMA access, async task, cache/prefetch lineage or dynamic configuration dependency from the shared inventory; vary the graph after the snapshot; inject late work after apparent join; compare two nominally independent observers that share a control-plane or rollback source.
- **Oracle:** authorized channel-universe scope/version; independently justified observer/dependency graph; provenance of graph inputs and instrumentation; mapping from each output-influencing path to a measured channel or independently checkable exclusion; plugin/native/config identity; exact consumed source bytes/generations; task/attempt and cache lineage; async completion; output digest/publication causality; common-mode dependency disclosure.
- **False-positive risk:** Different service names need not imply independent evidence, but common infrastructure does not automatically invalidate every observation. A shared dependency may be acceptable if the predicate-specific policy demonstrates that it cannot suppress the relevant path or falsify the measurement. A sound abstraction may group physical events.
- **FORMAL:** V0.14 §§5 and 8 correctly reject name/key/URL diversity as proof of independence and require semantic mapping plus non-influence evidence independent of the observer's blind spot. The unresolved point is the completeness authority for the dependency/observer graph and the criterion for “independently checkable.” A second signature over a graph derived from the same source is not independent corroboration.
- **SOURCE:** Would inspect channel discovery, transform graph generation, plugin/native loading, IPC/device/memory paths, cache/prefetch, async join, observer input provenance and publication gate.
- **RUNNER:** Inject hidden dependencies and late tasks while varying shared versus independent inventory sources. Assert that a missing semantic mapping or common-mode observer dependency cannot produce ACCEPT; verify validated abstraction groups remain accepted where their coverage proof is sound.
- **HOST:** Requires host/runtime/device observability appropriate to the declared boundary, plus independent source-generation and output read-back. Application self-report alone cannot prove absence of hidden paths.
- **NOT TESTABLE:** If the channel universe or observer graph has no authorized completeness basis, or the non-influence proof shares the same blind spot, semantic coverage is NOT TESTABLE. This review does not prescribe a particular OS, hardware probe or instrumentation stack.

## 4. V14-P04 — Manifest semantic lock / atomic join: a verifier can be fresh at its own read but stale at the authorized join cut, while readers observe different join outcomes

**Counterexample:** Manifest M commits immutable bytes, schema registry content and required-field authority. Verifier V1 checks M using authority/revocation snapshot A1; V2 checks it using A2. Each snapshot was valid when read, but a revocation or schema supersession becomes effective before the authorized join cut. The joiner validates proof digests without checking the verifiers' authority snapshots against that cut. It then writes proof references and a commit marker. One reader sees ACCEPT after the marker but before all references are durable or replicated; a crash occurs. A retry uses the same visible join identity with a partially different proof set, while a lagging reader sees the old state. The manifest content is unchanged, yet authority applicability and externally visible join state diverge.

- **Fixture:** Revoke or narrow schema/required-field authority between verification and join; supersede schema while verifiers use cached registry snapshots; race two joins; crash before/after proof-reference persistence, commit marker and visibility propagation; retry/replay stale proofs; read through lagging replicas; restore join metadata from an earlier generation.
- **Oracle:** immutable manifest content commitment; schema registry content and authority commitment; canonicalization/required-field semantics; each verifier build and authority/revocation snapshot; effective-time/supersession relation at the authorized join cut; expected-universe cut; exact required proof set; join operation identity; linearization/visibility rule; idempotency/replay identity; crash recovery; immutable audit history and reader-consistent read-back.
- **False-positive risk:** Verifiers need not use identical binaries or read at the same wall-clock instant. A migration can be valid if an authorized semantic-equivalence and authority-freshness relation applies at the join cut. The contract should not confuse acceptable version skew with stale authority.
- **FORMAL:** V0.14 §9 correctly binds registry content and verifier authority snapshots, and correctly refuses to invent transaction semantics. Still, “fresh at join” needs an authoritative cut/effective-time rule, and the join's externally visible linearization result must be defined by the responsible authority. A digest match or a commit marker does not prove all required references are durable and consistently visible.
- **SOURCE:** Would inspect registry distribution/cache invalidation, revocation/supersession ordering, verifier proof binding, join operation identity, write ordering, visibility gate, competing join handling, retry/replay and recovery log.
- **RUNNER:** Interleave authority revocation/schema migration with verification and join; inject crashes at every write and visibility boundary; race two joins and replay stale proof sets; read via lagging replicas. Assert no partial or conflicting ACCEPT becomes externally observable.
- **HOST:** Requires actual persistence, replication/read-after-commit semantics, registry distribution and crash-recovery evidence from the deployed join store.
- **NOT TESTABLE:** If the authorized join cut, verifier authority-freshness rule, transaction visibility/linearization or recovery semantics remain undecided, atomic join acceptance is NOT TESTABLE. No transaction primitive or time mechanism is selected here.

## 5. V14-P05 — Reinstatement: a known-egress closure can pass while an offline signed artifact remains actionable after rejoin

**Counterexample:** The registered consumer graph is closed and all known webhooks are revoked. The service labels the result KNOWN-EGRESS-CLOSED. An exported signed artifact or mirror held by an offline consumer was not in the registered graph. On reconnection, the consumer replays the artifact under an old epoch because its validation path accepts a cached trust snapshot or does not check the current authority generation. No known registered edge was missed, but the artifact remains actionable outside that graph. This does not prove that all external copies are retractable; it shows why a registered-subgraph or known-egress result must not be promoted to global reinstatement closure.

- **Fixture:** Export a signed artifact to an unregistered/offline consumer; revoke its issuer or narrow scope while disconnected; reconnect with stale cache; replay artifact after reinstatement; vary mirror/webhook/cache/subscription paths and old-epoch validation.
- **Oracle:** explicit closure level; authorized egress/consumer universe and scope; artifact identity/epoch/issuer authority; revocation/supersession freshness at reconnect; mandatory revalidation behavior; external copy disposition; audit evidence of rejection or reauthorization.
- **False-positive risk:** The contract must not claim that every external copy can be recalled. It may correctly report REGISTERED-SUBGRAPH-CLOSED or KNOWN-EGRESS-CLOSED while GLOBAL-REINSTATEMENT-CLOSED remains unavailable. A consumer may be safely admitted after fresh revalidation.
- **FORMAL:** V0.14 §10's three closure levels are directionally correct. The missing acceptance oracle is the authority and completeness of the external egress universe and the enforceability of freshness/revalidation at every re-entry boundary. An offline copy cannot be declared deleted merely because its registry edge is absent.
- **SOURCE:** Would inspect artifact export/signature, webhook/mirror/cache distribution, consumer registration, revocation propagation and reconnect validation.
- **RUNNER:** Create offline copies and stale trust caches, revoke/supersede authority, reconnect and replay. Assert old artifacts are rejected or explicitly reauthorized; ensure known-egress closure is not mislabeled global closure.
- **HOST:** Requires independent inspection of external delivery/mirror infrastructure and actual reconnect enforcement; not available in this formal review.
- **NOT TESTABLE:** If the external egress/consumer universe or reconnect freshness enforcement is not authorized and complete, global reinstatement closure is NOT TESTABLE. Do not infer global closure from registered-subgraph closure.

## 6. Cross-cutting classification

The V0.14 design's core distinctions should be retained:

1. **Authority record ≠ authority applicability.** Identity, scope, effective interval, revocation and authority-at-time must be checked for the exact claim/cut.
2. **Authorized universe ≠ complete meta-universe.** A signed inventory authenticates the inventory; it does not prove that no authority-bearing shard, issuer, replica or egress path was omitted.
3. **Content commitment ≠ source completeness.** A hash can bind a mixed or incomplete snapshot just as precisely as a complete one.
4. **Co-signed snapshots ≠ causal compatibility.** A witness must be authorized to attest the cross-domain relation, not merely package digests.
5. **Different names/keys ≠ independent evidence.** Shared configuration, rollback, instrumentation or backup dependencies can create common-mode omission.
6. **Claim scope ≠ failure inventory scope by implication.** The authorized profile, exclusions, topology generation and failure register must be joined at the same claim cut.
7. **Current witness ≠ final transfer.** Offline recovery branches require an authorized finality/fencing disposition.
8. **Measurement integrity ≠ semantic coverage.** A trustworthy observer can faithfully report an incomplete abstraction.
9. **Manifest digest ≠ verifier authority freshness.** The interpretation and authority state at the join cut matter.
10. **Commit marker ≠ externally consistent atomic join.** Reader visibility, replication, retry and recovery must be part of the authorized lifecycle.
11. **Registered graph closure ≠ global egress closure.** Offline copies must be revalidated at re-entry; external deletion must not be presumed.

## 7. Minimum acceptance conditions (without choosing open policy)

- **RC-21:** exact authorized claim profile, exclusions and topology generation; authority-bound mapping to failure domains; producer/consumer authority and membership cuts; same-cut or authorized causal-compatibility witness; late-event/reinstatement disposition; receipt→commit→ACK→recovery→read-back lineage.
- **RC-16:** authorized issuer and competing-recovery universe; content-bound snapshot/page coverage; predecessor/successor lineage; offline branch disposition; authorized finality/fencing rule; non-settled state while unresolved.
- **RC-17:** authorized channel abstraction; independently justified dependency/observer graph; semantic mapping for every output-influencing path or independent non-influence proof; exact attempt/source-generation/publication lineage.
- **Manifest:** immutable content and schema-registry commitment; canonicalization/required-field semantics; verifier authority/revocation state applicable at the join cut; migration/supersession lineage; all proofs bound to the same semantic manifest.
- **Atomic join:** authorized operation identity, required-proof set, linearization/visibility rule, reader consistency, retry/replay idempotency, competing-join behavior, crash recovery and immutable audit history.
- **Reinstatement:** closure level explicit; external egress universe authority and scope; offline consumer/artifact revalidation at re-entry; no promotion to global closure while universe completeness is unresolved.
- **All:** missing/unknown/empty, timeout/resource limit, source unavailable, stale/revoked authority, scope mismatch, incomplete meta-universe, page replay/gap, source mutation, incompatible cut, offline branch, observer common-mode, partial join visibility, ambiguous recovery and unvalidated offline consumer remain distinct non-accepting states.

## 8. Evidence boundary and scope compliance

- FORMAL/CONTRACT review only. The five counterexamples are modeled contract-level failure paths, not observed implementation defects.
- No engineering source inspection or source modification.
- No Runner, Host or E3 execution.
- No PR #97/#99, LIHUOAISYS MAIN, PR #185/#186, or other seat branch changed.
- Only this report is added to this seat's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No root, owner, policy, primitive, precedence, time mechanism, finality mechanism, failure model, scope policy, numeric threshold, digest grammar, transaction primitive or normative vector selected.
- No other seat's fourteenth-round report read or cited.

## 9. Final assessment

**V0.14: AGREE DIRECTION / MATERIAL CLOSURE IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.14 has improved the vocabulary and the binding requirements. The remaining acceptance-critical work is to make each binding independently decidable at one authorized claim cut: authority applicability and meta-universe completeness; immutable snapshot content and source completeness; cross-domain witness scope and causal compatibility; claim scope and failure coverage; offline branch finality; semantic coverage and observer independence; verifier authority freshness and join visibility/recovery; external consumer revalidation. Where the governing premise or evidence boundary is still OPEN, the correct result is PARTIAL / NOT TESTABLE / NON-ACCEPTING—not an invented implementation rule.

**End of PARALLAX Repair Contract V0.14 Fourteenth Review 001.**