# PARALLAX REPAIR CONTRACT V0.9｜NINTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Baseline:** LIHUOAISYS Issue #161 comments 7884369803 (V0.9) and 7884372355 (ninth-round order).  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing LIHUO-LOCALITY-001 PR #96 branch only.  
**Method:** Contract/formal counterexample analysis. No source tests, Runner, Host, or E3 execution. These are specification-level counterexamples, not claims of observed implementation defects.

## 0. Verdict

**V0.9: AGREE DIRECTION / SUBSTANTIAL CONTRACT IMPROVEMENT / PARTIAL CLOSURE / NOT ACCEPTED.**

V0.9 correctly reframes acceptance around expected-universe closure, canonical chain/head, authority-at-time, snapshot compatibility, complete subject/operation/evidence closure, unknown propagation and total deterministic decisions. It correctly distinguishes local record continuity from global completeness.

Remaining gaps:
1. Expected-universe authority itself needs recursive authority/scope/time/revocation/snapshot closure; otherwise the manifest can outsource self-certification to another unverified manifest.
2. ACK-before-producer-closure needs explicit provisional semantics and invalidation/revalidation when producer set, watermark or marker changes.
3. Issuance, effective and verification times need a deterministic boundary/late-arrival model; clock and retroactive-revocation policy remain open.
4. Charge transfer/recovery needs an explicit owner-cardinality oracle at each effective interval, including ownerless/double-owner after partial commit and restore.
5. Read-event completeness does not prove actual consumption: buffer mutation, transform, speculative prefetch, native/late-bound reads and output dependency must be bound.
6. Compatibility artifacts need their own authority-at-time, scope, revocation and causal-cut closure.
7. Decision totality needs an independently authoritative, versioned input-domain registry; otherwise a parser can coerce future unknown values into an old default and claim the old table is total.

## 1. Module assessment

| V0.9 module | Assessment | Residual question |
|---|---|---|
| Canonical chain closure / expected universe | AGREE / PARTIAL | Is the universe authority independently authorized and recursively closed? |
| RC-20 ordering/head/reinstatement | AGREE / PARTIAL | Are concurrent cut, fork and reinstatement transitions uniquely decidable? |
| Authority-at-time | AGREE / PARTIAL | Are issuance/effective/verification time and late revocation boundaries deterministic? |
| RC-16/21 charge graph/reconciliation | AGREE / PARTIAL | Is owner cardinality unique after every partial commit/restore? |
| RC-17 consumed-byte proof | AGREE / PARTIAL | Does proof bind actual consumption, not merely read events? |
| RC-21 producer/consumer closure | AGREE / PARTIAL | Can an early ACK ever be mistaken for terminal epoch proof? |
| Source universe/snapshot compatibility | AGREE / PARTIAL | Is compatibility proof itself within the same trust closure? |
| Delegation scope algebra | AGREE / PARTIAL | Is the scope/value-domain registry authoritative and versioned? |
| Composite decision totality | AGREE / PARTIAL | Is the full input domain independently fixed, with unknowns preserved? |

## 2. Seven concrete counterexamples

### V9-P01 — Consumer ACK precedes producer closure

**Counterexample:** Consumer C durably ACKs marker M while producer set/cut is not final. Later producer P2 is discovered, a late sequence arrives, or closure M is superseded by M2. If the old ACK is treated as terminal proof for epoch E, the system may clear an epoch whose producer universe was never closed.

- **Fixture:** Create E with initial producer set P1 and marker M; ACK M before closure; then add P2, deliver late sequence, restart producer, supersede/revoke M and issue M2. Replay old ACK and attempt terminal reset.
- **Oracle:** trace/epoch ID; producer-set digest/version; producer cut and closure head; marker ID/version; closure effective time; ACK ID/time/scope/durability; consumer-set version; closure-precondition flag; ACK binding status; terminal/reopen state.
- **False-positive risk:** Early ACK may legitimately mean RECEIVED or PROCESSED. Do not reject the receipt; reject only promotion to terminality before producer closure.
- **FORMAL:** Check whether V0.9 defines ACK-before-closure and marker-supersession transitions.
- **SOURCE:** Check terminal gate binds ACK to exact closed producer head and invalidates stale terminal cache.
- **RUNNER:** Inject early ACK, producer expansion, late arrival, marker supersession, restart and replay.
- **HOST:** Verify actual broker watermark, producer registry, durable ACK store and recovery ordering.
- **NOT TESTABLE:** Without closure finality and old-ACK validity/reopen semantics, early ACK cannot establish terminality.

### V9-P02 — Locally complete producer manifest omits a required producer

**Counterexample:** Manifest M lists P1/P2 and proves their sequences complete. The authoritative producer universe at the relevant cut also includes P3, or the registry snapshot used by M is stale. M is internally signed and continuous but globally incomplete.

- **Fixture:** Authority registry R0={P1,P2,P3}; manifest lists P1/P2. Vary P3 omitted, late-enrolled, revoked at cut, unknown shard, stale registry and registry fork.
- **Oracle:** universe-authority ID/version/scope; effective cut; revocation snapshot; registry canonical head; expected producer-set digest; manifest issuer/delegation; manifest-set digest; omission proof; unknown-shard set; universe-closure result.
- **False-positive risk:** P3 may be outside this epoch's authorized scope. Determine expected membership by exact scope and cut, not mere registry presence.
- **FORMAL:** Check whether universe authority is independent of manifest issuer and recursively validated.
- **SOURCE:** Check validator obtains expected set from authoritative registry/cut, not manifest self-description.
- **RUNNER:** Inject omission, stale registry, late enrollment, unknown shard and missing/empty distinctions.
- **HOST:** Verify registry replication, enrollment pipeline, snapshot freshness and shard enumeration.
- **NOT TESTABLE:** Without an independently authorized exact-cut expected-universe commitment, only LOCAL-CLOSURE is supportable, not GLOBAL-CLOSURE.

### V9-P03 — Partial charge transfer yields ownerless or double-owner state

**Counterexample:** Charge Q transfers A→B. Ledger A records release; ledger B has not committed acceptance. A crash/restore or replica split leaves one view with no owner and another with both A and B effective. Valid signatures and predecessor digests do not prove an atomic ownership transition.

- **Fixture:** Crash after each stage: prepare, A release, B accept, lineage append, cross-ledger commit, checkpoint and snapshot. Add retry, stale replica, replay, restore and late meter evidence.
- **Oracle:** canonical charge ID; lineage head; transfer ID; owner claims; release/accept records; ledger epoch; common commit certificate; effective interval; restore snapshot; fork set; owner cardinality; reconciliation state.
- **False-positive risk:** Historical A then B ownership is valid. Check cardinality within the same effective interval/cut, not across all history.
- **FORMAL:** Check transfer prepare/commit/abort/recovery state table and owner-cardinality invariant.
- **SOURCE:** Check transaction boundary, idempotency/fencing, fork detection and restore reconciliation.
- **RUNNER:** Inject each crash point, split replicas, retries and restores; assert ownerless/double-owner is non-accepting.
- **HOST:** Verify real cross-ledger persistence, failover, backup restore and commit receipts.
- **NOT TESTABLE:** Without linearization point, owner effective interval, common commit proof and fork disposition, charge cannot be declared uniquely owned/settled.

### V9-P04 — Late meter correction has signature but lacks correction authority

**Counterexample:** Settled Q receives correction C signed by a meter submitter who can submit readings but cannot reopen/correct settled charges; alternatively, signer was authorized at event-effective time but is revoked by verification time. Signature-only or current-state-only validation can respectively accept unauthorized correction or incorrectly reject historically valid evidence.

- **Fixture:** After settlement send correction, duplicate correction, wrong-scope signer, retroactive/late revocation, stale revocation snapshot, reordered arrival and reopen retry.
- **Oracle:** charge/lineage head; meter and correction IDs; prior evidence; signer/key; artifact/transition type; scope; issued/effective/verified times; revocation snapshot/head; reopen authority; disposition; new lineage head.
- **False-positive risk:** Whether later revocation retroactively invalidates prior evidence is a policy decision; preserve UNKNOWN/REVIEW until authority resolves it.
- **FORMAL:** Check separate submission/correction/reopen authority and three-time semantics.
- **SOURCE:** Check exact scope/type/transition validation and revocation-at-time/stale-snapshot gate.
- **RUNNER:** Test late correction, replay, scope mismatch, revocation arrival and settlement reopen.
- **HOST:** Verify key/registry/revocation distribution, meter provenance and ledger persistence.
- **NOT TESTABLE:** Without correction authority, effective-time and revocation semantics, correction must not alter canonical charge graph.

### V9-P05 — Complete read log does not prove actual consumed bytes

**Counterexample:** Writer logs every capture range and digest. After read, a buffer is overwritten/reused, transformed, or supplemented by a late plugin/native read; output depends on bytes not represented by the attested read set. Read-event completeness is therefore not actual-consumption completeness.

- **Fixture:** Read all ranges; then inject buffer mutation/alias overwrite/reuse, transform/decompression, discarded speculative prefetch, late plugin/native read; generate output and compare declared/read/consumed dependencies.
- **Oracle:** invocation/capture identity; read event sequence and range commitments; buffer identity/lifetime/mutation epoch; transform identity; dependency-edge set; actual-consumption commitment; output digest/lineage; late dependency set; attestation and result.
- **False-positive risk:** Valid writers may transform or use only selected ranges. Prove complete input dependencies and transform identity, not byte-for-byte output equality.
- **FORMAL:** Check distinction among read set, buffer state, transform inputs, actual consumed set and output lineage.
- **SOURCE:** Check buffer ownership, native/plugin read paths, transform provenance and dependency instrumentation.
- **RUNNER:** Inject mutation, alias/reuse, transform, prefetch and late dependency; ensure read-set is not automatically equated with consumed-set.
- **HOST:** Verify actual runtime/native/shared-memory/loader/storage consumption evidence.
- **NOT TESTABLE:** If each output dependency cannot be traced to attested bytes or an identified transform, actual-consumption proof is NOT TESTABLE; no preflight ACCEPT inheritance.

### V9-P06 — Snapshot compatibility proof is itself stale or unauthorized

**Counterexample:** Root, delegation, revocation and policy snapshots are individually signed. Compatibility artifact K claims they are coherent, but K's issuer lacks scope, is revoked at K's effective time, or K predates a superseding transition. Checking only signatures accepts a compatibility relation that is not inside the same trust closure.

- **Fixture:** Build valid snapshots at different epochs/cuts; issue K; vary issuer scope mismatch, stale K, revocation, supersession, rollback, causal cycle and competing K fork.
- **Oracle:** snapshot IDs/epochs/heads; K ID/version/digest; issuer authority chain/scope; issued/effective/verified times; revocation snapshot; causal cut; supersession/fork relation; closure result.
- **False-positive risk:** Different epochs can be compatible under an authorized bridge; the counterexample targets an untrusted/incomplete bridge, not epoch difference itself.
- **FORMAL:** Check compatibility artifact is validated like every other trust-graph node.
- **SOURCE:** Check recursive issuer/scope/revocation/causal-cut validation.
- **RUNNER:** Test stale/unauthorized K, epoch mismatch, rollback, fork, revocation and causal cycle.
- **HOST:** Verify snapshot distribution, cache freshness, registry replication and rollback protection.
- **NOT TESTABLE:** Without authority-at-time and causal closure for K, cross-snapshot trust graph cannot be accepted.

### V9-P07 — Decision table is total only after unknown input is coerced to a known default

**Counterexample:** Decision table D covers all enumerated S1 values. S2 introduces UNKNOWN_SHARD or a new evidence/scope kind; old parser coerces it to EMPTY/OPTIONAL/default/zero. D remains deterministic over the coerced values but is not total over the actual input domain and may ACCEPT.

- **Fixture:** S1/S2 schemas; inject unknown enum/field, missing/null/empty, unknown shard, new scope/evidence kind, unit mismatch, parser downgrade, cache reuse and mixed-version retry.
- **Oracle:** input schema/domain registry IDs and digests; raw input commitment; parsed typed state; unknown-field set; coercion event; parser version; exact decision tuple; table version; result/fallback; monotonicity result.
- **False-positive risk:** Explicit versioned aliases/normalization may be valid; unknown/missing must not silently become empty/optional/zero.
- **FORMAL:** Check input domain is authoritatively versioned and UNKNOWN remains typed.
- **SOURCE:** Check parser fail-closed behavior, enum defaults, unknown-field handling and cache key.
- **RUNNER:** Exhaust declared domains; inject future enums, missing/empty/unknown, mixed schema and retries.
- **HOST:** Verify deployment version skew, rolling upgrades, cache invalidation and schema negotiation.
- **NOT TESTABLE:** Without authoritative input-domain registry and parser unknown-state semantics, totality/determinism is NOT TESTABLE; unlisted combinations remain non-accepting.

## 3. Local continuity is not global closure

These are distinct claims and must not be collapsed:

1. **Record integrity:** one record's payload/signature/digest is valid.
2. **Local chain continuity:** received records connect through predecessor/head.
3. **Expected-universe closure:** every required producer/source/shard/edge is enumerated under an authoritative exact cut.
4. **Authority closure:** the universe-defining and transition-signing authorities are valid for exact scope/effective interval and revocation snapshot.
5. **Semantic/evidence closure:** subject, operation, resource, actual bytes, consumer obligations, charge entries and output dependencies are all covered.

Local continuity supports only item 2. It does not entail items 3–5.

## 4. Authority-at-time

| Time | Required question | Failure mode |
|---|---|---|
| Issuance | Was signer authorized for exact artifact/type/scope when issued? | Valid signature mistaken for valid authority. |
| Effective interval | Was authority/delegation/revocation valid when transition took effect? | Current authority projected backwards; retroactivity silently assumed. |
| Verification | Is verifier's registry/revocation/snapshot fresh and compatible? | Stale cache accepts revoked signer or later revocation is incorrectly applied retroactively. |

Oracle should bind exact artifact/transition, issuer/key, scope, delegation chain, issued time, effective interval, verified time, registry head, revocation snapshot and time-source evidence. This does not select a clock or retroactivity policy.

## 5. Evidence boundary

| Class | Supports | Does not prove by itself |
|---|---|---|
| FORMAL/CONTRACT | Closure/state/authority/decision decidability; validity of counterexample | Implementation defect or passing test |
| SOURCE | Presence of validation, gates, unknown propagation and enforcement paths | Actual Host durability, registry freshness or native consumed bytes |
| RUNNER | Reproducible behavior for specified commit/fixture/runtime | Real Host/storage/replica/loader behavior or E3 |
| HOST | Behavior of tested Host/OS/storage/process/registry/loader | Untested environments, complete source universe or E3 |
| E3 | Result under formal E3 acceptance contract and authorized independent evidence chain | Cannot be inferred from a single SOURCE/RUNNER/HOST result |

No source inspection/tests, Runner, Host or E3 were executed in this review.

## 6. Minimum contract clarifications

1. Define ACK-before-closure as provisional/receipt-only; specify marker supersession, old ACK validity and epoch reopen.
2. Bind expected producer/source/shard universe to an independent authority commitment with recursive scope/time/revocation/snapshot validation.
3. Define charge transfer prepare/release/accept/commit/abort/recovery and owner cardinality per effective interval.
4. Separate meter submission, correction, reopen and reversal authority; retain issuance/effective/verification times.
5. Bind actual consumption to read bytes, buffer state, transforms, late/native dependencies and output causal graph.
6. Validate compatibility artifacts' issuer authority, scope, effective interval, revocation, causal cut and supersession.
7. Bind decision table to an authoritative versioned input-domain registry; unknown schema/enum must not coerce to default.
8. Test monotonic safety: adding conflict, revocation, missing, stale, unknown or fork evidence must not turn non-accepting into ACCEPT, unless a responsible policy authority explicitly decides otherwise.
9. Distinguish LOCAL-CLOSURE, EXPECTED-UNIVERSE-CLOSURE, AUTHORITY-CLOSURE and SEMANTIC/EVIDENCE-CLOSURE.

No policy, owner, clock primitive, retroactive-revocation rule, reconciliation priority, resource value/unit, proof primitive, quorum, compatibility policy, decision precedence, root/key custody, digest grammar or normative vector is selected by this review.

## 7. Final assessment

**V0.9 overall: AGREE DIRECTION / SUBSTANTIAL CONTRACT IMPROVEMENT / PARTIAL CLOSURE / NOT ACCEPTED.**

- Chain closure: AGREE / PARTIAL.
- RC-20 ordering/head/reinstatement: AGREE / PARTIAL.
- Authority-at-time: AGREE / PARTIAL.
- Charge graph/ownership/restore: AGREE / PARTIAL.
- Late correction authority: AGREE / PARTIAL.
- RC-17 actual consumed-byte proof: AGREE / PARTIAL.
- RC-21 producer/consumer closure: AGREE / PARTIAL.
- Source universe/snapshot compatibility: AGREE / PARTIAL.
- Delegation scope algebra: AGREE / PARTIAL.
- Composite decision totality/determinism/monotonic safety: AGREE / PARTIAL.

**Conclusions:**

> Local chain continuity does not prove expected-universe completeness. The authority defining that universe must itself be closed for scope, time and snapshot.

> A consumer ACK before producer closure may be a valid receipt, but cannot establish terminality. If producer closure changes, old ACK validity must be re-evaluated.

> Charge graph must have one effective owner per ownership interval. Partial transfer and restore cannot leave ownerless or double-owner state while still ACCEPT.

> A complete read log is not a complete consumed-byte proof. Read, buffer mutation, transform/dependency, actual consumption and output lineage must form one verifiable closure.

> Compatibility artifacts and decision tables are themselves trust-graph nodes; neither is exempt from authority-at-time and expected-universe closure.

## Scope compliance

- Reviewed RC-21 producer sequence closure, producer set/cut, watermark, late arrival, consumer ACK ordering, membership, durability and terminal predicate.
- Reviewed RC-16/21 canonical charge graph, partial commit/fork/restore, late correction, ownerless/double-owner.
- Reviewed resource quantity kind, unit, interval, scope, operator, capacity/debit, peak/cumulative.
- Reviewed RC-17 per-read ranges, actual consumed bytes, buffer mutation/ABA/reuse, late plugin/native dependency and output lineage.
- Checked expected-universe/chain closure, authority-at-time, snapshot compatibility and unknown propagation.
- Seven formal counterexamples, each with fixture, oracle, false-positive risk, evidence class and NOT TESTABLE.
- Classified modules using AGREE/PARTIAL/DISAGREE/UNVERIFIABLE.
- Distinguished FORMAL/SOURCE/RUNNER/HOST/E3; no evidence-class promotion.
- No source tests, Runner, Host or E3 execution.
- No engineering source, LIHUOAISYS MAIN, PR #185/#186 or other seat's branch modified.
- Only this report added to this seat's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No policy, owner, primitive, root, numeric value, digest grammar or normative vector selected.
- No other seat's unsubmitted ninth-round report read or cited.
- Counterexamples are formal contract analysis, not observed implementation defects.

**End of PARALLAX Repair Contract V0.9 Ninth Review 001.**