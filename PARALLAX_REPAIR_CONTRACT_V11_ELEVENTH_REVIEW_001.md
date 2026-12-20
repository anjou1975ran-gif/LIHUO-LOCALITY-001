# PARALLAX｜REPAIR CONTRACT V0.11｜ELEVENTH REVIEW 001

**Seat:** LH-N-120｜PARALLAX  
**Baseline:** LIHUOAISYS Issue #161 comments 7884653604 (V0.11) and 7884656246 (eleventh-round order).  
**Authority:** REVIEW ONLY / NO IMPLEMENTATION AUTHORITY / NO SOURCE MODIFICATION.  
**Placement:** Existing PR #96 branch only.  
**Method:** Targeted formal/contract review of RC-21, RC-16, RC-17, actual-consumption lineage and Five Closure Dimensions. No engineering source inspection/tests, Runner, Host or E3 execution.

## 0. Executive verdict

**V0.11: AGREE DIRECTION / MATERIAL CONTRACT IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

V0.11 closes several conceptual gaps from V0.10 by requiring attempt identity, actual consumed-byte commitment, output publication lineage, failure-model-bound DURABLE ACK, independent five-dimension predicates and same-claim joins. These are necessary improvements. They are not yet sufficient acceptance criteria: the contract lists evidence fields and artifact deliverables, but does not yet fully define their authoritative production, completeness, atomic binding, conflict behavior, or failure mapping.

Targeted module dispositions:

| V0.11 module | Disposition | Reason |
|---|---|---|
| RC-21 DURABLE ACK | AGREE direction / PARTIAL | Failure model and recovery/read-back are named; model completeness, commit-to-read-back binding, producer/consumer cut and provisional-to-terminal transition remain open |
| RC-16 transfer/ownership interval | AGREE direction / PARTIAL | States are distinguished; globally unique transfer linearization, partial multi-ledger commit and recovery/fencing oracle remain open |
| RC-17 attempt-scoped proof | AGREE direction / PARTIAL | Attempt and output identities are required; actual-consumption coverage, hidden dependency completeness and retry equivalence remain unproved |
| Prefetch/cache/transform/native/plugin/buffer | AGREE direction / PARTIAL | Named as dependencies; no authoritative mechanism yet proves complete capture of all consumed inputs and execution paths |
| Five independent predicates/same-claim join | AGREE direction / PARTIAL | Exact claim binding is required; join authority, canonical identity derivation, epoch/head consistency and evidence independence remain open |

## 1. V11-P01 — DURABLE ACK: a declared failure model is incomplete or the recovery proof is not bound to the acknowledged commit

**Counterexample:** A consumer declares a failure model F and durability domain D. It receives a commit receipt R for generation G, emits DURABLE ACK A, and later performs a successful read-back. But R, A and read-back refer to different transaction/attempt or generation after a retry, compaction, membership change or restore. Alternatively, F covers process restart but not the storage/controller/replica failure that actually invalidates the write. Each artifact is individually valid; their chain does not prove that the exact acknowledged terminal marker survived the declared failure model.

- **Fixture:** Create two commits G1/G2 for the same trace marker; delay/reorder receipt and ACK; crash between local flush, replication and metadata publication; restore an older generation; change consumer membership cut; replay an ACK from an earlier attempt; perform read-back through a stale replica; declare F that omits the injected failure class.
- **Oracle:** trace/loss epoch/terminal marker/watermark; consumer identity and membership-cut version; ACK operation and attempt IDs; failure-model ID/version and covered fault set; durability-domain identity; commit transaction/generation; receipt ID; storage/replication generation; recovery event; read-back source/generation/content; producer closure state; terminal predicate and evidence edges.
- **False-positive risk:** A deliberately narrow failure model can be valid if it is explicitly authorized and the claim is limited to that model. Do not require an unstated stronger model. The oracle must reject mismatch between claimed and tested model, not impose an arbitrary universal model.
- **FORMAL:** Check that DURABLE is a relation among the exact marker, consumer cut, commit, failure model, recovery event and read-back—not a standalone level or a set of non-empty fields. Missing/unknown fault coverage is non-accepting.
- **SOURCE:** Inspect whether ACK generation binds exact transaction/attempt/generation and whether producer closure is a required predecessor for terminal ACK.
- **RUNNER:** Crash at each persistence boundary; stale replica read-back; ACK replay; generation mismatch; membership-cut change; partial producer closure. Verify provisional receipt never becomes terminal by timeout or arrival order.
- **HOST:** Requires the real storage/replication failure domain, restart/recovery behavior and independent read-back source to be tested against the declared model.
- **NOT TESTABLE:** If the failure model's authority/scope, storage-domain boundary, or exact commit-to-recovery-to-read-back linkage is not specified, DURABLE is NOT TESTABLE. ACK-before-producer-sequence/late-arrival/consumer-obligation closure remains provisional and cannot satisfy terminal acceptance.

## 2. V11-P02 — RC-16 transfer: each ledger is locally committed but no single global linearization point proves unique ownership

**Counterexample:** Charge C transfers A→B across ledger LA and LB. LA persists RELEASED and LB persists ACCEPTED, but the shared commit proof is delayed or lost. A retry after crash creates a second transfer identity or replays a stale owner snapshot. One projection sees A's old interval closed; another sees B's new interval open; a third sees IN_DOUBT. If downstream correction/settlement reads only one ledger's latest local state, it may accept ownerless or double-owner state although every local record is signed and append-only.

- **Fixture:** Crash after each transfer phase (prepare/release/accept/commit); partial write to LA/LB; restore one ledger to an earlier snapshot; duplicate/reorder transfer messages; retry with same and different operation IDs; split replicas; submit late meter correction while transfer is IN_DOUBT; query ownership from each replica before/after reconciliation.
- **Oracle:** canonical charge/lineage ID; transfer operation ID and retry lineage; from/to owner; authority and membership snapshots; all phase records; globally authoritative linearization/commit proof; ledger epochs and heads; owner interval boundaries; recovery/fencing token; late-correction authority and effective interval; owner cardinality at every claimed interval; settlement eligibility.
- **False-positive risk:** V0.11 permits a non-accepting IN_DOUBT gap. Such a gap is not itself a defect if no settlement/ownership-dependent action treats it as settled or ownerless. A historical owner interval may remain as history without being current authority.
- **FORMAL:** Check that RELEASED, ACCEPTED and COMMITTED are not interchangeable; no local latest-state rule creates global ownership; retries are idempotently linked to one operation or explicitly distinct authorized operations; correction authority is checked at its effective time and scope.
- **SOURCE:** Inspect transfer state machine, cross-ledger commit/fencing, retry identity, ownership projection and correction authorization.
- **RUNNER:** Inject every crash cut, restore stale ledger, duplicate/replay phases, concurrent correction and settlement; assert exactly one owner for committed intervals or explicit non-accepting IN_DOUBT, never ownerless-settled/double-owner ACCEPT.
- **HOST:** Requires actual cross-ledger persistence, replication, recovery, fencing and downstream projection read-back.
- **NOT TESTABLE:** Without an authorized global linearization/commit authority and recovery/fencing oracle, current ownership and late-correction eligibility are NOT TESTABLE; local ledger order cannot resolve them.

## 3. V11-P03 — RC-17 attempt proof: an attested read set is not necessarily the complete set of bytes and dependencies actually consumed

**Counterexample:** Attempt I2 has a unique identity and publishes output O2. Its proof references an I2 read log and consumed-byte commitment. However, a native extension, plugin, memory-mapped region, reused buffer, prefetch worker, cache, transform or dynamic dependency supplies bytes that were not included in the commitment—or a dependency is read after the logged capture window. I2's proof is correctly scoped to I2 but incomplete. Thus V0.11's attempt scoping prevents I1→I2 substitution, yet does not alone establish actual-consumption completeness.

- **Fixture:** I1 fails after prefetch; I2 reuses a buffer populated before its capture boundary; a plugin performs a late read; native code accesses memory-mapped data outside instrumented API; transform reads hidden configuration; cache returns a value from a prior epoch; asynchronous worker supplies bytes after the attested interval; publish O2 before all dependency workers join.
- **Oracle:** attempt ID; process/thread/task and dependency identities; capture boundary; source and buffer generations; exact read ranges/order; actual consumed-byte commitment; cache/prefetch provenance; transform/native/plugin identities and versions; dynamic configuration; asynchronous task completion; output identity/digest; publication event; causal dependency graph; attester coverage statement and excluded paths.
- **False-positive risk:** A valid content-addressed immutable input may be reused across attempts if the equivalence contract explicitly binds exact bytes, generation, source authority and relevant transform/configuration. The test must not demand reread of unchanged immutable content; it must reject unproven equivalence or hidden dependencies.
- **FORMAL:** Check that every input capable of influencing O2 is either in the attempt's dependency closure or explicitly proven irrelevant under the declared semantics. A read log or self-report is not complete merely because all logged reads are hashed.
- **SOURCE:** Inspect all input paths, buffer/cache APIs, plugin/native boundaries, async work joins and output publication gate; verify uninstrumented paths fail closed or are explicitly covered.
- **RUNNER:** Use adversarial fixtures for late reads, cache generation mismatch, buffer reuse, native/plugin reads, async races, transform config changes and publication-before-join. Assert the exact published output maps to one complete attempt closure.
- **HOST:** Requires runtime/OS-level observation of actual memory, file, IPC, plugin/native and asynchronous consumption, plus durable publication receipt.
- **NOT TESTABLE:** If the contract cannot enumerate or instrument all output-influencing consumption paths, attempt-scoped proof is NOT TESTABLE; I2 identity alone is not evidence of complete causal input capture.

## 4. V11-P04 — Five Closure Dimensions: five independently passing proofs can still be joined across incompatible claim snapshots

**Counterexample:** Five dimension proofs each carry a canonical claim identity string, but their identity is copied from a caller-supplied label rather than derived from an authoritative canonical claim object. Record Integrity is for payload P1; Local Continuity for head H1; Expected-Universe Closure for membership cut M2; Authority Closure for epoch E2; Semantic/Evidence Closure for output O2 from attempt I2. A join implementation compares only the shared label and reports ACCEPT. Each predicate passed its own local test, but they do not prove one coherent claim at one compatible cut/head/epoch/output.

- **Fixture:** Keep claim label constant while varying payload/version, operation, subject, resource, membership cut, authority epoch, canonical head, schema/policy version, attempt and output. Add one valid proof per dimension but deliberately mix epochs/cuts; replay an old proof after reinstatement; swap output identity; use a proof whose dependency manifest omits one cross-dimension edge.
- **Oracle:** authoritative canonical claim object and derivation authority; exact subject/operation/resource; payload/version/digest; membership cut; authority epoch and historical snapshot; canonical head; policy/schema version; attempt/output publication identity; dependency manifest; each dimension's predicate/version/evidence authority; join edge validation; conflict and failure disposition.
- **False-positive risk:** Evidence can be produced at different times or by different authorities and still join if an explicit compatibility/causal relation proves it refers to the same canonical claim and allowed snapshot. Do not require identical timestamps or identical producer; require proven identity and compatibility.
- **FORMAL:** Check the join derives claim identity from authoritative fields, validates each field and cross-dimension edge, and rejects missing, mismatched, stale, revoked, mixed-epoch or unknown dependencies. Five booleans or five repeated caller labels are insufficient.
- **SOURCE:** Inspect canonical-claim construction, evidence schema validation, join implementation, epoch/head compatibility checks and ACCEPT publication.
- **RUNNER:** Permute proofs across claims, payloads, epochs, heads, attempts and output IDs; mutate one field at a time; test stale/revoked proofs and omitted dependency edges. Verify only a fully coherent same-claim join can ACCEPT.
- **HOST:** Requires authoritative claim registry, evidence provenance, canonical-head/epoch read-back and actual output publication binding.
- **NOT TESTABLE:** If canonical claim identity derivation, cross-dimension compatibility relation or evidence authority is not defined, five-dimension join is NOT TESTABLE and ACCEPT remains non-accepting.

## 5. V11-P05 — Provisional ACK and producer closure: timeout or consumer completion can silently promote an incomplete trace

**Counterexample:** Consumer has processed the currently visible sequence range and emits a provisional ACK. Producer later appends a delayed record within the same logical loss epoch, or a producer partition/sequence is discovered after the consumer's membership cut. A timeout or "all currently known consumers ACKed" condition promotes the earlier ACK to terminal, even though producer sequence closure or late-arrival closure was never proven. The ACK's own durability may be valid; the trace is incomplete.

- **Fixture:** Delay one producer sequence; add late record after ACK; enroll or restore a producer under the same epoch; partition and merge writer branches; remove a consumer with outstanding obligation; replay terminal marker before producer watermark finality; timeout with missing shard.
- **Oracle:** producer universe and membership cut; sequence/partition ranges; terminal marker/watermark authority; late-arrival closure proof; consumer obligation universe; provisional ACK identity/level; producer closure event; transition authority; final terminal predicate and missing/unknown state.
- **False-positive risk:** A producer may be validly excluded if an authorized membership/epoch cut proves it was outside the trace's expected universe. The oracle must use the exact expected universe, not current membership.
- **FORMAL:** Check provisional ACK cannot become terminal through timeout, arrival order, consumer count or empty-current-set. Promotion requires explicit producer sequence closure, late-arrival closure and consumer obligation closure under the same claim/cut.
- **SOURCE:** Inspect terminal state transition and ensure all closure proofs are required inputs rather than optional metadata.
- **RUNNER:** Delay producers, append late sequences, partition/merge branches, remove/restore consumers and trigger timeout; assert non-accepting until all closure predicates are proven.
- **HOST:** Requires actual producer registry, sequence durability, partition recovery and consumer obligation read-back.
- **NOT TESTABLE:** If expected producer universe, closure authority or late-arrival finality is unresolved, terminal ACK/trace completion is NOT TESTABLE regardless of a valid durable consumer write.

## 6. Cross-cutting findings and required clarifications

1. **Evidence production authority:** V0.11 specifies many evidence fields but does not always specify who is authorized to produce each field or how producer identity, runtime, key custody and evidence source are independently established. A self-attested oracle output cannot validate its own trust.
2. **Atomic binding:** Commit receipt, ACK, recovery/read-back, transfer phases, attempt proof and output publication must be linked by exact operation/attempt/generation identities. Similar labels or matching payload digests alone do not establish causal ordering.
3. **Completeness vs integrity:** Hashing every observed read or every supplied dimension proof proves integrity of the observed set, not that the set is complete. Completeness needs an authoritative universe/coverage argument.
4. **Unknown propagation:** Missing, unknown, empty, timeout, resource limit, stale, revoked and unsupported must remain distinct where they have different meanings. None may silently map to success, empty obligations or a terminal state.
5. **Claim join:** Same-claim identity must be authoritative and include all claim-defining dimensions; compatibility across different evidence snapshots must be explicit, not inferred from a shared display ID.

## 7. Minimum acceptance conditions

- RC-21: authorized failure-model schema; exact fault coverage; exact commit/receipt/ACK/recovery/read-back binding; producer sequence, late-arrival and consumer obligation closure before terminality.
- RC-16: globally authoritative transfer linearization and commit proof; operation/retry identity; cross-ledger recovery/fencing; owner cardinality and IN_DOUBT non-settlement; correction authority/lineage.
- RC-17: complete output-influencing dependency universe; attempt-scoped actual-consumption coverage across cache/prefetch/transform/native/plugin/buffer/async paths; exact output publication binding; explicit immutable reuse equivalence.
- Five dimensions: independent versioned predicates and evidence authority; authoritative canonical claim derivation; same subject/operation/payload/epoch/cut/head/attempt/output join; explicit compatibility and failure mapping.
- All modules: FORMAL/SOURCE/RUNNER/HOST/E3 evidence classes remain separate; no result is promoted without its own evidence.

## 8. Evidence boundary and scope compliance

- This is FORMAL/CONTRACT review only. The five counterexamples are modeled failure paths, not observed implementation defects.
- No engineering source inspection or source modification.
- No Runner, Host or E3 execution.
- No PR #185/#186, LIHUOAISYS MAIN, or other seat branch changed.
- Only this report is added to this seat's existing PR #96 branch.
- No merge/deploy/Core/Host integration; no Issue/PR closed.
- No root, owner, policy, primitive, numeric value, precedence, time mechanism, digest grammar or normative vector selected.
- No other seat's eleventh-round report read or cited.
- PR #96 remains OPEN / DRAFT / NOT MERGED.

## 9. Final assessment

**V0.11: AGREE DIRECTION / MATERIAL CONTRACT IMPROVEMENT / PARTIAL / NOT ACCEPTED / NOT READY TO FREEZE.**

The key distinction is that V0.11 has improved the *shape* of proof but has not yet demonstrated the *completeness and authority* of proof production. DURABLE must bind the exact commit to a declared and tested failure model plus recovery/read-back. Transfer state must be globally linearized or remain IN_DOUBT. Attempt identity must be paired with complete actual-consumption coverage and the exact published output. Five independent predicates must join through an authoritative canonical claim, not a repeated label. A provisional ACK cannot become terminal until producer, late-arrival and consumer obligations are closed.

**End of PARALLAX Repair Contract V0.11 Eleventh Review 001.**