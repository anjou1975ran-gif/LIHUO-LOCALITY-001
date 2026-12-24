# RANACE BETA-1 RC0｜Portable Continuity Contract Candidate V0.1

**Standing:** ENGINEERING CANDIDATE / TEST_FIXTURE_ONLY / NOT RATIFIED / NOT RELEASED.  
**Owner:** NODE-512 / LH-N-140.  
**Authority:** HQ-RANACE-BETA1-ROADMAP-001 V0.1; existing Stage 2 development remit.  
**Cost:** ZERO-NEW-COST / NO-WORK.

## Included
- Versioned CheckpointRecord with payload and record digests, explicit parent reference, quarantine-only import.
- ReceiptEnvelope bound to request and contract digests; canonical body bytes are re-pinned at consumption.
- WorkIndexEntry references an authoritative checkpoint; it embeds no payload/state.
- COPY_EXACT and COPY_OPERATIONAL without causal lineage; SUCCESSION requires causal evidence; DIVERGENCE requires actual state difference and evidence.
- Recovery decision preserves UNKNOWN and never dispatches or creates grants.

## Deliberately not included
- No live Host identity, production grant issuer, external adapter, daemon, background process, or persistent cross-chat store.
- No authority inherited from portable data or receipts.
- Alpha-1.2 candidate runtime, CLI, package builder, README and original tests are vendored verbatim under `runtime/`; source blobs are preserved. No Alpha-1.2 source mutation. It remains TEST_FIXTURE_ONLY and is not promoted to a live Host or production runtime.
- EQ-26-R1 is preserved: SAVE and Portable SAVE are exact COPY; Work Index is same operational work answer with advisory `next` metadata variance, classified COPY_OPERATIONAL. No SUCCESSION or FORK is inferred.
- A cross-layer test file exercises Alpha-1.2 TaskCoordinator against Beta checkpoint/receipt/index/recovery contracts. The experiment mirror contains pinned copies and is run on the public 001 Runner; the private canonical source remains in LIHUOAISYS.
- No full RC0 package or release claim until source/contract integration and 001 clean-run evidence are completed.

## Run locally
```bash
python -m unittest -v test_beta1_contracts.py
cd runtime && python -m unittest discover -v
python -m compileall -q .
```

The tests are deterministic synthetic fixtures. A PASS supports only these reference contracts, not a deployed Runtime or real-world effect.


## EQ-26 relation correction

`COPY` does not require a causal chain. `classify_operational_copy` compares the explicit operational projection (schema, owner, host, constraints, sources, task IDs, task states and effects). Advisory `next` prose is preserved as metadata but does not create SUCCESSION or FORK. Different operational state is not COPY. Full source hashes are never rewritten.
