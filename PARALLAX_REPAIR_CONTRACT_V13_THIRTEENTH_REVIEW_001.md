# PARALLAX｜REPAIR CONTRACT V0.13｜THIRTEENTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Baseline:** LIHUOAISYS Issue #161 Comment 7885024480 (Repair Contract V0.13); order Comment 7885027433.  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing PARALLAX PR #96 branch only.  
**Scope:** RC-21, RC-16, RC-17, manifest semantic lock/atomic join lifecycle, as specifically assigned. Review is FORMAL/CONTRACT only; no engineering source inspection or tests, Runner, Host or E3 execution.

## 0. Executive disposition

**V0.13: AGREE DIRECTION / MATERIAL IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.13 correctly promotes several previously implicit assumptions into explicit proof obligations: authority of the universe defining an expected universe, snapshot-bound enumeration, single-cut consistency, non-equivocating transfer witnesses, producer/consumer closure compatibility, measurement-channel coverage and semantic relevance, manifest semantic lock, atomic join lifecycle, and external-consumer reinstatement closure.

The draft also correctly refuses to invent a bootstrap root or transaction primitive. Its strongest improvement is explicit recognition that system-internal evidence cannot manufacture the institutional authority that authorizes its own initial trust basis.

The remaining issue is that naming these proof obligations does not yet provide a decisive acceptance oracle. In particular, the contract needs to distinguish: (i) the authorized governance premise, (ii) evidence that the premise was applied within scope and remains current, and (iii) evidence that the runtime event actually obeyed the premise. Those are related but non-substitutable.

| Module | Disposition | Basis |
|---|---|---|
| RC-21 producer/consumer closure and DURABLE ACK | AGREE / PARTIAL | Same trace/cut and transaction binding are required, but compatibility, failure-universe authority and exact commit/read-back lineage still lack a fully decisive oracle |
| RC-16 global transfer | AGREE / PARTIAL | Equivocation/fork/recovery are recognized, but completeness of the competing-witness universe and authority to resolve/fence conflicts remain open |
| RC-17 measurement | AGREE / PARTIAL | Channel universe and semantic relevance are explicit, but independent coverage and proof of non-influence for unobserved channels remain hard to establish |
| Manifest semantic lock | AGREE / PARTIAL | Schema/canonicalization/required-field semantics are named, but registry authority, verifier pinning and lifecycle race behavior are not fully operationalized |
| Atomic join lifecycle | AGREE / PARTIAL | Lifecycle states are listed, but all-or-nothing semantics, visibility and recovery remain NOT TESTABLE pending an authorized transaction contract |

## 1. V13-P01 — RC-21: individually valid closure proofs and matching transaction labels can still certify no single closed trace

**Counterexample:** Producer closure P is complete for trace T under producer epoch E1 and membership cut C1. Consumer obligation closure C is complete under consumer epoch E2 and cut C2. Both reference the same human-readable trace/loss identity and both carry a compatibility field. Between the cuts, a producer is reinstated, a consumer reconnects with an outstanding obligation, or a late append is accepted on a new writer branch. A DURABLE ACK then references a commit receipt and read-back that match a transaction/attempt/replica-generation tuple, but the tuple binds the storage commit only; it does not prove that P and C close the same authorized trace universe. A second path: failure-set coverage is complete relative to an authorized failure-domain register whose own storage/replica/recovery scope is stale or narrower than the DURABLE claim.

- **Fixture:** Interleave producer membership change, consumer restore/removal, late append, epoch rotation and ACK creation; replay old closure proofs; alter failure-domain membership between failure-set enumeration and commit; restore metadata from a different replica generation; replay an ACK from an earlier attempt.
- **Oracle:** immutable trace/loss identity; producer and consumer authority-at-time; membership and obligation cuts; sequence/partition and late-arrival horizon; explicit causal-compatibility proof; exact transaction, attempt and replica generation; unique commit witness; receipt, ACK, recovery event and read-back causally descended from that commit; authorized failure-domain universe version and its storage/recovery coverage.
- **False-positive risk:** Producer and consumer snapshots need not share a timestamp. A declared causal compatibility relation may prove that different snapshots close the same immutable trace universe. Do not require coincident clocks; require a verifiable relation and no unresolved membership/late-event transition.
- **FORMAL:** V0.13's “same terminal epoch or authorized causal compatibility” is directionally correct but leaves the compatibility relation's proof obligations open. A label or shared trace ID cannot establish compatibility. Failure-universe authority must also bind to the exact storage topology, replica generation and recovery domain asserted by the durability claim.
- **SOURCE:** Would inspect producer/consumer universe construction, epoch transition and reinstatement handling, late-arrival closure, ACK gate, transaction/attempt identity, receipt/read-back lineage and failure-domain registry resolution.
- **RUNNER:** Permute membership changes, late append, consumer reconnect, retries, commit crash points and stale recovery generations. Assert no terminal ACK unless both closure proofs map to one compatible trace cut and all authorized failure-domain evidence binds to the same commit claim.
- **HOST:** Requires independent read-back of the claimed data and metadata generations, actual replica/recovery topology, and authoritative producer/consumer/failure-domain snapshots.
- **NOT TESTABLE:** If the causal-compatibility relation, failure-domain authority scope or commit-to-read-back lineage is unspecified, terminal DURABLE ACK is NOT TESTABLE. A matching transaction tuple alone does not close producer/consumer trace semantics.

## 2. V13-P02 — RC-16: the observed witness set is unique only because a competing recovery branch is absent from the enumerated universe

**Counterexample:** Transfer X from owner A to B has witness W1, and the current witness registry reports W1 as unique. During a partition, a stale or offline replica/recovery branch creates W2 for the same operation and predecessor, with successor C. W2 is not present in the registry snapshot used by the verifier because that snapshot omits an offline replica or recovery journal. After restore, the branch carrying W2 reconnects. If the system's “unique global linearization” proof only establishes uniqueness within the currently enumerated witness universe, W1 can be marked settled before W2 is discovered. A later conflict cannot retroactively make the prior settlement safe unless the contract defines a finality barrier and invalidation/compensation semantics.

- **Fixture:** Partition issuer and replicas; create competing successor on offline replica; enumerate witness registry while one shard is unavailable; exhaust cursor; restore stale replica; replay W2 after W1 settlement; rotate issuer authority; crash between witness publication and both-ledger persistence; issue correction during IN_DOUBT.
- **Oracle:** authorized issuer universe and authority-at-time; replica/recovery-journal universe; snapshot-bound enumeration proof; witness identity and operation/retry lineage; predecessor/successor heads; anti-equivocation evidence; fencing/finality barrier; both ledger generations; recovery generation; owner-interval cardinality; late-branch disposition; correction/reversal lineage.
- **False-positive risk:** A physically duplicated copy of W1 is not equivocation. An idempotent retry is not a competing successor. The contract should reject conflicting histories and unproven finality, not require one physical witness copy.
- **FORMAL:** “Unique among enumerated witnesses” is not global uniqueness unless the competing-witness universe is itself authorized, complete and closed at the relevant cut. A witness can be non-equivocating within a snapshot and still be contradicted by a branch excluded from that snapshot. Until a defined finality/fencing condition closes the branch universe, state must remain IN_DOUBT and non-settled.
- **SOURCE:** Would inspect witness issuer authority, registry and replica enumeration, offline-replica recovery, anti-equivocation/fencing, operation idempotency, dual-ledger commit and settlement gate.
- **RUNNER:** Omit one shard/replica, issue W2 while disconnected, settle W1, restore and replay W2; permute crash/retry/restore around each persistence boundary. Oracle must prevent settled double-owner and expose the exact finality point.
- **HOST:** Requires real replica/recovery inventory, issuer authority, journal persistence, fencing behavior and downstream owner read-back.
- **NOT TESTABLE:** If competing-witness universe completeness, finality barrier or recovery fencing authority is unresolved, global uniqueness and settled ownership are NOT TESTABLE. “Only one witness found” is not an absence proof.

## 3. V13-P03 — RC-17: an independently authorized channel universe can still be incomplete at the semantic boundary

**Counterexample:** The measurement channel universe U is authorized by a governance register and enumerated at snapshot S. The writer and measurement agent both report all channels in U. However, a transform dynamically loads a plugin, accesses a shared-memory region, receives a device/DMA buffer, or consumes an asynchronously prefetched object through a channel that is semantically downstream of a registered channel but not represented as a separate member in U. The channel inventory is authentic and internally complete relative to its declared abstraction, yet the abstraction does not capture every path capable of influencing output O. A second variant: an unobserved channel is excluded as “non-influencing” based on the transform graph produced by the same writer/measurement instrumentation that omits the channel.

- **Fixture:** Native/plugin direct memory access; mmap/shared memory/IPC; device/DMA path; dynamic plugin/config resolution; async task after apparent join; cache/prefetch from prior attempt; alias/buffer reuse; transform graph changes after channel-universe snapshot; publish while an unobserved dependency remains in flight.
- **Oracle:** authorized channel-universe scope and version; independently measured runtime boundary; channel-to-semantic-dependency mapping; exact consumed bytes/source generations; plugin/native/configuration identity; task/attempt identity; async completion; cache/prefetch lineage; justified exclusion proof for each unobserved path; output digest and publication causality.
- **False-positive risk:** Not every physical event must be a distinct channel. A sound abstraction may group events if it proves that all grouped events are observed and their output influence is represented. The contract should accept validated abstraction, not mandate a particular OS or hardware instrumentation.
- **FORMAL:** Authorization of U proves who may define the channel universe, not that the chosen abstraction is complete or semantically adequate. Measurement coverage needs an independent argument that every output-influencing path maps into U or is excluded by a sound, independently checkable non-influence proof. Integrity of measurements and authority of the measurement producer do not establish this semantic coverage.
- **SOURCE:** Would inspect runtime boundary, plugin/native loading, IPC/mmap/device access, cache/prefetch/alias lineage, transform dependency graph, async join and publication gate.
- **RUNNER:** Inject hidden-path reads, dynamic dependencies, late tasks and stale cache; compare application measurement against an independent host trace where available. Verify unobserved/unmapped paths cannot produce ACCEPT.
- **HOST:** Requires host/runtime/device observability appropriate to the claimed boundary and read-back of output plus source generations. Application-level self-report is insufficient to prove absence of hidden paths.
- **NOT TESTABLE:** If the authorized channel universe has no independently checkable semantic mapping to all output-influencing paths, or exclusion proofs share the observer's blind spot, actual-consumption completeness is NOT TESTABLE.

## 4. V13-P04 — Manifest semantic lock and atomic join: the lock can be consistent while a verifier uses stale authority, and a join can be visible before it is final

**Counterexample:** Manifest M pins schema S, canonicalization C, required-field authority R and universe cut U. Two predicate verifiers validate M. Before join, S is superseded or R revoked; one verifier has the current registry while another uses a cached pre-revocation snapshot. A joiner accepts the two proofs because both reference M's digest, but does not bind each verifier's authority snapshot and revocation state to the same authorized join cut. Separately, an atomic join writes a commit marker and exposes ACCEPT to one reader before all predicate references are durable; a crash occurs, retry creates a second join operation or replays stale proof material, and another reader sees a different outcome. “All-or-nothing” as a design phrase does not define visibility, linearization or recovery behavior.

- **Fixture:** Schema/canonicalizer substitution; required-field authority revoked between verification and join; stale verifier registry cache; manifest supersession concurrent with join; two competing joins; crash after partial proof-reference write but before commit marker; crash after marker but before visibility propagation; replay retry with stale proof; read from lagging replica.
- **Oracle:** exact manifest bytes/digest; schema/canonicalization and required-field authority versions; universe cut; verifier build and authority/revocation snapshot; proof-to-manifest references; join operation identity; all-required-proof set; linearization point; commit visibility rule; idempotency/replay identity; crash recovery; supersession/revocation ordering; immutable audit history.
- **False-positive risk:** Verifiers need not run identical software or at the same wall-clock instant. A valid migration or causal freshness relation can permit different versions. The oracle must establish semantic equivalence and authority validity at the authorized join cut, not impose identical timestamps or binaries.
- **FORMAL:** Semantic lock must bind not only manifest bytes but the authority state under which each proof was interpreted. Atomic join needs an explicit state machine with a single externally observable linearization result and crash/retry semantics. Until the transaction primitive and policy are authorized, keep the lifecycle contract abstract and the acceptance status NOT TESTABLE; do not invent a primitive.
- **SOURCE:** Would inspect schema registry pinning, verifier cache invalidation, revocation/supersession checks, join operation identity, partial-write handling, visibility gate, retry idempotency and recovery/audit log.
- **RUNNER:** Interleave revocation/supersession with verification and join; crash at every write/visibility boundary; race two joins; replay stale proof sets; read through lagging replicas. Assert no partial or conflicting ACCEPT is externally visible.
- **HOST:** Requires persistence/read-after-commit and recovery evidence from the actual join store and verifier registry distribution path.
- **NOT TESTABLE:** If join linearization/visibility/recovery semantics or verifier authority-at-join rule is unresolved, atomic join acceptance is NOT TESTABLE. Digest equality and a nominal all-or-nothing requirement are insufficient.

## 5. V13-P05 — RC-21 failure-universe authority: authorized inventory does not automatically mean the durability claim's failure model is complete

**Counterexample:** The failure-domain register is signed by an authorized owner and includes storage nodes, replicas and recovery domains. The DURABLE claim, however, implicitly covers a broader service boundary that includes metadata control plane, key/custody service or an independent region. The inventory is authentic and complete for its declared storage subsystem but incomplete for the actual claim scope. Conversely, a verifier expands the failure universe beyond the authorized claim and rejects a legitimately narrower durability statement. Without a binding between claim scope and the exact failure-universe authority/version, “authorized universe” is underdetermined.

- **Fixture:** Change claim scope while reusing an older failure register; remove a metadata/key dependency; rotate region or recovery domain; reuse failure proof under a new replica generation; compare narrower authorized durability profile with broader verifier assumptions.
- **Oracle:** claim's authorized durability scope and exclusions; failure-domain owner and authority-at-time; topology/universe version; mapping from claim scope to required domains; replica/recovery generation; per-domain evidence; supersession/revocation; ACK transaction binding.
- **False-positive risk:** The contract must not assume every DURABLE claim promises survival of every conceivable failure. A clearly authorized and disclosed narrower profile may be acceptable. The issue is mismatch or self-defined scope, not failure to meet an invented universal standard.
- **FORMAL:** Failure-universe authority and claim-scope authority must be joined explicitly. The inventory is sufficient only for the failure model the claim actually asserts. A valid signature on a subsystem inventory does not establish that the subsystem is the whole claim domain.
- **SOURCE:** Would inspect durability profile selection, failure-domain registry, topology binding, scope/exclusion handling and ACK policy.
- **RUNNER:** Reuse inventory across changed claim scopes and topology generations; omit a dependency within scope; add an out-of-scope failure domain. Assert correct distinction between authorized narrow claim and unsupported broad claim.
- **HOST:** Requires actual topology and recovery-domain inventory plus evidence that the declared profile maps to deployed storage.
- **NOT TESTABLE:** If no authorized rule maps each DURABLE claim to its failure-domain universe and exclusions, durability coverage is NOT TESTABLE.

## 6. Cross-cutting assessment

V0.13 should retain the following non-substitution rules:

1. **Governance bootstrap premise ≠ system-internal proof.** A system may verify that an authorized premise was applied, scoped, versioned and not rolled back; it cannot derive the legitimacy of its own initial authority solely from records signed under that authority.
2. **Universe authorization ≠ universe completeness.** Authorization answers who may define the set; completeness answers whether the set covers the relevant domain at the relevant cut.
3. **Snapshot-bound enumeration ≠ single-cut consistency.** Every page can belong to one snapshot while different source snapshots still fail to describe one causally consistent global state.
4. **Global witness found ≠ competing-witness absence.** Uniqueness requires an authorized and complete branch/replica/recovery universe plus a finality/fencing rule.
5. **Measurement integrity ≠ semantic coverage.** A valid signature over measurements does not prove all output-influencing channels were observed.
6. **Manifest digest equality ≠ semantic interpretation equality.** Schema, canonicalization, required fields, authority freshness and migration semantics must be bound.
7. **Atomicity requirement ≠ executable transaction oracle.** Partial commit, visibility, retry, replay and recovery need authorized semantics before implementation-level acceptance.
8. **Local closure PASS ≠ global terminality.** Producer/consumer cuts, failure universe and transaction/read-back must all refer to one compatible claim.

## 7. Minimum acceptance conditions

- **RC-21:** exact trace/loss identity; producer and consumer universes/cuts; authorized causal-compatibility proof where cuts differ; late-event and reinstatement closure; exact transaction/attempt/replica-generation binding; unique commit lineage from receipt through ACK/recovery/read-back; failure universe explicitly mapped to authorized durability claim scope.
- **RC-16:** complete authorized competing-witness/replica/recovery universe; issuer authority-at-time; predecessor/successor lineage; non-equivocation evidence; fencing/finality barrier; one owner interval; IN_DOUBT remains non-settled until conflict universe closes.
- **RC-17:** authorized channel universe plus independently checkable semantic coverage mapping; all output-influencing paths observed or excluded by sound evidence; instrumentation common-mode risk treated; exact attempt-to-publication causality.
- **Manifest:** immutable bytes; pinned schema/canonicalization/required-field semantics; authority and revocation snapshot; expected-universe cut; explicit migration/supersession; every predicate proof bound to the same semantic manifest.
- **Atomic join:** authorized transaction semantics; unique join identity; complete required-proof set; single linearization/visibility rule; retry/replay idempotency; crash recovery; supersession/revocation ordering; immutable audit record.
- **All:** missing/unknown/empty, partial page, timeout/resource limit, stale/revoked authority, source mutation, omitted shard, unobservable path, competing witness, incompatible cut and unresolved join remain distinct non-accepting states. No silent downgrade.

## 8. Evidence boundary and scope compliance

- FORMAL/CONTRACT review only. The five counterexamples are modeled contract-level failure paths, not observed implementation defects.
- No engineering source inspection or source modification.
- No Runner, Host or E3 execution.
- No PR #97/#99, LIHUOAISYS MAIN, PR #185/#186, or other seat branch changed.
- Only this report is added to this seat's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No root, owner, policy, primitive, numeric value, precedence, time mechanism, failure model, digest grammar, transaction primitive or normative vector selected.
- No other seat's thirteenth-round report read or cited.

## 9. Final assessment

**V0.13: AGREE DIRECTION / MATERIAL IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.13 is stronger because it makes the universe authority, snapshot cut, measurement boundary, witness conflict and manifest lifecycle explicit. The decisive remaining question is not whether the contract names each universe and proof, but whether the authority, scope, completeness, freshness and semantic relation of each one can be independently established at the exact acceptance cut. RC-21 cannot terminally acknowledge incompatible traces; RC-16 cannot settle while a competing branch is outside the witness universe; RC-17 cannot claim semantic coverage from an observer that shares the blind spot; and a manifest digest cannot make stale verifier authority or a partially visible join safe.

**End of PARALLAX Repair Contract V0.13 Thirteenth Review 001.**