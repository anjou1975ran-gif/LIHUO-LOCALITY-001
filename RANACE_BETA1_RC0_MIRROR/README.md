# RANACE BETA-1 RC0｜Portable Continuity Contract Candidate V0.1

**Standing:** ENGINEERING CANDIDATE / TEST_FIXTURE_ONLY / NOT RATIFIED / NOT RELEASED.  
**Owner:** NODE-512 / LH-N-140.  
**Authority:** HQ-RANACE-BETA1-ROADMAP-001 V0.1; existing Stage 2 development remit.  
**Cost:** ZERO-NEW-COST / NO-WORK.

## Included
- Versioned CheckpointRecord with payload and record digests, explicit parent reference, quarantine-only import.
- ReceiptEnvelope bound to request and contract digests; canonical body bytes are re-pinned at consumption.
- WorkIndexEntry references an authoritative checkpoint; it embeds no payload/state.
- COPY / SUCCESSION / DIVERGENCE classification with conservative HOLD when causal or readback evidence is absent.
- Recovery decision preserves UNKNOWN and never dispatches or creates grants.

## Deliberately not included
- No live Host identity, production grant issuer, external adapter, daemon, background process, or persistent cross-chat store.
- No authority inherited from portable data or receipts.
- Alpha-1.2 candidate runtime, CLI, package builder, README and original tests are vendored verbatim under `runtime/`; source blobs are preserved. No Alpha-1.2 source mutation. It remains TEST_FIXTURE_ONLY and is not promoted to a live Host or production runtime.
- No claim that EQ-26-R1 proves succession or fork: its own evidence marks lineage NOT_ESTABLISHED and fork NOT_PROVEN.
- A cross-layer test file now exercises Alpha-1.2 TaskCoordinator against Beta checkpoint/receipt/index/recovery contracts. It is authored but not yet executed; 001 Runner access is HOLD because the public runner token cannot read the private LIHUOAISYS repository, and the private repository Actions job had no runner assigned.
- No full RC0 package or release claim until source/contract integration and 001 clean-run evidence are completed.

## Run locally
```bash
python -m unittest -v test_beta1_contracts.py
cd runtime && python -m unittest discover -v
python -m compileall -q .
```

The tests are deterministic synthetic fixtures. A PASS supports only these reference contracts, not a deployed Runtime or real-world effect.
