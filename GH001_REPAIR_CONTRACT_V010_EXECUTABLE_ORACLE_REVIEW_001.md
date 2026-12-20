# GH001_REPAIR_CONTRACT_V010_EXECUTABLE_ORACLE_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Authority:** LIHUOAISYS Issue #161, Comment 7884563442  
**Baseline:** Repair Contract V0.10, Comment 7884560895; V0.9 review, Commit `c55baa5324688fd02d41408c9429f007927119b5`  
**法位：** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97 branch  
**Scope:** Recursive authority/bootstrap; writer universe/global ordering; authority-at-time/reinstatement; charge ownership interval/late correction; read-to-output closure; producer finality/provisional ACK; compatibility artifact trust; decision input-domain authority; five closure dimensions and end-to-end ACCEPT evidence closure.

---

## 1. Executive verdict

**Overall: PARTIAL. V0.10 closes several conceptual gaps identified in V0.9, but it does not yet define enough independently verifiable evidence to make its ACCEPT predicate executable.**

V0.10's most important advance is that it no longer treats an independently signed manifest, compatibility artifact, ordering register or decision-domain register as self-authenticating. These artifacts are brought into the trust graph and must themselves have authority, scope, time, revocation, freshness, universe and evidence closure. It also makes ACK level explicit, models charge ownership over intervals, and connects read claims to actual consumption and output causality.

The remaining difficulty is not merely adding more fields. It is proving that the verifier's starting assumptions are not circular and that all required evidence refers to one coherent subject, operation and epoch. In particular:

- A recursive authority graph is not closed merely because traversal terminates. Its bootstrap anchor must be independently established, and the graph must not manufacture its own trust root.
- A writer universe and a canonical head require an authorized membership cut and ordering/fork semantics. A locally continuous branch remains insufficient.
- An ownership state machine needs a single linearization/commit proof, not just a list of transfer states.
- A read-to-output graph needs evidence at the actual consumption boundary; a read log, buffer digest or preflight result alone cannot prove what the writer consumed.
- A provisional ACK is not terminal. Producer finality, consumer obligation closure and durability must be proven for the same epoch and marker.
- Compatibility artifacts and decision-domain registries are themselves trust-graph nodes, so their own expected universes and authority chains cannot be omitted.
- Five closure dimensions are useful only if they are separately evaluated and joined by exact evidence references. A summary boolean or inherited ACCEPT would reintroduce layer substitution.

**No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance were performed.** This is a contract-level review with proposed executable oracles and evidence boundaries, not a claim that a deployed defect was reproduced.

## 2. V0.10 module disposition

| V0.10 module | Judgment | Minimum missing proof / concern |
|---|---|---|
| Recursive Authority Closure | **PARTIAL** | Bootstrap anchor provenance/custody, independent trust establishment, cycle/unknown-parent handling and termination evidence. |
| Writer/issuer universe | **PARTIAL** | Authorized membership cut, enrollment/removal history and completeness independent of the writer being checked. |
| Global ordering / fork / canonical head | **PARTIAL** | Authorized ordering domain, concurrent append/fork disposition, checkpoint-to-head completeness and stale/late append handling. |
| Authority-at-time | **PARTIAL** | Historical authority and revocation evidence plus unambiguous interval-boundary and time-source semantics. |
| Reinstatement / revalidation | **PARTIAL** | New identity/epoch or explicit continuity rule; dependency invalidation and downstream revalidation proof. |
| Charge ownership interval / transfer | **PARTIAL** | Unique linearization/commit point and crash/restore recovery proof; no ownerless or double-owner interval. |
| Late meter supplement/correction/reopen/reversal | **PARTIAL** | Operation-specific authority, exact prior lineage, effective interval and immutable correction/reversal chain. |
| Read-to-output semantic closure | **PARTIAL** | Trusted actual-consumption boundary and complete transform/dependency path through output causality. |
| Provisional ACK / producer finality | **PARTIAL** | Independent producer universe/finality proof, epoch-specific consumer cut and durability/read-back tied to failure model. |
| Compatibility artifact trust | **PARTIAL** | Recursive issuer/scope/time/revocation/source-universe closure; no compatibility self-authorization. |
| Decision input-domain authority | **PARTIAL** | Authenticated closed schema/domain version, evolution/supersession and unknown critical field/enum behavior. |
| Determinism / monotonic safety / cache | **PARTIAL** | Canonical exact input manifest, evidence-order-independent evaluation, cache invalidation and immutable re-evaluation lineage. |
| Five Closure Dimensions | **AGREE in principle / PARTIAL** | Independent predicates, typed evidence and explicit non-implication; no layer inferred from another. |
| ACCEPT Evidence Closure Manifest | **PARTIAL** | Complete cross-artifact joins and verifier/attester scope; a manifest listing references is not proof those references close. |

No module is marked DISAGREE merely because a policy remains OPEN. The concern is that implementations or acceptance reports may silently choose an unresolved policy, or promote a local proof into a stronger closure claim.

## 3. Minimum executable-oracle envelope

Every oracle below should consume a frozen input manifest and produce a replayable result containing:

1. Exact typed subject, operation, artifact identity, schema/version and epoch.
2. Independently authorized expected universe and the authority/cut defining it.
3. Exact chain/checkpoint/head/snapshot/marker/registry identifiers and content commitments.
4. Authority path for every state-changing or universe-defining claim, including grantor, grantee, scope, effective interval and revocation evidence.
5. Deterministic ordering, membership, coverage, transition, identity and causal-join predicates.
6. Explicit disposition: ACCEPT only when every required predicate closes; otherwise a named non-accepting state such as UNKNOWN, MISSING, IN_DOUBT, STALE, REVOKED or UNVERIFIABLE. Do not collapse these states.
7. Failed predicate identifiers, omitted/unknown members, competing branches and causal references.
8. Exact validator build, invocation, fixture bytes, input manifest and replay instructions.
9. Evidence class and environment scope: FORMAL, SOURCE, RUNNER, HOST and E3 remain distinct.

A passing oracle must be tested against both a valid closed universe and an adversarially reduced or ambiguous universe. For stateful operations, test every relevant partial-write/crash cut, restore, duplicate, retry, replay, late arrival and restart. A test that checks only consistency inside the submitted subset does not establish completeness.

## 4. Adversarial fixtures and executable oracles

### GH-V10-01 — Recursive authority traversal terminates on an attacker-created self-authorized root

**Fixture:** Authority A defines the expected source/writer universe and presents credential A→A as its own root. Variants: A→B→A cycle; missing parent silently treated as root; unknown issuer type coerced to root; bootstrap credential is signed by a key whose custody/authorization is asserted only by the same registry; a valid root artifact is replayed from an obsolete epoch.

**Oracle:** Build the authority graph from typed issuer/subject edges. Verify the bootstrap anchor through a separately provisioned trust input whose provenance, scope, epoch and custody evidence are outside the graph being evaluated. Traverse every authority edge and validate grantor authority for the exact authority type/domain/scope and effective interval. Detect cycles, missing/unknown parents, unsupported schema, revoked ancestors and stale/rolled-back registry snapshots. Termination of traversal is necessary but not sufficient: ACCEPT requires the independently trusted bootstrap premise and closure of every required edge. Unknown root or absent parent is non-accepting, never an implicit root.

**False-positive risk:** A visited-set/cycle check passes because the traversal stops, while the first node was self-authorized; missing parent is treated as a root; a stale but correctly signed root is accepted.

**Evidence:** FORMAL for graph closure and bootstrap assumptions; SOURCE for every trust decision path and root fallback; RUNNER for self-loop, multi-node cycle, missing parent, unknown root, revoked ancestor and stale epoch; HOST for actual root/key provisioning, custody, registry freshness and rollback behavior; E3 for exact bootstrap evidence and complete authority graph.

**NOT TESTABLE:** No independently verifiable bootstrap provenance/custody, no historical authority snapshot, or no defined behavior for missing/unknown parent.

### GH-V10-02 — Two partitioned writers each produce a valid local chain and conflicting canonical heads

**Fixture:** Writer W1 and W2 are both locally enrolled and produce locally continuous records while partitioned. Each branch claims the same ordering epoch and checkpoint, then each submits a different head. Variants: writer enrollment/removal races with the partition; late append arrives after a checkpoint; stale replica replays an old membership cut; one writer's records are omitted from the submitted manifest; same sequence number has different payloads.

**Oracle:** Verify writer membership against an independently authorized epoch-effective universe. Verify the ordering domain, checkpoint and fork/merge resolution authority. Prove complete enumeration from the checkpoint to the selected head relative to the expected writer/record universe, including late append and replica freshness. The oracle must detect competing heads and missing writer contributions; it must not choose by timestamp, arrival order, maximum sequence or local implementation order unless a separately authorized policy explicitly defines that behavior. If the global ordering/fork rule is OPEN, disposition remains IN_DOUBT/non-accepting.

**False-positive risk:** Both local chains pass and one is selected by arrival order; a membership race silently excludes W2; inclusion proofs for supplied records are mistaken for proof that no competing records exist.

**Evidence:** FORMAL for ordering/fork model; SOURCE for membership and head enforcement; RUNNER for partition, concurrent append, membership race, late append, omitted writer and stale replica; HOST for actual replication/checkpoint consistency and rollback; E3 for exact writer universe, ordering epoch and canonical head proof.

**NOT TESTABLE:** No independent writer enrollment/removal authority, no ordering/fork resolver, or no completeness/finality proof.

### GH-V10-03 — Reinstatement reactivates a revoked acceptance after dependencies have changed

**Fixture:** Artifact X is accepted under root/policy/evidence epoch E1. X is revoked. Root or delegation changes to E2, and the evidence matrix or source universe changes. A REINSTATE record references X but carries no new identity or dependency revalidation. Variants: old acceptance cache survives; reinstatement is effective before its issuance; parent delegation was revoked; revalidation covers only one downstream consumer.

**Oracle:** Verify the reinstatement actor's exact authority and effective interval. Determine the identity/epoch semantics from an authorized policy; do not invent them. Compare every dependency referenced by the prior ACCEPT against current authorized root, delegation, revocation, policy, source universe, compatibility and evidence snapshots. Require explicit revalidation for each affected downstream claim, or a separately authorized proof that the dependency is unchanged and remains valid. Preserve the old revoked decision and lineage. If identity continuity, invalidation scope or revalidation policy is unresolved, return NOT TESTABLE/non-accepting.

**False-positive risk:** REINSTATE label alone revives old ACCEPT; cache returns pre-revocation result; new root/policy is applied to an old evidence bundle without revalidation.

**Evidence:** FORMAL for state transitions and dependency invalidation; SOURCE for all acceptance/cache/reinstatement paths; RUNNER for changed root, revoked parent, changed evidence, partial revalidation and stale cache; HOST for registry/cache invalidation and authoritative state; E3 for exact new decision, dependency manifest and attester scope.

**NOT TESTABLE:** No authorized reinstatement semantics, no complete dependency graph, or no enforceable cache/revalidation evidence.

### GH-V10-04 — Cross-ledger transfer has a hidden ownerless or double-owner interval after crash/restore

**Fixture:** Owner A prepares a transfer to B. A releases locally, B accepts locally, but a crash occurs before a shared commit proof is durable. A restores from a stale snapshot and believes it still owns the charge; B retries and believes it owns the charge. Variants: abort races with commit; duplicate accept; replica split; recovery replays prepare but omits release; transfer is retried under a new operation ID.

**Oracle:** For one exact charge identity and transfer operation, validate the authorized transition path and a unique linearization/commit proof. Reconstruct ownership over the relevant interval from durable, causally linked records, not latest local state. Verify the state machine across prepare/release/accept/commit/abort/recovery and all crash/restore cuts. At every effective interval, either exactly one owner is proven or the charge is explicitly non-accepting/IN_DOUBT during a permitted transition gap; never infer a winner from timestamp or replica preference. Retry/replay must be idempotent against the same canonical operation identity.

**False-positive risk:** Each ledger is locally consistent but both claim ownership; a stale restore resurrects A; B's local accept is mistaken for global commit; a retry creates a second transfer.

**Evidence:** FORMAL for ownership cardinality and transition invariants; SOURCE for identity/state checks and recovery paths; RUNNER for each crash cut, stale restore, abort/commit race, duplicate/replay and split replica; HOST for actual transaction durability, restore and replication guarantees; E3 for exact charge/operation/epoch and commit evidence.

**NOT TESTABLE:** No authorized linearization/commit semantics, no durable shared proof or no recoverable ownership history.

### GH-V10-05 — Late meter correction is signed but unauthorized to reopen a settled charge

**Fixture:** Charge C is settled. A late meter event carries a valid signature but the signer has supplement-only scope, not correction/reopen authority. Variants: correction interval overlaps a prior correction; reversal deletes or replaces the original entry; correction arrives after authority revocation; one ledger applies the correction and another does not; missing meter interval is interpreted as zero.

**Oracle:** Classify the operation as supplement, correction, reopen or reversal under an authorized operation schema. Verify authority-at-issuance/effective/verification time for that exact operation and charge scope. Bind the new evidence to the exact meter interval, prior charge entry, correction/reopen reason, lineage and resulting ledger event. Preserve prior entries immutably. Enforce idempotency and cross-ledger reconciliation. Missing expected meter coverage remains MISSING/UNKNOWN, not zero. A valid signature without the required operation scope is REJECT/non-accepting.

**False-positive risk:** Signature validity treated as correction authority; correction silently overwrites settled history; overlapping correction double counts; absent interval defaults to zero.

**Evidence:** FORMAL for operation-specific authority and lineage; SOURCE for correction/reopen enforcement; RUNNER for wrong scope, revoked authority, overlap, duplicate, reversal and missing interval; HOST for meter ingestion and ledger durability; E3 for exact correction decision and original-to-corrected lineage.

**NOT TESTABLE:** No operation-specific authority model, no meter coverage universe, or no correction/reopen/reversal semantics.

### GH-V10-06 — Read log and buffer digest pass, but writer output depends on unobserved transformed or late-bound bytes

**Fixture:** Preflight records a file read and digest. Writer then consumes data from a cache/prefetch path, a reused buffer after mutation, a transform/native routine, or a late-bound plugin dependency not represented in the read log. Variants: partial retry consumes a different chunk order; alias maps to another source generation; transform is nondeterministic; output is bound to invocation ID but not the actual consumed-byte commitment.

**Oracle:** Trace the exact invocation from capture and ordered read ranges through source/buffer generation, cache/prefetch, alias resolution, transformations, native/plugin/dynamic dependencies, actual consumption and output identity. Require evidence at the actual consumption boundary, not merely a preflight read or pre-consumption buffer hash. Bind every consumed byte sequence and transform/dependency version to the output causal lineage. Compare the observed path against an independently authorized expected dependency/input universe. Any unobserved source, generation ambiguity, mutation window, missing transform or unbound dependency blocks inherited ACCEPT.

**False-positive risk:** Digest of bytes read is assumed to equal bytes consumed; prefetch/cache bypasses observed read path; buffer changes after hashing; plugin/native path omitted; output invocation ID masks different consumed data.

**Evidence:** FORMAL for path/coverage and causal-binding invariants; SOURCE for all read, transform, native, plugin and output paths; RUNNER for cache/prefetch, alias, mutation, transform, plugin, partial retry and dependency omission; HOST for actual memory/buffer/IPC/filesystem/native loading and enforcement; E3 for exact invocation-to-consumption-to-output evidence.

**NOT TESTABLE:** No trusted actual-consumption boundary, no expected dependency universe, or no output causal proof.

### GH-V10-07 — Provisional ACK is replayed as terminal after producer membership or marker changes

**Fixture:** Consumer ACKs marker M under epoch E while producer set P is incomplete. Later a producer is enrolled or discovered, a late event arrives, or M is superseded by M2. The old ACK is replayed after restart and used to clear loss. Variants: ACK says DURABLE but read-back only proves local receipt; consumer membership changes; successor responsibility is missing; ACK from E is reused in E+1.

**Oracle:** Bind each ACK to exact subject, operation, epoch, marker version, consumer identity, consumer membership cut and stated level (RECEIVED/PROVISIONAL, PROCESSED or DURABLE). Independently prove producer universe closure, sequence coverage and finality/late-arrival rule for the same cut. Independently prove epoch-specific consumer obligations and successor handoff. For DURABLE, verify the specified failure model and durability domain through restart/recovery read-back. When producer membership, watermark, marker or consumer cut changes, recompute terminality; old ACK remains historical evidence at its original level, not an automatically upgraded terminal ACK. Reset/clear only when the full terminal predicate closes for one exact epoch/marker.

**False-positive risk:** ACK completeness is evaluated against a shrunken current consumer list; watermark from incomplete producer set is treated final; local write is called durable; old marker ACK is reused after supersession.

**Evidence:** FORMAL for terminal predicate and ACK level semantics; SOURCE for epoch/marker/membership binding and reset gate; RUNNER for late producer, late event, marker supersede, consumer change, cross-epoch replay and restart/read-back; HOST for actual durable sink and failure-domain recovery; E3 for exact producer/consumer cuts and terminal epoch evidence.

**NOT TESTABLE:** No independent producer/consumer membership authority, no finality rule, no durability/read-back definition or no marker/epoch binding.

### GH-V10-08 — Compatibility artifact and decision-domain registry recursively authorize themselves

**Fixture:** Compatibility artifact K asserts snapshots S1 and S2 are compatible, but K's issuer authority is granted by a registry whose source universe is defined by K. Or a decision-domain schema declares unknown enum values invalid, but the schema registry is stale/revoked or omits a required field introduced in a newer epoch. Variants: K is signed but out of scope; K's parent is missing; schema cache serves an older domain; unknown critical field is silently ignored; evidence arrival order changes whether the schema is applied.

**Oracle:** Treat compatibility and domain-register artifacts as ordinary trust-graph nodes. Validate issuer/bootstrap, authority scope, effective interval, revocation, source universe, snapshot freshness and their own chain/evidence closure independently of their claims. Bind compatibility to exact snapshots and a verifiable common cut or authorized causal relation. Bind decision evaluation to an authenticated, closed, versioned input domain; reject unsupported schema, unknown critical field/enum and missing required field without default/EMPTY/zero coercion. Canonicalize exact input manifest and verify deterministic evaluation under permutations of field order and evidence arrival. Cache invalidation and re-evaluation must bind a new exact domain/snapshot and preserve prior decisions.

**False-positive risk:** Artifact signature treated as self-authentication; circular source universe; stale schema cache accepts old domain; unknown enum defaults; validation order hides late revocation.

**Evidence:** FORMAL for recursive trust and domain totality; SOURCE for artifact, schema and cache enforcement; RUNNER for self-authorized compatibility, missing parent, stale/revoked issuer, unknown schema/enum/field, cache and arrival-order permutations; HOST for registry distribution, cache invalidation and effective runtime configuration; E3 for exact compatibility/domain artifacts and full trust closure.

**NOT TESTABLE:** No independently trusted issuer/bootstrap, no authenticated closed schema/domain register, or no cache freshness/rollback evidence.

## 5. Five Closure Dimensions — independent predicates and end-to-end join

V0.10's five dimensions are **AGREE in principle**. Their separation is necessary, but the labels alone do not create a proof. Each dimension must have a distinct predicate, evidence references and failure disposition:

| Dimension | Minimum oracle | What it cannot imply |
|---|---|---|
| 1. RECORD INTEGRITY | Exact bytes/schema/signature and artifact identity validate under a specified verifier and key context. | Does not prove predecessor continuity, authority to issue, universe completeness or semantic correctness. |
| 2. LOCAL CONTINUITY | Every supplied record's predecessor/sequence relation is valid under a stated local chain rule. | Does not prove omitted records, other writers, forks, global head or authority to define the chain. |
| 3. EXPECTED-UNIVERSE CLOSURE | Submitted membership equals an independently authorized expected set at one exact cut/epoch; every member is PRESENT, proven EMPTY where meaningful, or explicitly MISSING/UNKNOWN. | Does not prove that the universe-defining authority is itself trusted or that records have correct semantics. |
| 4. AUTHORITY CLOSURE | Universe, ordering, policy, compatibility and decision-domain authorities recursively trace to an independently trusted bootstrap premise with valid scope/time/delegation/revocation/freshness. | Does not prove the actual operation consumed the declared bytes or that resource/charge/loss semantics are correct. |
| 5. SEMANTIC/EVIDENCE CLOSURE | Exact subject/operation, resource quantity, ownership, actual consumed bytes, producer/consumer obligations, output causality and required evidence join consistently. | Does not retroactively establish record integrity or authority; it depends on the earlier predicates and their exact references. |

### GH-V10-09 — End-to-end ACCEPT manifest mixes individually valid artifacts from different epochs

**Fixture:** Each of the five dimension reports is individually valid, but they refer to different subjects, operations or epochs: record integrity references artifact A/E1; universe closure references E2; authority closure uses a revoked delegation snapshot; semantic closure references output O from a different writer invocation; ACK is for marker M1 while terminal predicate is for M2. The final manifest contains all expected-looking fields and displays ACCEPT.

**Oracle:** Validate a typed join key across every dimension: exact subject, operation, artifact/chain identity, epoch/cut, source universe, authority snapshot, validator version and evidence reference. Check each dimension's own predicate independently, then check cross-dimension joins and dependency order. Verify that the ACCEPT manifest itself is authorized, complete relative to its required evidence universe and immutable. No dimension may inherit another dimension's pass; no evidence reference may be substituted by display-name or timestamp similarity. Any mismatched join, missing dimension, unknown dependency or stale/revoked authority yields non-accepting disposition.

**False-positive risk:** Five green booleans from unrelated epochs are combined into one ACCEPT; evidence references are present but not causally related; final manifest is self-signed by an untrusted issuer.

**Evidence:** FORMAL for typed join and non-implication; SOURCE for manifest construction and acceptance gate; RUNNER for cross-epoch, cross-subject, wrong operation, mismatched output, wrong marker and missing dimension; HOST for actual loaded validator/configuration and durable evidence retrieval; E3 for exact joined manifest, attester authority and scoped acceptance.

**NOT TESTABLE:** No common exact join key, no complete evidence-universe definition, no authority for the ACCEPT manifest or no independently verifiable bootstrap/Host evidence.

## 6. Required enforcement matrix

| Claim | FORMAL | SOURCE | RUNNER | HOST | E3 |
|---|---|---|---|---|---|
| Recursive authority/bootstrap | Graph properties under stated trusted-anchor assumptions | All root/fallback/parent paths inspected | Cycle, missing parent, stale/revoked ancestor | Provisioning, custody, registry and rollback | Exact bootstrap provenance and scoped attestation |
| Writer universe/head | Ordering and completeness model | Membership/head/fork gates | Partition, concurrent append, omitted writer | Replication/checkpoint behavior | Exact universe-to-head proof |
| Charge ownership | Ownership interval invariants | Transfer and recovery code paths | Crash/restore/fork/replay/late correction | Transaction durability and recovery | Exact charge/operation lineage |
| Read-to-output | Consumption and causal model | Read/transform/plugin/output paths | Mutated buffer/cache/native/plugin cases | Actual memory/IPC/filesystem/runtime boundary | Invocation-to-bytes-to-output attestation |
| Producer/ACK | Terminality and level model | Reset/clear and ACK gate | Membership/marker/late event/restart | Durable sink/read-back/failure model | Exact producer/consumer epoch closure |
| Compatibility/domain | Recursive trust and total input domain | Registry/schema/cache enforcement | Unknown/missing/stale/order permutations | Effective registry/cache/runtime state | Artifact and domain authority closure |
| Five dimensions/ACCEPT | Non-implication and typed join | All predicates and manifest gate | Cross-epoch/subject/operation mismatch | Actual verifier/configuration/evidence retrieval | Scoped acceptance against frozen manifest |

A FORMAL proof does not prove SOURCE conformance. SOURCE inspection does not prove all dynamic paths or effective Host state. RUNNER proves only the exact tested source, dependencies, image, configuration and fixtures. HOST evidence is required for actual runtime, storage, memory, registry and failure-domain claims. E3 can attest only the exact frozen subject, operation, environment and evidence scope. No class upgrades another by naming or aggregation.

## 7. Cross-cutting false-positive and silent-downgrade checks

The following cases must remain distinct and non-interchangeable:

- **UNKNOWN vs MISSING vs EMPTY:** unknown membership, absent evidence and proven empty source are different states. EMPTY requires an authorized proof; timeout/permission denial is not EMPTY.
- **Local chain vs global head:** local predecessor continuity cannot select a global branch or prove omitted writers/records absent.
- **Valid signature vs authority:** signature/key validity does not establish scope, delegation, effective-time authority or current trust in historical registry state.
- **RECEIVED vs PROCESSED vs DURABLE:** each ACK level makes a different claim; no level can be silently upgraded.
- **Supplement vs correction vs reopen vs reversal:** these operations have different effects and authority requirements; none may rewrite the immutable prior lineage.
- **Read vs consumed bytes:** read receipt or buffer digest is not proof of actual writer consumption after cache, transform, alias or native/plugin execution.
- **Compatibility assertion vs trusted compatibility:** the artifact making the claim must itself be trusted and complete.
- **Total table vs authoritative input domain:** totality is meaningful only over a closed, authenticated schema/domain; unknown inputs cannot fall through to ACCEPT.
- **Same data vs same epoch:** identical-looking artifacts from different cuts are not interchangeable without an authorized compatibility proof.
- **Cache hit vs current decision:** cached ACCEPT must be invalidated/re-evaluated when any authority, schema, source, marker or evidence dependency changes.

For monotonic safety, adding a revocation, conflict, stale snapshot, missing required member, unknown critical field, competing head or contradictory evidence must not improve a non-accepting result into ACCEPT. If policy permits a specific recovery or override, that action must be separately authorized, immutable and bound to a new exact input manifest.

## 8. Open semantics retained for authorized decision-makers

This review does not choose or infer:

1. Bootstrap/root provisioning, custody and root-of-trust mechanism.
2. Authority owners for source, writer, producer, consumer, ordering, compatibility and decision-domain universes.
3. Global ordering, fork/merge resolution, checkpoint finality and late-append semantics.
4. Historical time source, interval-boundary semantics, revocation ordering and freshness bounds.
5. Reinstatement identity/epoch and downstream revalidation policy.
6. Charge ownership linearization, transfer commit/recovery and owner interval semantics.
7. Late meter correction/reopen/reversal authority and resource quantity policy.
8. Actual read-boundary instrumentation, transform/native/plugin evidence mechanism and dependency universe.
9. Producer finality, late-arrival bound, ACK durability level and failure model.
10. Snapshot compatibility policy and causal cut semantics.
11. Decision-domain registry authority, schema evolution and unknown-field/enum policy.
12. Cache invalidation, override and recovery authority.
13. E3 attester authority, Host enforcement and acceptance scope.

Any ACCEPT dependent on an unresolved item remains NOT TESTABLE/non-accepting. This review intentionally does not supply numeric thresholds, select a root/owner/policy/primitive/precedence/time mechanism, define digest grammar or create normative vectors.

## 9. Scope compliance

- Read Issue #161 Comment 7884563442 and V0.10 baseline Comment 7884560895.
- Reviewed the new recursive authority/bootstrap, writer universe/global ordering, authority-at-time/reinstatement, charge ownership interval/late correction, read-to-output, provisional ACK/producer finality, compatibility artifact trust, decision input-domain authority and five-closure-dimension requirements.
- Produced nine concrete adversarial fixtures with event/state oracles, false-positive risks, evidence classes and NOT TESTABLE conditions.
- Assessed each V0.10 module as AGREE, PARTIAL or UNVERIFIABLE/DISAGREE where supported; no unresolved policy was silently selected.
- Distinguished FORMAL, SOURCE, RUNNER, HOST and E3 evidence boundaries.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance performed or claimed.
- No LIHUOAISYS MAIN, PR #185/#186, another seat's branch or engineering source modified.
- No merge/deploy/Core/Host integration.
- No owner, root, policy, primitive, numerical value, precedence, time mechanism, digest grammar, scope policy or normative vector selected.
- Report is an independent GH-001 artifact on the existing PR #97 branch; PR remains OPEN / DRAFT / NOT MERGED.

**End of GH-001 Repair Contract V0.10 independent executable-oracle review.**