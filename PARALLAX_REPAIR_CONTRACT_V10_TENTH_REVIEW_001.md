# PARALLAX｜REPAIR CONTRACT V0.10｜TENTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Baseline:** LIHUOAISYS Issue #161 comments 7884560895 (V0.10) and 7884563442 (tenth-round order).  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing PR #96 branch only.  
**Method:** Formal/contract counterexample review. No source inspection/tests, Runner, Host or E3 execution. Counterexamples are not claims of observed implementation defects.

## 0. Executive verdict

**V0.10: AGREE DIRECTION / SUBSTANTIAL CLOSURE IMPROVEMENT / PARTIAL / NOT ACCEPTED.**

V0.10 materially improves the contract: recursive authority closure is explicit; writer/issuer universe is separated from record universe; ordering/fork/head is no longer inferred from timestamps or arrival order; authority-at-time and reinstatement dependencies are called out; charge transfer lifecycle and late-evidence operations are separated; read-to-output dependencies are explicit; ACK levels and producer finality are distinguished; compatibility artifacts and decision-domain registries enter the trust graph; five closure dimensions are independently asserted.

However, naming these artifacts and predicates does not yet make them independently decidable or evidenced. The following residual issues remain:

1. Bootstrap termination is not operationally decidable until the trust anchor's provisioning/custody evidence, allowed anchor types, parent-termination rule and cycle detection are specified by the responsible authority. “Trusted bootstrap anchor” cannot be a magic exemption.
2. Writer universe and canonical head require an exact membership cut and ordering-domain binding across writer enrollment/removal, partition merge, checkpoint, late append and fork. A checkpoint that lists a head does not prove all writers/branches were enumerated.
3. Authority-at-time needs a defined authoritative time-evidence class and boundary/uncertainty semantics. The draft correctly leaves the primitive open, but therefore exact boundary races remain non-accepting.
4. Reinstatement needs an explicit dependency invalidation/revalidation closure. A new epoch alone does not identify every downstream decision/evidence derived from the revoked state.
5. Charge lifecycle must distinguish a transfer's temporary IN_DOUBT interval from a settled charge with no owner; late supplement/correction/reopen/reversal need distinct lineage and idempotency oracles.
6. Read-to-output must include failed/partial invocation retry and output publication boundary; proving dependencies for one attempt does not prove the published output came from that attempt.
7. ACK DURABLE is meaningful only relative to a declared failure model, durability domain and read-back authority. The ACK level label alone cannot prove those properties.
8. Five dimensions are conceptually separable, but their dependencies and exact evidence manifest schema are not yet sufficiently specified to prevent one evidence reference being reused to imply multiple dimensions.

## 1. V0.10 module assessment

| Module | Assessment | Remaining issue |
|---|---|---|
| Recursive Authority Closure / bootstrap | AGREE / PARTIAL | Anchor provisioning, parent termination, cycle and unknown-parent oracle |
| Writer/issuer universe | AGREE / PARTIAL | Exact enrollment cut, writer omission and partition/fork closure |
| Global ordering / canonical head | AGREE / PARTIAL | Ordering-domain epoch and checkpoint-to-all-branches completeness |
| Authority-at-time / reinstatement | AGREE / PARTIAL | Time uncertainty/boundary oracle and downstream dependency invalidation |
| Charge ownership interval | AGREE / PARTIAL | IN_DOUBT vs ownerless settled state and unique transfer linearization |
| Late meter evidence operations | AGREE / PARTIAL | Supplement/correction/reopen/reversal lineage and idempotency |
| Read-to-output closure | AGREE / PARTIAL | Partial retry/publication binding and hidden dependency coverage |
| Provisional ACK / producer finality | AGREE / PARTIAL | DURABLE tied to failure model/domain/read-back; membership-cut changes |
| Compatibility artifact trust | AGREE / PARTIAL | Recursive source universe and supersession closure |
| Decision input-domain authority | AGREE / PARTIAL | Registry update authority, parser negotiation and cached decision invalidation |
| Five Closure Dimensions | AGREE / PARTIAL | Independent predicate/evidence binding and non-substitution oracle |
| ACCEPT Evidence Closure Manifest | AGREE / PARTIAL | Required schema/authority/status and evidence-to-predicate binding not yet delivered |

No module is marked DISAGREE: the direction is sound. None is marked fully AGREE because the draft remains DESIGN DRAFT / DECISIONS OPEN and its normative artifact register is a list of deliverables, not those artifacts themselves.

## 2. Targeted counterexamples

### V10-P01 — Recursive authority chain terminates at a self-labelled root with no independently verifiable provisioning evidence

**Counterexample:** Authority A signs the expected-universe registry. A's credential names A as root or omits a parent. The verifier treats “root” as a terminal bootstrap anchor, but there is no independently verifiable provisioning/custody evidence binding A's key, identity, scope and effective epoch. The recursive walk terminates syntactically, not evidentially. This is self-authorization moved to the bootstrap boundary.

- **Fixture:** Create A→A, A with missing parent, A with unknown parent, A→B→A cycle, and a syntactically terminal A whose provisioning evidence is absent/stale/revoked or mismatched in scope/epoch. Include valid signatures throughout.
- **Oracle:** authority node ID/type; issuer/parent edges; credential and scope; bootstrap-anchor ID/version; provisioning/custody evidence ref; effective epoch/interval; revocation snapshot; visited-node set; termination reason; recursive closure result.
- **False-positive risk:** A legitimate out-of-band provisioned root need not have an ordinary parent. The test must not require a parent where the policy permits an anchor; it must require the separately authorized anchor-provisioning evidence and declared termination rule.
- **FORMAL:** Verify cycle, missing-parent, unknown-parent and terminal-anchor cases have distinct states; no implicit “no parent means root”.
- **SOURCE:** Check recursive verifier binds anchor identity/evidence and does not accept a self-declared root flag.
- **RUNNER:** Exercise cycle, missing/unknown parent, stale/revoked anchor evidence, scope mismatch and valid provisioned anchor fixtures.
- **HOST:** Requires evidence of actual key provisioning/custody, registry distribution and rollback protection.
- **NOT TESTABLE:** If bootstrap anchor provisioning, custody, allowed anchor type and termination authority are unresolved, recursive authority closure is NOT TESTABLE and cannot support ACCEPT.

### V10-P02 — Writer membership changes during partition; two locally valid checkpoints omit each other's writers

**Counterexample:** Ordering epoch E begins with writers W1/W2. During a network partition, W3 is enrolled or a writer is removed/reinstated. Partition A emits checkpoint C1 with a continuous W1 branch; partition B emits C2 with a continuous W2/W3 branch. Each checkpoint is correctly signed and locally continuous. If the verifier accepts the first checkpoint it sees, or compares only listed writer heads, it can omit a writer branch or membership transition and claim a unique canonical head without a complete writer-universe cut.

- **Fixture:** Partition writers; change membership across the cut; emit individually valid checkpoints; delay enrollment/removal records; append late records to an earlier epoch; replay stale checkpoint after merge; create two valid competing heads.
- **Oracle:** ordering-domain ID/epoch; writer-universe authority and digest; membership effective cut; enrollment/removal/reinstatement records; checkpoint ID; per-writer head map; expected writer set; branch/fork inventory; late-append disposition; canonical-head decision and authority.
- **False-positive risk:** A writer enrolled after E's exact membership cut may legitimately be absent from E. Membership must be judged at the authoritative cut, not by current registry membership.
- **FORMAL:** Check V0.10 requires complete writer enumeration and refuses to select a head while competing branches/membership cuts remain unresolved.
- **SOURCE:** Check checkpoint construction and validation bind exact writer-universe digest, ordering epoch and all branch heads.
- **RUNNER:** Simulate partition, membership change, late append, stale checkpoint, duplicate/replay and fork; assert no timestamp/arrival/max-sequence tie-break.
- **HOST:** Requires actual registry consistency, checkpoint durability, partition recovery and rollback-resistant head publication.
- **NOT TESTABLE:** Without authorized writer-universe cut and fork-resolution policy, canonical head is UNVERIFIABLE; do not infer it from local continuity.

### V10-P03 — Reinstatement creates a new epoch but stale downstream ACCEPT survives

**Counterexample:** Root/policy/evidence authority is revoked; downstream decision D and output O were accepted under epoch E1. Authority is reinstated under E2. A verifier sees a valid REINSTATE event and treats the subject as active, but cache or persisted evidence still references D/O from E1. If dependency invalidation is incomplete, the old ACCEPT is silently revived even though its authority chain and evidence context were revoked or superseded.

- **Fixture:** Build E1 authority→decision→writer output→charge/loss evidence dependency graph; revoke an upstream node; populate caches/materialized views; reinstate under E2; vary which dependent records are revalidated, stale replicas and delayed invalidation.
- **Oracle:** revoked node and epoch; reinstatement identity/version/epoch; supersession edge; dependency graph/head; downstream decision/output/evidence IDs; invalidation set; revalidation proofs; cache key/snapshot; old/new disposition and audit lineage.
- **False-positive risk:** Some historical records may remain valid as immutable historical facts even when they cannot authorize new actions. Distinguish historical retention from current authorization/acceptance.
- **FORMAL:** Check reinstatement requires dependency-closure traversal and distinguishes historical evidence from active authorization.
- **SOURCE:** Check revocation/reinstatement invalidates or re-evaluates all dependent decisions, output claims and caches using exact new snapshots.
- **RUNNER:** Test partial invalidation, stale cache, replayed ACCEPT, delayed event, E1/E2 mixed dependencies and revalidation failure.
- **HOST:** Requires real cache invalidation, replicated registry propagation, persisted decision recovery and audit read-back.
- **NOT TESTABLE:** Without a complete dependency graph and authoritative revalidation matrix, reinstatement cannot reactivate downstream ACCEPT; dependent claims remain non-accepting/unknown.

### V10-P04 — Transfer IN_DOUBT is misclassified as ownerless settled charge, or retry creates two effective owners

**Counterexample:** A→B transfer has release persisted but acceptance/commit uncertain. The system correctly marks transfer IN_DOUBT, but a downstream settlement or billing projection interprets “no committed owner in this replica” as ownerless charge and closes it. Alternatively, retry commits B while a restored A replica resumes its old ownership interval. The contract says “exactly one owner or explicit non-accepting transition gap”, but the state projection and linearization proof may not agree.

- **Fixture:** Crash after release; delay B acceptance; restore A snapshot; retry transfer; deliver duplicate commit; split replicas; produce settlement projection during IN_DOUBT; inject late correction during recovery.
- **Oracle:** charge ID; transfer ID; owner interval start/end; prepare/release/accept/commit/abort records; linearization point; common commit proof; replica epoch; recovery token; projection status; owner cardinality per interval; settlement eligibility.
- **False-positive risk:** A deliberate non-accepting transition gap is permitted by the draft. It must remain IN_DOUBT/non-settled and must not be represented as a valid ownerless settled charge.
- **FORMAL:** Verify state machine makes IN_DOUBT absorbing for settlement until a unique commit/abort/reconciliation proof exists.
- **SOURCE:** Check settlement projection consumes canonical transfer state and is fenced against stale owner epochs/retries.
- **RUNNER:** Crash/restore/retry/replay/duplicate commit and concurrent settlement; assert no ownerless settled or double-owner ACCEPT.
- **HOST:** Requires cross-ledger transaction durability, fencing, replica recovery and billing projection read-back.
- **NOT TESTABLE:** If linearization point, fencing and reconciliation authority remain open, transfer state is non-accepting; no ledger wins by arrival order.

### V10-P05 — A valid read-to-output proof belongs to an attempt that did not publish the output

**Counterexample:** Writer invocation I1 reads and attests all dependencies, then fails before publish. Retry I2 uses a cached buffer, plugin/native dependency or partial retry path and publishes output O. The system associates I1's complete read-to-output proof with O because the logical job ID is the same. The evidence is internally valid but bound to the wrong attempt and does not prove O's actual causal inputs.

- **Fixture:** I1 complete read/attestation then fail pre-publish; I2 partial retry with cache hit, buffer reuse, late plugin/native input or changed transform; publish O; reorder completion and publication events; reuse logical job ID.
- **Oracle:** logical job ID; invocation/attempt ID; capture and buffer generations; read/transform/dependency graph; attestation ID; output ID/digest; publish event/commit; attempt-to-output binding; retry lineage; cache provenance; causal closure result.
- **False-positive risk:** A retry may legitimately reuse immutable, content-addressed inputs from I1. Reuse must be explicit and digest/generation-bound; invocation identity need not force rereading identical immutable bytes.
- **FORMAL:** Check semantic closure binds evidence to the exact writer attempt/output publication, while permitting proven immutable dependency reuse.
- **SOURCE:** Check output publisher accepts only attestation whose invocation/dependency graph matches the output's recorded causal lineage.
- **RUNNER:** Exercise failed attempt, partial retry, cache hit, buffer reuse, plugin late read and reordered publish; ensure no cross-attempt evidence substitution.
- **HOST:** Requires runtime invocation tracing, cache provenance, plugin/native instrumentation and durable output publication receipt.
- **NOT TESTABLE:** If attempt identity and publication event cannot be bound to the same dependency closure, writer output is NOT TESTABLE and cannot inherit preflight ACCEPT.

### V10-P06 — DURABLE ACK is asserted without a declared failure model or independent read-back

**Counterexample:** Consumer emits ACK level DURABLE after a local write returns. The process then crashes or storage acknowledges before replication/flush. The ACK is signed and stored, but its claimed durability domain is unspecified; another consumer membership cut or failure model expects replication/read-back that did not occur. The label DURABLE is treated as universal terminal evidence.

- **Fixture:** ACK after local buffer write, fsync, replicated commit, or quorum; crash at each boundary; power-loss simulation; replica lag; membership change; stale read-back; ACK replay under another epoch.
- **Oracle:** ACK ID/level; exact epoch/marker/consumer membership cut; durability-domain ID/version; declared failure model; persistence/replication receipt; read-back evidence; storage generation; recovery result; terminal predicate.
- **False-positive risk:** A local durability domain may be valid if the contract explicitly defines the relevant failure model. Do not impose a stronger quorum than the authorized contract requires.
- **FORMAL:** Check DURABLE is parameterized by failure model/domain and is not a free-standing enum.
- **SOURCE:** Check ACK emission follows required persistence and read-back gates and binds the evidence.
- **RUNNER:** Inject crash/restart at each persistence boundary, replica lag, membership change and stale read-back.
- **HOST:** Requires actual storage/controller/replication durability tests and failure-model evidence.
- **NOT TESTABLE:** If durability domain, failure model and read-back authority are undefined, ACK may be RECEIVED/PROCESSED but not terminal DURABLE proof.

### V10-P07 — Five closure dimensions pass using one reused evidence item that proves only local continuity

**Counterexample:** ACCEPT manifest references a signed checkpoint. The checkpoint proves record integrity and local predecessor continuity. The manifest reuses that same reference under expected-universe, authority and semantic/evidence predicates without separate evidence binding. A schema validator sees all five predicate names and a non-empty evidence list and marks all dimensions complete, although the checkpoint does not enumerate expected writers, prove its issuer's authority, or bind exact subject/operation/output dependencies.

- **Fixture:** Supply one valid local-chain checkpoint; populate all five dimension slots with the same evidence ref; vary missing authority chain, omitted writer, wrong subject/operation and absent output lineage; include empty-vs-missing-vs-unknown.
- **Oracle:** dimension ID/version; predicate ID; required evidence type/schema; evidence ref and scope; subject/operation/epoch binding; authority chain; universe digest; dependency edges; evidence-to-predicate coverage matrix; non-substitution validation result.
- **False-positive risk:** One artifact may legitimately support multiple dimensions if it explicitly contains independently verifiable claims for each. The oracle must test claim-level coverage, not prohibit reference reuse categorically.
- **FORMAL:** Check each dimension has independent predicate and required claim coverage; no dimension is inferred from another's pass.
- **SOURCE:** Check ACCEPT builder validates typed evidence claims against each dimension, not merely non-empty refs or labels.
- **RUNNER:** Reuse one local checkpoint across all slots; omit claims one by one; test unknown/missing/empty and wrong-subject bindings.
- **HOST:** Requires evidence provenance, authority registry and actual output/operation read-back.
- **NOT TESTABLE:** Without a versioned dimension matrix and claim-level evidence manifest, five-dimension closure cannot be verified; ACCEPT is non-accepting.

## 3. Cross-cutting observations

### 3.1 Recursive authority closure

V0.10 correctly states that authority nodes must themselves be validated and that bootstrap anchor provisioning/custody remains open. The residual requirement is a decidable terminal rule: a root is not “valid because no parent is listed”. A valid anchor requires an independently authorized provisioning claim, exact identity/key/scope/epoch and rollback/revocation evidence. Cycles, missing parent and unknown parent must remain distinct outcomes. No root or custody policy is selected here.

### 3.2 Writer universe and canonical head

Keep separate writer membership, record universe, ordering domain/epoch, checkpoint, head commitment and fork-resolution authority. The canonical head must bind the exact writer-membership cut and enumerate all expected branch/checkpoint evidence. No timestamp, arrival-order or max-sequence fallback is justified by this review.

### 3.3 Authority-at-time and reinstatement

Three time dimensions are necessary but not sufficient without authoritative time evidence, interval-boundary/uncertainty semantics and historical registry proof. If evidence cannot distinguish before/at/after a boundary, disposition remains UNKNOWN/non-accepting. Reinstatement must preserve old history while requiring downstream dependency revalidation under the new epoch.

### 3.4 Charge and late evidence

The four operation types must remain distinct:
- SUPPLEMENT: adds evidence, does not silently mutate prior amount.
- CORRECTION: changes recorded measurement under exact correction authority.
- REOPEN: changes settled status under explicit reopen authority/reason/scope.
- REVERSAL: creates a compensating lineage event; does not erase history.

Each needs idempotency identity, prior-entry binding, effective interval, authority-at-time and canonical lineage. This review does not select the policy or numeric semantics.

### 3.5 Five closure dimensions

The five dimensions are not a simple “one after another” ladder; each is a distinct predicate with explicit dependencies. Record integrity may be necessary for a claim but cannot prove universe completeness. Local continuity cannot prove global ordering. Authority closure cannot prove semantic use. Semantic evidence cannot cure an unauthorized source. ACCEPT must enumerate exact claim-level evidence for each required dimension and preserve non-substitution.

## 4. Evidence boundary

| Class | Can establish | Cannot establish by itself |
|---|---|---|
| FORMAL/CONTRACT | Predicate/state-machine decidability and validity of counterexamples | Actual implementation defect or test pass |
| SOURCE | Presence/absence of checks, binding, invalidation and fail-closed paths in inspected source | Real Host durability, registry freshness or native runtime consumption |
| RUNNER | Reproducible behavior for specified commit/fixtures/runtime | Production Host behavior or E3 |
| HOST | Behavior under specified actual OS/storage/registry/runtime fault model | Untested deployments or E3 |
| E3 | Result under separately authorized E3 contract and evidence chain | Cannot be inferred from this review |

No source inspection/tests, Runner, Host or E3 were performed.

## 5. Minimum clarifications before acceptance

1. Define bootstrap-anchor provisioning evidence and recursive termination/cycle/unknown-parent states without choosing the root policy here.
2. Bind writer universe, membership cut, ordering epoch, checkpoints and all competing branches to canonical-head evidence.
3. Define time-evidence class, interval boundary/uncertainty and historical revocation proof; unresolved races remain UNKNOWN.
4. Deliver reinstatement dependency invalidation/revalidation matrix and distinguish historical facts from active authorization.
5. Deliver charge transfer linearization/fencing/recovery oracle; keep IN_DOUBT non-settled; distinguish supplement/correction/reopen/reversal lineage and idempotency.
6. Bind writer invocation/attempt, dependency closure and exact output publication event; make immutable cache reuse explicit.
7. Parameterize DURABLE ACK by authorized failure model/domain and required persistence/read-back evidence.
8. Deliver claim-level Five Closure Dimensions matrix and ACCEPT evidence manifest schema; prohibit dimension inference by label/reference presence alone.
9. Bind compatibility and decision-domain registry updates to authority-at-time, expected universe, supersession and cache invalidation.

## 6. Final assessment

**V0.10: AGREE DIRECTION / SUBSTANTIAL CLOSURE IMPROVEMENT / PARTIAL / NOT ACCEPTED.**

V0.10 addresses the ninth-round findings at the right conceptual level. Remaining issues are not reasons to revert its design; they are proof obligations before any module can be marked EFFECTIVE or an ACCEPT can be issued.

**Core conclusion:** Authority closure must terminate in independently evidenced bootstrap, not a self-labelled root. Canonical head must close the writer universe at an exact cut, not merely select among visible branches. Reinstatement cannot revive stale downstream ACCEPT. Charge transfer must preserve a unique owner or remain explicitly IN_DOUBT and non-settled. Writer proof must bind the exact attempt that published the output. DURABLE ACK must name its failure model and durability domain. Five closure dimensions require claim-level independent evidence, not five labels pointing to one local-chain proof.

## Scope compliance

- Reviewed all V0.10 topics assigned to PARALLAX: provisional ACK/producer finality; charge ownership interval and late meter evidence; read-to-output; five closure dimensions.
- Added seven concrete formal counterexamples with fixture, oracle, false-positive risk, evidence class and NOT TESTABLE.
- Classified V0.10 modules using AGREE/PARTIAL/DISAGREE/UNVERIFIABLE.
- Distinguished FORMAL/SOURCE/RUNNER/HOST/E3; no evidence-class promotion.
- No source inspection/tests, Runner, Host or E3 execution.
- No engineering source, LIHUOAISYS MAIN, PR #185/#186 or other seat branch modified.
- Only this report added to this seat's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No root, owner, policy, primitive, numeric value, precedence, digest grammar or normative vector selected.
- No other seat's tenth-round report read or cited.
- All counterexamples are contract-level models, not observed implementation defects.

**End of PARALLAX Repair Contract V0.10 Tenth Review 001.**