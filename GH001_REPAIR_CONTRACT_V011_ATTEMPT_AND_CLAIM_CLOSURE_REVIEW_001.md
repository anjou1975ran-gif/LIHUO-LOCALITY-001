# GH001_REPAIR_CONTRACT_V011_ATTEMPT_AND_CLAIM_CLOSURE_REVIEW_001

**Seat:** LH-N-110｜獵神行者 GODHUNTER｜GH-001  
**Authority:** LIHUOAISYS Issue #161, Comment 7884656246  
**Baseline:** Repair Contract V0.11, Comment 7884653604  
**Prior seat report:** V0.10, Commit `baec4e0018c310a6c4b6d2edd03365a4c292eab7`, Blob `705e989664608cde14e54fe67b993d898a7dd134`  
**法位：** TARGETED CONTRACT REVIEW / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE / REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION  
**Destination:** LIHUO-LOCALITY-001, existing GH-001 PR #97 branch `gh001/repair-contract-oracle-review-20261220`  
**Scope:** Independent bootstrap and recursive trust termination; writer membership epoch/global ordering/fork/head finality; authority-at-time and reinstatement dependency closure; cross-ledger transfer and ownership interval; invocation/attempt-scoped read-to-output; failure-model-bound DURABLE ACK; five independent predicates and same-claim join; compatibility/domain registry recursive trust.

---

## 1. Executive verdict

**Overall: PARTIAL. V0.11 materially improves the contract by stating that trust must terminate at independently provisioned bootstrap evidence, that proofs are attempt-scoped, that DURABLE is relative to a declared failure model, and that five closure dimensions must prove the same canonical claim. It is not yet an executable acceptance contract.**

The new language blocks several obvious category errors:

- a ROOT label, missing parent, visited node, depth limit or timeout is not a trusted terminal;
- local writer continuity does not select a global head;
- RELEASED or ACCEPTED does not mean COMMITTED, and IN_DOUBT is not settled;
- a failed attempt I1 cannot silently authorize retry attempt I2;
- a DURABLE label without a declared failure model and recovery evidence is insufficient;
- five independent PASS booleans cannot be joined if they refer to different claims;
- compatibility artifacts and domain registries are trust-graph nodes, not self-authenticating authorities.

The remaining gap is **proof of completeness at each boundary**. A verifier can correctly evaluate every supplied node, writer, dependency, attempt, ACK, dimension and registry entry while silently omitting a required one. V0.11 recognizes source-universe closure, but the executable oracle still needs a verifiable completeness witness for the universe it evaluates. The contract must also distinguish a valid positive proof from a merely bounded computation that did not find a counterexample.

### Principal residual risks

1. **Bootstrap evidence can still be circular at the evidence-provenance layer.** “Independently provisioned” is a requirement, not by itself evidence of who provisioned it, under what authority, through which custody channel, and whether that channel is independent of the graph under review.
2. **Recursive graph traversal can terminate without proving graph completeness.** A finite, cycle-free subgraph can omit a required parent edge or a newer revocation snapshot.
3. **Writer head selection needs a complete ordering cut.** Membership epoch, append events, late arrivals, checkpoint freshness and fork disposition must be joined to one authoritative cut; local consistency cannot establish global completeness.
4. **Authority-at-time requires a deterministic result or explicit non-acceptance for concurrent/uncertain time evidence.** Issuance, effective interval and verification time are separate claims.
5. **Reinstatement requires complete dependency enumeration.** Invalidating known cache keys is not proof that all downstream claims and derived artifacts were found.
6. **Transfer ownership requires a durable, unique commit/linearization witness.** State labels and local ledger snapshots do not prove one owner over every interval or across crash recovery.
7. **Attempt identity must bind the exact published output and actual consumed bytes.** A unique attempt ID is not proof that all runtime inputs and consumption paths were observed.
8. **DURABLE must be tested against the declared failure set, not just a successful restart.** A same-node read-back can pass while the failure model includes loss of that node or storage domain.
9. **Five dimensions need independent predicates and evidence plus a typed exact join.** Distinct report files or five booleans do not guarantee independence or same-claim closure.
10. **Compatibility/domain trust needs schema and dependency completeness.** Unknown critical fields, stale registries and cache/supersession races can otherwise downgrade a claim.

No unresolved policy is selected in this review. All module dispositions remain at most PARTIAL where the concept is directionally sound but evidence requirements are incomplete.

## 2. V0.11 module disposition

| V0.11 module | Judgment | Review finding |
|---|---|---|
| Independent Bootstrap Evidence / custody / rotation / revocation | **PARTIAL** | Independent provisioning is required, but provenance of the provisioning authority and its channel must itself be externally established and replay-verifiable. |
| Recursive Authority Termination Oracle | **PARTIAL** | Correctly distinguishes trusted terminal from traversal stop; needs complete source-set proof and explicit bounded-computation result semantics. |
| RC-20 writer membership epoch / global ordering / fork / head finality | **PARTIAL** | Correctly rejects arrival-time and max-sequence shortcuts; exact membership cut, late-event horizon and canonical-head proof remain policy-dependent and unclosed. |
| Authority-at-time / interval boundaries / concurrency | **PARTIAL** | Three time claims are separated; tie, uncertainty, rollback and authoritative event-order evidence still require executable failure mapping. |
| Reinstatement dependency closure | **PARTIAL** | Correctly requires re-evaluation and old lineage preservation; complete downstream dependency enumeration and cache coverage are not yet proven. |
| RC-16 transfer operation / ownership interval | **PARTIAL** | State distinctions are sound; unique commit witness, interval coverage, IN_DOUBT and recovery invariants need executable oracles. |
| RC-17 invocation/attempt-scoped read-to-output | **PARTIAL** | Attempt binding is a substantial improvement; actual consumption boundary and exact publication lineage remain the decisive evidence gap. |
| RC-21 failure-model-bound DURABLE ACK | **PARTIAL** | Failure-model binding and read-back are required; proof must demonstrate survival of every failure in the declared model and producer/consumer closure for the same epoch. |
| Five independent predicates / canonical claim identity / cross-dimension join | **PARTIAL** | Correct non-implication rule; typed key schema, independent evidence provenance and complete join semantics need executable enforcement. |
| Compatibility artifact / decision-domain registry trust | **PARTIAL** | Recursive trust is required; registry completeness, schema evolution and criticality downgrade need adversarial coverage. |
| Normative Artifact Register V0.11 | **AGREE in principle / PARTIAL** | Required artifacts are enumerated, but names alone are NOT_DELIVERED and no artifact becomes EFFECTIVE without valid authority acceptance. |
| End-to-end ACCEPT | **PARTIAL** | Correctly requires all predicates and joins; still needs a frozen, complete evidence universe and a replayable verifier result bound to exact claim identity. |

No item is marked DISAGREE simply because its policy remains OPEN. The contract's direction is generally sound; the unresolved issue is whether its predicates can be evaluated without silent assumptions or incomplete inputs.

## 3. Common executable-oracle requirements

Every oracle below should run against a frozen input manifest and emit a deterministic, replayable result. At minimum, record:

1. Exact claim identity: subject type and ID, operation, resource/dimension, payload/version/content commitment, epoch/cut, canonical head, schema/policy version and dependency-manifest identity.
2. Expected universe and the independently authorized source that defines it, including membership epoch/cut and completeness evidence.
3. Exact artifact IDs, byte commitments, source versions, authority snapshots, revocation snapshots, attempt IDs, publication IDs and ACK marker identities as applicable.
4. All authority edges and their issuer, grantee, scope, effective interval, revocation state, snapshot freshness and evidence provenance.
5. A named predicate result for every required check, with a non-accepting state for unknown, missing, empty-but-unproven, stale, revoked, conflict, timeout, resource limit, incomplete enumeration and unverifiable evidence.
6. Failed predicate IDs, omitted/unknown members, competing heads, unresolved event order, causal references and the exact reason ACCEPT was withheld.
7. Validator build, configuration, runtime/dependency versions, fixture bytes, invocation, input manifest and replay instructions.
8. Evidence class and scope: FORMAL, SOURCE, RUNNER, HOST and E3 remain distinct and are never promoted by aggregation.

**Completeness rule:** a passing check over the supplied subset proves only that subset unless the oracle also validates an independently authorized completeness witness for the expected universe. “No counterexample found before timeout/resource limit” is NOT PASS.

**Monotonic safety rule:** adding a revocation, conflicting head, late required member, unknown critical field, missing dependency, failed recovery read-back or contradictory attempt/output binding must never improve a non-accepting result into ACCEPT. A permitted override or recovery must be a separately authorized new event and a new exact claim/evidence manifest.

## 4. Adversarial fixtures and executable oracles

### GH-V11-01 — Independent bootstrap evidence is self-referential or stale

**Fixture:** Authority registry R labels key K as the bootstrap anchor. The provisioning record for K is signed by a key whose authority is derived from R. Variants: root rotation is announced only inside the registry being verified; custody evidence is stored only in the same rollbackable source; a valid old bootstrap record is replayed after revocation; recovery restores a snapshot predating the latest root revocation; a bootstrap record names the correct domain but an obsolete epoch or narrower scope.

**Oracle:** Start from an independently supplied bootstrap trust input and verify its provenance, custody, domain, scope, epoch, freshness, rotation and revocation evidence without deriving its trust solely from the graph under evaluation. Verify that the bootstrap evidence source is not circularly authorized by the candidate registry. Bind each authority path to the exact bootstrap version and cut. A root label, signature validity, successful lookup or graph reachability is insufficient without the independent provisioning/custody proof. Missing or stale bootstrap evidence returns UNTRUSTED_ROOT / STALE / UNKNOWN, not ACCEPT.

**False-positive risk:** A cryptographically valid provisioning record is accepted even though its signer is authorized only by the same registry; an old root snapshot is treated as current; a root with correct key bytes but wrong domain/scope/epoch is accepted.

**Evidence:** FORMAL for non-circular trust assumptions and graph closure; SOURCE for bootstrap loading, fallback and rotation/revocation paths; RUNNER for self-signed root, stale root, wrong scope/epoch, rollback and revoked ancestor; HOST for actual provisioning/custody, trust-store distribution, rotation and anti-rollback behavior; E3 for exact root provenance, effective scope and evidence cut.

**NOT TESTABLE:** No independently verifiable bootstrap provenance/custody channel, no trusted freshness/rollback evidence, or no authorized root lifecycle semantics.

### GH-V11-02 — Recursive traversal stops at a cycle, omitted parent or resource bound and is misreported as trust termination

**Fixture:** A→B→C forms a cycle; A has an absent parent; a source-set manifest omits a required parent edge; traversal reaches maximum depth; node enumeration times out; a malicious graph returns a partial page and marks the page as complete; a revoked parent is hidden behind a cached intermediate node.

**Oracle:** Return distinct states for TRUSTED_TERMINAL, CYCLE, MISSING_PARENT, UNKNOWN_PARENT, INCOMPLETE_GRAPH, RESOURCE_LIMIT, TIMEOUT, STALE and REVOKED. A trusted terminal requires an independently proven bootstrap anchor and complete enumeration of every required authority edge in the exact source cut. A visited set only prevents repeated work; it does not establish trust. A bounded traversal that did not finish must return non-accepting status and include the unfinished frontier. Verify pagination/cursor completion and source-set commitment; do not infer completeness from “no more nodes returned” unless that claim is itself authenticated.

**False-positive risk:** The implementation returns success after hitting a depth limit; a missing parent is treated as root; a partial API page is mistaken for a complete graph; a cycle is silently collapsed into a terminal.

**Evidence:** FORMAL for termination versus trust termination; SOURCE for recursion, pagination, error handling and default/fallback behavior; RUNNER for cycle, missing/unknown parent, omitted edge, timeout, resource limit and partial enumeration; HOST for actual registry completeness/freshness and runtime limits; E3 for full graph cut and bootstrap chain.

**NOT TESTABLE:** No completeness proof for the authority source set, or no distinguishable non-accepting outcome for timeout/resource limit.

### GH-V11-03 — Writer membership race produces two plausible heads or omits a late writer

**Fixture:** Membership epoch E admits writer W2 while W1 appends concurrently. A checkpoint is created while the membership change is propagating. W1 and W2 each produce locally valid branches; a late append arrives after the selected head; a stale replica serves an older checkpoint; the verifier sees only one branch due incomplete pagination.

**Oracle:** Verify membership against one exact authorized epoch-effective cut and bind every append to writer identity, membership epoch and ordering domain. Verify completeness of the writer set and append set through the selected checkpoint/head. Exercise event permutations for enroll/remove versus append, concurrent append, late arrival, checkpoint creation and replica refresh. The oracle must either produce one head under an already authorized ordering/fork/finality rule or return CONFLICT / IN_DOUBT / NOT TESTABLE. It must not choose by wall-clock timestamp, arrival order, maximum sequence, replica preference or local execution order.

**False-positive risk:** Both local chains pass and the verifier chooses whichever branch it received first; W2 is omitted because its membership event arrived late; a stale checkpoint is accepted as current.

**Evidence:** FORMAL for ordering/fork/finality assumptions; SOURCE for membership, checkpoint, fork and head gates; RUNNER for concurrent membership/append permutations, late append, fork and stale replica; HOST for actual replication, checkpoint and rollback behavior; E3 for exact membership cut, append universe and canonical-head proof.

**NOT TESTABLE:** No authorized membership cut, global ordering/fork rule, late-arrival finality rule or completeness evidence.

### GH-V11-04 — Authority-at-time tie and clock uncertainty change a transition decision

**Fixture:** A revocation and a grant/transfer have the same wall-clock timestamp. The effective interval endpoint is exactly equal to the operation's event time. One verifier sees a historical registry snapshot before revocation propagation; another sees a later snapshot. Clock uncertainty intervals overlap. A clock rollback or restored VM reuses an earlier time reading.

**Oracle:** Evaluate issuance authority, effective-time authority and verification-time evidence independently. Exercise open/closed interval boundaries, equal timestamps, overlapping uncertainty intervals, concurrent revoke/transition, historical snapshot rollback and delayed revocation propagation. Use only an already authorized ordering/time policy; if events cannot be ordered under that policy, return AMBIGUOUS_TIME / IN_DOUBT / NOT TESTABLE. The oracle must not invent tie precedence or treat a wall-clock timestamp as a causal sequence.

**False-positive risk:** A same-timestamp grant is accepted because the verifier silently applies grant-before-revoke; an expired authority is accepted using a stale snapshot; different clocks yield different ACCEPT results.

**Evidence:** FORMAL for interval and concurrency semantics under stated assumptions; SOURCE for authority checks and time-source use; RUNNER for boundary/tie/uncertainty/rollback permutations; HOST for actual clock, sequence and registry propagation evidence; E3 for the exact historical authority snapshot and event-order proof.

**NOT TESTABLE:** No authorized time/effective-order mechanism or no reliable evidence to resolve the event ordering.

### GH-V11-05 — Reinstatement invalidates only known cache keys and leaves a downstream ACCEPT alive

**Fixture:** Claim X was accepted under dependency graph D1. A parent delegation, schema or root is revoked and X is reinstated under a new epoch. One derived artifact Y is stored in a separate cache or consumer registry and is absent from the submitted dependency list. A background consumer continues to use Y. Variants: cache key excludes authority epoch; transitive dependency is omitted; superseded registry remains reachable through an old alias.

**Oracle:** Reconstruct the complete transitive dependency universe for X, including derived claims, caches, consumers, compatibility artifacts, policy/schema versions and published outputs. Bind old ACCEPT and new reinstatement to distinct exact epochs/identities. Verify every affected downstream claim is invalidated or re-evaluated under the authorized matrix. Require evidence that dependency enumeration itself is complete. Preserve old revoked decisions as immutable lineage. If the contract cannot enumerate a downstream consumer or cache domain, return INCOMPLETE_DEPENDENCY_CLOSURE, not ACCEPT.

**False-positive risk:** Known cache keys are invalidated but an omitted consumer still uses old ACCEPT; a new epoch is written while old derived outputs remain valid by a weak cache key; a dependency list is treated as complete merely because all listed items passed.

**Evidence:** FORMAL for dependency invalidation closure; SOURCE for cache keys, revalidation and consumer paths; RUNNER for omitted transitive dependency, mixed epoch, stale cache and old alias; HOST for actual cache/consumer invalidation and propagation; E3 for full dependency manifest and new decision lineage.

**NOT TESTABLE:** No complete dependency inventory or no enforceable invalidation/revalidation evidence across consumers.

### GH-V11-06 — Cross-ledger transfer reaches RELEASED/ACCEPTED but not one durable COMMITTED state

**Fixture:** Ledger A records RELEASED; ledger B records ACCEPTED; coordinator crashes before the shared commit witness is durable. A stale restore makes A appear owner again while B retains accepted ownership. A retry uses the same human-visible request but a different internal operation ID. A late correction arrives while transfer state is IN_DOUBT.

**Oracle:** Bind transfer to one immutable operation identity, charge lineage, from/to owner, authority/membership snapshots and exact state-transition history. Verify that RELEASED and ACCEPTED are not COMMITTED, and that IN_DOUBT cannot be treated as settled. Prove one canonical commit/linearization witness and reconstruct ownership intervals across every crash, partial-write, restore, retry, replay and replica-split cut. Verify retry idempotency against the canonical operation identity; a duplicate request cannot create a second transfer. Late correction/reopen/reversal must be independently authorized and attached to immutable pre/post transfer lineage. Where no shared commit witness exists, disposition remains IN_DOUBT/non-accepting.

**False-positive risk:** Two local ledgers each report a plausible owner; ACCEPTED is promoted to COMMITTED; a retry creates a second operation; stale restore resurrects a released owner; correction is applied to an unresolved transfer.

**Evidence:** FORMAL for owner cardinality and state transitions; SOURCE for operation identity, idempotency and recovery paths; RUNNER for all crash cuts, stale restore, duplicate/replay, split ledger and correction during IN_DOUBT; HOST for durable transaction/recovery/replication guarantees; E3 for exact transfer and ownership interval evidence.

**NOT TESTABLE:** No authorized commit/linearization semantics, no durable common commit witness, or no complete ownership history.

### GH-V11-07 — Failed attempt I1 proof is reused by retry I2 or a different publication

**Fixture:** Attempt I1 reads source S and produces an output candidate, then fails. Retry I2 reuses I1's preflight/read proof while a cache generation, buffer, plugin version or source alias changes. I2 publishes output O2. Variants: I1 and I2 have identical declared input digest but different actual consumed bytes; I2 reuses the same attempt ID; one attempt publishes twice; an output publication is replaced after attestation; a delayed attestation for I1 arrives after I2.

**Oracle:** Require a unique immutable attempt identity and bind each proof to exact invocation, attempt, source/buffer generation, ordered read ranges, actual consumed-byte commitment, transform/cache/prefetch/native/plugin/dynamic dependency identities, runtime/build/configuration, output identity and publication event. Verify that only the proof for the exact successful attempt that published the exact output can support ACCEPT. I1 proof cannot authorize I2. A retry equivalence contract may be used only if separately authorized and its full equivalence predicate is verifiably satisfied; same declared input digest alone is insufficient. Reject reused attempt IDs, mismatched output IDs, duplicate/conflicting publication, stale attestations and unobserved actual-consumption paths.

**False-positive risk:** A successful output inherits a failed attempt's proof; same input label is mistaken for same consumed bytes; a self-reported attempt ID is not tied to runtime execution; an output is changed after attestation.

**Evidence:** FORMAL for attempt/output binding and equivalence conditions; SOURCE for retry, capture, actual read, transformation and publication paths; RUNNER for I1→I2, same-digest/different-consumption, attempt-ID reuse, duplicate publication and stale attestation; HOST for actual runtime buffers, cache/plugin/native loading and publication store; E3 for exact attempt-to-consumed-bytes-to-output lineage.

**NOT TESTABLE:** No trusted actual-consumption boundary, no immutable attempt identity, no exact output publication proof or no authorized retry-equivalence policy.

### GH-V11-08 — DURABLE ACK passes local restart but fails its declared failure model

**Fixture:** Consumer writes an ACK receipt to one local node and successfully restarts that process. The declared failure model includes loss of the node or its storage domain. The consumer then fails over to a replica that lacks the receipt. Variants: commit receipt refers to a prior marker; replication generation is stale; read-back is from the same volatile cache; producer closure is incomplete; consumer membership changes after ACK; ACK from epoch E is replayed for E+1.

**Oracle:** Bind ACK to exact trace/loss epoch, terminal marker/watermark, consumer identity and membership cut, operation/attempt identity, durability domain, declared failure model, commit receipt, storage/replication generation and evidence digest. Validate that the recovery/read-back evidence demonstrates survival of the specific failure set in the declared model, not merely a process restart. Test each declared failure class and recovery path. Require producer sequence closure, late-arrival/finality closure and consumer obligation closure for the same exact epoch/marker before the ACK can participate in terminal ACCEPT. Before those closures, ACK remains provisional regardless of its local persistence. If the failure model is missing, incomplete or untested, return NOT_DURABLE / NOT_TESTABLE.

**False-positive risk:** Same-node restart is mistaken for node-loss durability; a stale receipt is bound to a newer marker; ACK-before-producer-closure is upgraded; local receipt is called DURABLE without surviving the declared failure set.

**Evidence:** FORMAL for durability and terminal predicates; SOURCE for ACK levels, commit path, reset/clear gate and membership binding; RUNNER for each declared failure, stale generation, marker mismatch, producer late event and cross-epoch replay; HOST for actual storage/replication domain and recovery read-back; E3 for failure-model-scoped durability attestation and producer/consumer cut.

**NOT TESTABLE:** No explicit failure model, no evidence mapping each failure class to a recovery test, no durable commit receipt or no authoritative producer/consumer universe.

### GH-V11-09 — Five independently named predicates reuse one checkpoint or join different claims

**Fixture:** Five reports are emitted for one displayed claim, but four reuse the same local-continuity checkpoint under different labels. Or all five are independently valid but bind different payload versions, canonical heads, epochs or output attempts. A canonical claim key omits operation parameters or output publication identity, causing two semantically distinct claims to collide.

**Oracle:** Define and validate a typed canonical claim identity containing exact subject/type, operation and parameters, resource/dimension, payload/version/content commitment, epoch/cut, canonical head, policy/schema version and dependency manifest. Require each dimension to have its own predicate, evidence schema, authority and failure mapping. Validate provenance and independence of each evidence item; one local-continuity proof cannot be relabelled as expected-universe, authority or semantic closure. Join all five results by exact typed identity and verify cross-dimension references and causal compatibility. Any key mismatch, missing dimension, duplicated/relabelled evidence, unapproved cross-epoch join or output-attempt mismatch is non-accepting.

**False-positive risk:** Five green booleans are combined despite sharing one weak proof; omitted key fields allow claim collision; a timestamp/display-name match substitutes for exact identity; a valid dimension result is attached to another operation.

**Evidence:** FORMAL for predicate independence and typed join; SOURCE for canonicalization, evidence selection and ACCEPT gate; RUNNER for proof reuse, key-field omission, payload/epoch/head/attempt mismatch and arrival-order permutation; HOST for actual verifier version/configuration and evidence retrieval; E3 for one frozen claim manifest and all five independently scoped attestations.

**NOT TESTABLE:** No stable typed claim identity, no independent evidence provenance or no complete join validator.

### GH-V11-10 — Compatibility/domain registry is trusted through stale issuer or critical-field downgrade

**Fixture:** Compatibility artifact K is signed by a currently valid key but the issuer's delegation was revoked before K's effective interval. A schema registry supersedes a required critical field as optional/default without authorized migration. A stale cache serves the old schema to one consumer and the new schema to another. An unknown enum or field is silently ignored by one parser.

**Oracle:** Treat K and the domain registry as trust-graph nodes. Verify issuer/bootstrap, exact scope, effective interval, revocation, source universe, freshness, supersession and transitive dependency closure. Bind compatibility claims to exact snapshots and an authorized common cut/causal relation. Verify schema version and migration authority. Unknown/unsupported critical fields, enums and schema versions must be explicitly non-accepting; no implicit default/EMPTY/zero coercion. Test stale/mixed cache, supersession race, parser differential and evidence arrival order. Preserve prior registry and decision lineage.

**False-positive risk:** Signature validity is mistaken for authority-at-time; criticality is downgraded through a stale registry; one consumer accepts an unknown field while another rejects it; cache hit bypasses revocation.

**Evidence:** FORMAL for recursive registry trust and schema-domain totality; SOURCE for schema loading, migration, cache and unknown-field behavior; RUNNER for revoked issuer, stale/mixed registry, critical-field downgrade and parser/arrival-order differential; HOST for actual registry distribution and cache invalidation; E3 for exact compatibility/domain artifact and its authority closure.

**NOT TESTABLE:** No independently trusted issuer/bootstrap, no authorized schema evolution/supersession policy or no evidence of effective runtime registry/cache state.

## 5. Cross-cutting test matrix

| Claim area | Minimum negative cases | Required non-accepting outcomes |
|---|---|---|
| Bootstrap | self-authorized root, wrong domain/scope/epoch, stale/revoked root, rollback | UNTRUSTED_ROOT / STALE / REVOKED |
| Recursive traversal | cycle, missing/unknown parent, omitted edge, timeout, resource limit, partial page | CYCLE / MISSING_PARENT / UNKNOWN_PARENT / INCOMPLETE_GRAPH / TIMEOUT / RESOURCE_LIMIT |
| Writer/head | membership race, concurrent append, fork, late append, stale checkpoint, incomplete page | CONFLICT / STALE / IN_DOUBT / NOT_TESTABLE |
| Authority time | same-time revoke/transition, boundary, uncertainty, rollback, stale snapshot | AMBIGUOUS_TIME / STALE / IN_DOUBT |
| Reinstatement | omitted transitive dependency, old cache key, mixed epoch, stale consumer | INCOMPLETE_DEPENDENCY_CLOSURE / STALE |
| Transfer | RELEASED-only, ACCEPTED-only, crash cuts, restore, replay, split ledger | IN_DOUBT / NOT_COMMITTED / CONFLICT |
| Attempt/output | I1 proof on I2, reused ID, changed consumed bytes, duplicate publication | ATTEMPT_MISMATCH / OUTPUT_MISMATCH / UNVERIFIABLE |
| DURABLE ACK | wrong failure domain, stale receipt, incomplete producer, changed consumer cut | NOT_DURABLE / PROVISIONAL / NOT_TESTABLE |
| Five dimensions | reused proof, mismatched key, wrong payload/head/epoch/attempt | CLAIM_JOIN_MISMATCH / DIMENSION_NOT_CLOSED |
| Compatibility/domain | revoked issuer, stale schema, critical downgrade, unknown enum/field | REVOKED / STALE / UNSUPPORTED_DOMAIN / UNKNOWN_CRITICAL_INPUT |

Do not collapse UNKNOWN, MISSING and EMPTY. EMPTY must be proven by an authorized complete-universe statement; timeout, permission denial, omitted page or unavailable source is not EMPTY. Likewise, local chain validity is not global head finality; signature validity is not operation authority; a restart is not durability against every failure class; and a read receipt is not actual consumption proof.

## 6. Evidence-class boundaries

| Evidence class | What it can establish | What it cannot establish alone |
|---|---|---|
| FORMAL | Properties of a stated model under explicit assumptions | That deployed source or Host implements those assumptions |
| SOURCE | Inspected code paths and static enforcement in the exact source revision | Runtime configuration, all dynamic behavior or effective Host state |
| RUNNER | Results for exact source, dependencies, image, configuration and fixtures executed | Untested runtime, storage, network, hardware or deployment behavior |
| HOST | Observed effective runtime, trust-store, cache, storage, clock, IPC and recovery behavior in the tested environment | Universal correctness outside the observed environment and failure model |
| E3 | Scoped end-to-end attestation over an exact frozen subject and evidence bundle | A broader claim than the attester's authority, environment or evidence coverage |

No FORMAL result upgrades SOURCE; no SOURCE inspection upgrades RUNNER; no local RUNNER upgrades HOST; no E3 label broadens the exact attested scope. The report is a contract-level review and supplies no empirical claim that a deployed defect has been reproduced.

## 7. Open decisions retained

This review does not choose or infer:

1. Bootstrap anchor provisioning authority, custody channel, root lifecycle or trust-store governance.
2. Owners and authoritative source sets for authority, writer, producer, consumer, ordering, compatibility and decision-domain universes.
3. Global ordering, fork/merge resolution, checkpoint finality and late-arrival semantics.
4. Time source, clock uncertainty policy, interval-boundary rule, same-time event precedence and revocation ordering.
5. Reinstatement identity/epoch semantics and dependency invalidation/revalidation authority.
6. Charge transfer linearization/commit policy, owner interval semantics and recovery authority.
7. Actual-consumption instrumentation and retry equivalence policy.
8. DURABLE failure model, durability domain, commit receipt and required recovery/read-back scope.
9. Canonical claim identity grammar, schema evolution and cross-epoch compatibility policy.
10. Cache invalidation, supersession, override and recovery authority.
11. Host enforcement and E3 attester authority/scope.

If an ACCEPT depends on an unresolved item, its disposition remains NOT TESTABLE/non-accepting. This report intentionally adds no numeric threshold, root/owner/policy/primitive/precedence/time mechanism/digest grammar or normative vector.

## 8. Scope and execution declaration

- Read Issue #161 Comment 7884656246 and V0.11 baseline Comment 7884653604.
- Read current GH-001 seat entry and WORK_QUEUE, current LIHUOOS system pointer, node address entry, repository governance/autonomous-work notices and relevant authorization entry.
- Read Issue #13 without writing to it.
- Read Issue #97 latest visible comments; no new command relevant to this V0.11 review was identified there.
- Reviewed V0.11 bootstrap, recursive termination, writer membership/global ordering, authority-at-time, reinstatement, transfer, attempt-scoped execution, DURABLE ACK, five dimensions, compatibility/domain registry and normative artifact register.
- Produced ten concrete adversarial fixtures with event/state oracles, false-positive risks, evidence classes and NOT TESTABLE conditions.
- Classified V0.11 modules as AGREE in principle / PARTIAL; no unresolved policy was silently selected.
- No engineering source tests, Runner execution, Host test, deployment inspection or E3 acceptance performed or claimed.
- No LIHUOAISYS MAIN, PR #96/#99, PR #185/#186, another seat's branch or engineering source modified.
- No merge/deploy/Core/Host integration; no issue or PR closed.
- No owner, root, policy, primitive, numerical value, precedence, time mechanism, digest grammar, scope policy or normative vector selected.
- Report is an independent GH-001 artifact on the existing PR #97 branch; PR remains OPEN / DRAFT / NOT MERGED.

**End of LH-N-110｜Repair Contract V0.11 independent targeted review.**
