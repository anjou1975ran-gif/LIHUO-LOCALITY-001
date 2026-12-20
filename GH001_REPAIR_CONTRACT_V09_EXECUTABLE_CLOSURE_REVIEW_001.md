# GH001_REPAIR_CONTRACT_V09_EXECUTABLE_CLOSURE_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Authority:** LIHUOAISYS Issue #161, Comment 7884372355  
**Baseline:** Repair Contract V0.9, Comment 7884369803; V0.8 review, commit 7dc4799aa22a3d119e9525add737b26887fe0dcf  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97 branch  
**Scope:** Canonical chain closure/head proof; authority-at-time and freshness; cross-ledger charge fork/reconciliation; actual consumed-byte coverage; loss producer/consumer closure; source-universe authority; snapshot compatibility; delegation closure; composite decision totality/determinism.

---

## 1. Executive verdict

**Overall: PARTIAL. V0.9 materially improves the contract, but the guarantees remain NOT TESTABLE until the named closure artifacts and executable validators exist.**

V0.9 correctly identifies the central distinction between *local continuity* and *global completeness*. A received sequence of records can be internally continuous while omitting an expected record, branch, producer event, source shard, meter obligation or consumer. Likewise, individually valid signatures and individually fresh-looking snapshots do not prove that the combined chain is authorized and causally compatible.

The strongest improvements are:
- explicit canonical predecessor/head/checkpoint and expected coverage requirements;
- authority-at-time separated from signature validity;
- charge lineage reconciliation across partial writes, restore and late evidence;
- per-read actual consumed-byte proof rather than capture-label or handle proof;
- producer sequence closure in addition to consumer ACK;
- independently authorized source-universe manifests and typed EMPTY/MISSING/UNKNOWN;
- snapshot compatibility and delegation scope closure;
- total, deterministic and monotonic-safe composite decision requirements.

However, V0.9 is still a design draft. Naming these contracts does not demonstrate a canonical-head oracle, independent completeness authority, durable Host behavior, or a total decision function. The exact ordering, authority, durability, source enrollment and policy semantics remain OPEN by design. The review therefore does not select them.

**No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance were performed.** This report provides contract-level adversarial fixtures and minimum executable-oracle criteria only.

## 2. Module disposition

| V0.9 module | Judgment | Remaining executable-oracle requirement |
|---|---|---|
| Cross-cutting canonical chain closure | **PARTIAL** | Independent expected-universe commitment plus checkpoint-to-head enumeration and fork/gap proof. |
| RC-20 lifecycle ordering/head | **PARTIAL** | One canonical head under authorized ordering; prove no omitted record/branch relative to an independently committed log universe. |
| RC-20 authority-at-time | **PARTIAL** | Validate authority at issuance, effective time and verification time without conflating them; bind registry freshness and revocation history. |
| RC-20 reinstatement | **PARTIAL** | Explicit state-transition oracle; no silent revival of an old acceptance or evidence chain. |
| RC-16/21 charge graph | **PARTIAL** | One canonical lineage across ledgers, unique ownership/settlement and expected meter coverage. |
| RC-16/21 late evidence/reconciliation | **PARTIAL** | Distinguish supplement, correction and new charge; enforce correction authority and reopen semantics. |
| Resource quantity type | **AGREE in principle / PARTIAL** | Typed semantic compatibility and permitted aggregation must be mechanically enforced; policy remains OPEN. |
| RC-17 actual read coverage | **PARTIAL** | Attest exact ordered bytes actually consumed, complete ranges, buffer/source generations and output causality. |
| RC-21 producer sequence closure | **PARTIAL** | Need an independent producer-set/cut and bounded late-arrival/finality rule; watermark alone may be only a local assertion. |
| RC-21 consumer membership/ACK | **PARTIAL** | Epoch-specific obligation set, successor responsibility and failure-domain durability/read-back proof. |
| RC-19/20/22 source universe | **PARTIAL** | Source enrollment/removal authority and omission proof independent of the submitting manifest. |
| Snapshot compatibility | **PARTIAL** | A verifiable common cut or explicit causal compatibility relation across all required artifacts. |
| Delegation scope algebra | **PARTIAL** | Typed normalization, attenuation and transitive closure; unknown dimensions must not widen scope. |
| Composite decision table | **PARTIAL** | Totality/determinism must be mechanically checked over a closed input domain; unresolved inputs remain non-accepting. |
| Evidence closure / E3 | **PARTIAL** | Exact subject, operation, chain head, authority-time, snapshot, build/Host and raw evidence binding. |

No module is marked DISAGREE merely because its policy is OPEN. The defect would be an implementation or acceptance claim that silently chooses an unresolved policy or treats an unproved branch as ACCEPT.

## 3. Minimum executable-oracle envelope

Each oracle must consume a frozen and authenticated input manifest and emit a replayable result containing:

1. Exact typed subject, chain identity, artifact/record IDs and schema versions.
2. Independently authorized expected universe: expected records, shards, producers, consumers, meter obligations or read ranges, as applicable.
3. Exact source/checkpoint/head/snapshot IDs, epochs, digests, provenance and freshness evidence.
4. Authority decision for each state-changing claim, including actor, delegation path, scope, effective interval and revocation state.
5. Deterministic ordering, coverage, identity, transition and cross-reference predicates.
6. A single disposition, or an explicit non-accepting UNKNOWN/IN_DOUBT/UNVERIFIABLE result; no implicit default.
7. Failed predicate IDs, missing/unknown members and causal references.
8. Validator build, invocation identity, exact fixture/input bytes and replay command.
9. Evidence class without promotion: FORMAL, SOURCE, RUNNER, HOST and E3 remain distinct.

For every stateful oracle, test safety and recovery: normal execution, each partial-write/crash cut, replay, stale restore, duplicate, late arrival and restart. For every completeness oracle, test both a valid closed universe and an adversarially reduced/unknown universe. A validator that only checks consistency within the submitted subset does not establish completeness.

## 4. Adversarial fixtures and executable oracles

### GH-V09-01 — A locally continuous lifecycle chain omits an expected record or competing branch

**Fixture:** Trusted checkpoint K is followed by records R1 → R2 → R4. The submitted chain is internally linked, but expected record R3 is absent. Variants: two signed children of R2; duplicate sequence with different payloads; offline replica reports an older head; a valid append exists beyond the submitted head; producer submits only one branch; checkpoint/head proof is replayed from an earlier epoch.

**Oracle:** Verify the checkpoint/head authority and exact epoch first. Obtain the expected record universe or authenticated append-log commitment independently of the chain submitter. Verify complete enumeration/coverage from checkpoint to canonical head, predecessor integrity, uniqueness, fork/gap detection, and freshness. A Merkle inclusion proof for supplied records alone is insufficient: require the applicable completeness/range/consistency proof that demonstrates no expected records or branches were omitted. If the log model does not expose an independently verifiable closed head, return NOT TESTABLE/non-accepting.

**False-positive risk:** Treating pairwise predecessor continuity as chain closure; choosing greatest timestamp or last arrival; validating inclusion without proving completeness; accepting a stale replica's valid checkpoint.

**Evidence:** FORMAL for the stated chain invariant; SOURCE for canonical-head and enumeration validator; RUNNER for gap/fork/duplicate/stale-head/omitted-tail fixtures; HOST for actual log/checkpoint durability, replication and freshness; E3 for attested checkpoint-to-head closure and exact accepted chain.

**NOT TESTABLE:** No independent expected-record commitment, no authoritative head/checkpoint source, no ordering/fork semantics, or no freshness/rollback evidence.

### GH-V09-02 — Signature is valid, but signer lacked authority at the transition's effective time

**Fixture:** Signer S has a cryptographically valid key and signs transition T. S's delegation scope excludes the artifact type or transition; alternatively delegation was valid at issuance but expired/revoked before T's effective time; registry snapshot is stale at verification; revocation becomes effective at a boundary equal to T's effective timestamp; parent delegation was revoked while child delegation remains locally signed.

**Oracle:** Evaluate three separate time questions: (a) key/signature validity at issuance, (b) authority/scope/delegation/revocation validity at the transition's effective time, and (c) trust in the evidence/registry snapshot at verification time. Bind the decision to the exact time semantics, registry epoch, revocation data, delegation chain and artifact/transition scope. Do not infer effective-time authority from issuance-time validity or current-time validity. If boundary or historical revocation semantics are OPEN, disposition is non-accepting/NOT TESTABLE rather than a guessed ordering.

**False-positive risk:** Valid signature equated with authorization; current registry state retroactively substituted for historical state; stale registry used to hide revocation; child delegation survives parent revocation without a defined propagation rule.

**Evidence:** FORMAL for temporal authority predicates; SOURCE for signature-plus-scope-plus-time enforcement on all transition paths; RUNNER for expired/revoked/wrong-scope/boundary/stale-snapshot cases; HOST for authoritative clock, registry freshness and revocation distribution; E3 for exact authority-at-time proof and attester scope.

**NOT TESTABLE:** No authoritative historical registry/revocation snapshot, no effective-time semantics, no delegation scope rule or no freshness bound.

### GH-V09-03 — Cross-ledger charge fork appears locally reconciled after stale restore and late meter correction

**Fixture:** Ledger A and B each contain a valid-looking branch for charge C. A transfer partially commits, process crashes, and one ledger restores from a stale backup. A late meter event then arrives with a correction to the earlier interval. Variants: duplicate correction replay, conflicting amount/dimension under same charge ID, missing meter shard, one ledger marks settled while the other marks pending.

**Oracle:** Build the canonical charge graph from independently defined expected obligations and exact lineage identities. Verify each ledger entry's charge/lineage/operation/dimension/evidence references and the single authorized ownership/settlement relation. Replay every crash cut and restore path. A late event must be classified by an authorized rule as supplemental evidence, correction to an existing charge, or a new charge; it must not silently duplicate debit or rewrite history. Conflicting branches remain IN_DOUBT/UNKNOWN until a policy-authorized reconciliation record closes them. Compare expected meter coverage against observed meter evidence; absence is not zero.

**False-positive risk:** Local ledger consistency mistaken for global uniqueness; last-write-wins hides fork; stale restore resurrects ownership; late correction double counts or rewrites a settled charge; totals match despite missing source intervals.

**Evidence:** FORMAL for uniqueness/lineage/reconciliation invariants; SOURCE for identity and state-transition checks; RUNNER for partial commits, every crash cut, retry/replay, stale restore, fork and late correction; HOST for real transaction durability, restore semantics and meter ingestion; E3 for exact ledger/meter snapshot and accepted reconciliation.

**NOT TESTABLE:** No canonical charge uniqueness scope, independent expected meter inventory, correction authority/reopen policy, or Host durability/restore evidence.

### GH-V09-04 — Writer proof omits a read range or attests capture bytes rather than consumed bytes

**Fixture:** Writer reads ranges [0, 64) and [96, 128), silently omitting [64, 96); or overlaps a range and double-consumes bytes. Backing data mutates between chunk reads and is restored (ABA); a reused buffer changes after a digest is computed; an alias or late-bound plugin supplies bytes not included in Preflight; partial read retries consume a different sequence.

**Oracle:** For one exact writer invocation, validate a complete, ordered coverage relation from expected input ranges to actual consumed bytes. Each read receipt binds offset, length, order, source/buffer identity and generation, actual bytes commitment, read interval, and any mutation/alias/retry state. Verify the concatenated consumed-byte commitment against the expected capture semantics and bind it causally to output identity and loaded dependency closure. Any gap, unexplained overlap, unknown range, mid-read mutation, buffer reuse ambiguity or unbound late dependency prevents inherited ACCEPT.

**False-positive risk:** Summing read lengths without checking offsets; trusting handle/generation while contents mutate; pre/post hash misses ABA; writer self-report is treated as independent evidence; output is bound to invocation ID but not consumed bytes.

**Evidence:** FORMAL for range coverage and sequence equivalence; SOURCE for all read paths and proof generation/enforcement; RUNNER for gap/overlap/chunk reorder/ABA/buffer reuse/partial read/late dependency fixtures; HOST for actual memory/file/IPC/buffer and dependency loading behavior; E3 for invocation-to-bytes-to-output attestation.

**NOT TESTABLE:** No trustworthy evidence at the actual read boundary, no complete expected input range definition, no buffer/source generation proof or no output causal binding.

### GH-V09-05 — Loss is cleared although producer closure or consumer obligation closure is unproved

**Fixture:** Producer set P is declared closed at watermark W, but an enrolled producer was omitted or an event arrives late below/around W. Consumer ACKs are complete for the submitted consumer list, but a required consumer was removed from that list immediately before reset. A replacement consumer has not durably accepted responsibility. A durable ACK receipt is lost on restart or read-back shows only received, not processed/durable. Old ACK is replayed into a new epoch.

**Oracle:** Verify producer universe and its authority-defined membership cut; prove each producer's sequence coverage and the terminal/watermark semantics, including bounded late arrival or an explicit finality commitment. Independently verify the epoch-specific consumer membership cut and required ACK level. Removal requires authority-valid successor handoff; it cannot delete prior obligation. ACK must bind exact trace/epoch/marker/consumer-set version, durability domain and recovery read-back. Reset only if producer closure, late-arrival closure, consumer obligations and required durable ACKs all close for the same epoch. Otherwise keep non-accepting.

**False-positive risk:** Watermark asserted by incomplete producer set; consumer ACK evaluated against current rather than epoch-specific membership; receipt confused with durable processing; old ACK reused across epochs; consumer removal erases liability.

**Evidence:** FORMAL for terminal predicate; SOURCE for producer/consumer set, epoch and ACK checks; RUNNER for omitted producer, late arrival, membership change, partial ACK, restart/read-back and cross-epoch replay; HOST for actual durable sink and failure-domain recovery; E3 for exact producer/consumer universe and terminal epoch proof.

**NOT TESTABLE:** No independent producer/consumer membership authority, no late-arrival/finality semantics, no durability definition/read-back or no successor responsibility proof.

### GH-V09-06 — Manifest is complete only relative to its own self-selected universe

**Fixture:** Manifest issuer M signs shards {S1,S2} and declares complete, while authority-enrolled S3 is omitted. Variants: empty shard asserted without an authoritative empty proof; source enrollment/removal races with manifest generation; a shard times out and is coerced to empty; a permission-denied source is omitted; an unknown source class is ignored.

**Oracle:** Validate manifest issuer authority to define the universe, not merely sign the manifest. Compare against independently authenticated source enrollment/removal state and exact epoch/cut. For every expected source, require one typed state: PRESENT with verifiable contents, EMPTY with authorized empty proof, or MISSING/UNKNOWN with non-accepting result. Require explicit omission/coverage proof and cross-shard reference closure. Producer cannot shrink the expected set using the same manifest being verified.

**False-positive risk:** Circular self-attestation; empty/missing/unknown collapsed; race yields a mixed enrollment cut; signatures prove supplied shards but not absent shards.

**Evidence:** FORMAL for universe and typed-state closure; SOURCE for independent manifest verification; RUNNER for omitted shard, forged empty, timeout, permission denial, enrollment race and unknown source fixtures; HOST for registry authority/freshness and actual source inventory; E3 for exact expected-universe commitment and coverage result.

**NOT TESTABLE:** No independent enrollment authority, no authenticated source inventory/cut, no empty proof semantics or no omission proof.

### GH-V09-07 — Individually valid snapshots are causally incompatible

**Fixture:** Root snapshot R2 is combined with delegation snapshot D1 whose parent relationship existed under R1; revocation snapshot V3 is combined with policy P2 and evidence matrix E1. Each artifact has a valid signature and digest, but the set spans incompatible epochs or a revocation/rotation event between cuts. A stale replica rolls back one component while all local signature checks pass.

**Oracle:** Establish either one authorized common snapshot/cut or a verifiable compatibility relation that preserves causal dependencies across root, delegation, revocation, policy, dispatch, source manifest and evidence matrix. Validate monotonic epoch constraints, causal predecessor relations, revocation propagation and anti-rollback. Local validity cannot substitute for cross-artifact compatibility. Unknown compatibility is non-accepting.

**False-positive risk:** Per-file signature validation is mistaken for coherent trust state; version numbers are compared without causal semantics; stale component silently reintroduces revoked authority.

**Evidence:** FORMAL for compatibility relation; SOURCE for cross-artifact epoch/cause checks; RUNNER for mixed epochs, rotation/revocation races, rollback and stale replica fixtures; HOST for registry distribution, consistency and freshness; E3 for exact compatible snapshot manifest and closure.

**NOT TESTABLE:** No common cut or compatibility policy, no causal metadata, no authoritative freshness/rollback evidence.

### GH-V09-08 — Composite decision is order-dependent or becomes safer-looking when evidence is removed

**Fixture:** Same exact inputs are evaluated in different row/cache/consumer order and produce different results. An ACCEPT input is then augmented with a revocation, stale snapshot, missing required shard or contradictory evidence but remains ACCEPT due to optional/default coercion. An unlisted combination (e.g. valid signature + unknown authority time + complete local chain) falls through to a default ACCEPT. Retry or override reuses old evidence after a new epoch.

**Oracle:** Define a closed typed input domain and mechanically enumerate/check table coverage, overlap and unique output. Repeated evaluation of identical canonical inputs must produce identical output independent of row order, cache and consumer. Safety monotonicity check: adding a revocation, conflict, missing/unknown required evidence or staleness cannot convert a non-accepting state to ACCEPT. Unlisted/unknown combinations map to explicit non-accepting disposition. Retry/re-evaluate binds a new exact snapshot and preserves the old result; override requires separately verified authority and immutable audit record.

**False-positive risk:** First-match precedence; missing coerced to optional/empty; stale cache; consumer-specific evaluation; retry erases failure history; policy owner implicitly selected by implementation order.

**Evidence:** FORMAL for totality/determinism/monotonic safety; SOURCE for decision table and all call paths; RUNNER for exhaustive modeled combinations, permutation, cache, missing/unknown, retry and override fixtures; HOST for effective policy/config and enforcement point; E3 for exact final decision and input closure.

**NOT TESTABLE:** No closed input domain, no authorized table/policy, no deterministic canonicalization or no runtime enforcement evidence.

## 5. Required distinctions: local continuity, expected universe and three time axes

The following claims are not interchangeable:

- **Local continuity:** all records supplied by a producer link to one another. This says nothing about omitted records or alternate branches.
- **Expected-universe closure:** the supplied set equals the independently authorized expected set for a specified cut/epoch, with missing/unknown/empty distinguished.
- **Canonical chain closure:** every required record from an authorized checkpoint to one authorized head is accounted for under the ordering/fork model.
- **Authority at issuance:** signature/key evidence was valid when the record was created/signed.
- **Authority at effective time:** the actor's exact type/scope/transition authority and delegation/revocation state were valid when the transition took effect.
- **Authority at verification time:** the verifier trusts the registry/revocation snapshot and can establish its freshness/rollback status now.

A system must not substitute one claim for another. A current signature check cannot prove historical authority; a continuous submitted chain cannot prove expected-universe closure; a valid source manifest cannot prove the manifest issuer was entitled to define the universe.

## 6. Cross-artifact closure joins

Before ACCEPT, a validator should verify at least these joins:

1. **Checkpoint → expected universe → canonical head:** independently authorized source/record inventory, exact cut, complete enumeration, no gap/fork/unknown branch.
2. **Lifecycle transition → authority-at-time:** exact artifact type/scope, actor, delegation path, effective interval, revocation state and registry freshness.
3. **Charge → ledger graph → meter coverage:** canonical charge/lineage, one ownership/settlement relation, expected meter intervals and authorized late-correction path.
4. **Writer invocation → read coverage → consumed bytes → output:** exact read ranges/order/bytes, source/buffer generations, dependency closure and output causality.
5. **Loss marker → producer closure → late-arrival closure → consumer cut → durable ACK:** one exact epoch and terminal predicate.
6. **Source manifest → enrollment authority → typed shard states → graph closure:** no self-defined universe; EMPTY requires proof; MISSING/UNKNOWN blocks completeness.
7. **Root/delegation/revocation/policy/dispatch/evidence → snapshot compatibility:** common authorized cut or explicit verifiable causal compatibility.
8. **Delegation parent → child scope:** canonical typed dimensions, attenuation, interval and revocation propagation; unknown dimensions cannot widen scope.
9. **Decision → all required predicates/evidence:** total deterministic result bound to exact input manifest and validator version.
10. **E3 → claim scope:** exact subject, operation, artifact, chain head, authority-time, snapshot, build, Host, exceptions and raw evidence manifest.

A missing or contradictory join cannot be repaired by display-name equality, timestamp sorting or producer assertion.

## 7. Evidence boundaries

- **FORMAL:** establishes properties of the stated model and assumptions. It does not prove the deployed implementation conforms to the model or that assumptions hold on Host.
- **SOURCE:** can establish inspected code paths and checks; it cannot by itself prove all dynamic paths, loaded bytes, external registries, durable storage or effective Host configuration.
- **RUNNER:** establishes observed behavior for exact runner image, source/dependencies/configuration, fixtures and invocation. A mock proves only the mock boundary.
- **HOST:** required for actual OS/process/IPC/filesystem/buffer/registry/durability/failure-domain/freshness semantics and effective loaded runtime.
- **E3:** acceptance of a precisely scoped claim against a frozen evidence manifest by an authorized attester. It cannot widen tested environment or evidence scope.

In particular:
- An append-only API is not proof of complete enumeration or a canonical head.
- A watermark is not proof that the producer universe is complete or that late arrival is impossible.
- A local ACK write is not proof of failure-domain durability.
- A range list is not proof the listed bytes were the bytes consumed.
- A signed manifest is not proof its source universe is complete.
- Individually signed snapshots are not proof of causal compatibility.
- A total-looking table is not total until its input domain and every combination are mechanically covered.

No evidence class is upgraded by terminology or by combining weaker classes.

## 8. Exact unresolved semantics (remain OPEN)

1. Canonical ordering authority, concurrency/fork resolution and checkpoint/head finality.
2. Independent expected-record/source/producer/consumer universe authorities and enrollment/removal cuts.
3. Historical registry/revocation authority, effective-time boundaries and freshness/rollback semantics.
4. Cross-ledger transfer/settlement linearization, correction/reopen policy and charge owner semantics.
5. Meter coverage commitment and late evidence classification.
6. Resource quantity kind, interval, scope, aggregation and conversion policy.
7. Writer read-boundary attestation mechanism, expected range model, buffer/source generation and dependency closure.
8. Producer sequence finality, bounded/unbounded late arrival and watermark authority.
9. Consumer ACK durability level, failure model, read-back and successor responsibility semantics.
10. Common snapshot/cut or compatibility policy across root, delegation, revocation, policy, dispatch, source manifest and evidence matrix.
11. Delegation scope algebra normalization, wildcard/default/alias/unit semantics, attenuation and transitive delegation authority.
12. Composite decision input domain, precedence/override authority, retry/recovery policy and monotonic safety semantics.
13. Root/key custody, Host enforcement and E3 attester authority.

These are not choices for this seat. Any branch depending on an unresolved item remains NOT TESTABLE/non-accepting.

## 9. Scope compliance

- Read Issue #161 Comment 7884372355 and V0.9 baseline Comment 7884369803.
- Reviewed the V0.9 cross-cutting closure contract and RC-20, RC-16/21, RC-17, RC-19/20/22, delegation and composite decision requirements.
- Produced eight concrete adversarial fixtures with event/state oracles, false-positive risks, evidence classes and NOT TESTABLE conditions.
- Explicitly distinguished local continuity from expected-universe closure and canonical chain closure.
- Explicitly distinguished authority validity at issuance, effective time and verification time.
- Checked UNKNOWN/MISSING/EMPTY, late evidence, fork, stale snapshot and rollback for silent downgrade paths.
- Specified same-exact-input determinism and non-accepting treatment of unresolved combinations.
- Separated FORMAL, SOURCE, RUNNER, HOST and E3 evidence boundaries.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance performed or claimed.
- No LIHUOAISYS MAIN, PR #185/#186, another seat's branch or engineering source modified.
- No merge/deploy/Core/Host integration.
- No owner, root, policy, precedence, primitive, numerical value, digest grammar, scope policy or normative vector selected.
- Existing GH-001 PR #97 remains OPEN / DRAFT / NOT MERGED; this is a review artifact on the same GH-001 branch.

**End of GH-001 Repair Contract V0.9 independent executable-closure review.**