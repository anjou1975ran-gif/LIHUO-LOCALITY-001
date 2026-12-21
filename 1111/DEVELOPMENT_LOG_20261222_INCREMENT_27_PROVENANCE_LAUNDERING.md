# 1111 Development Increment 27 — Provenance Laundering Prevention

**Date:** 2026-12-22  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-026-provenance-laundering`

## Finding

The prior PerceptionLedger checked whether an actor could access a source event, but DIRECT perception content was not bound to the source policy's canonical claim. This allowed arbitrary rumor text to be relabelled as a direct perception while citing an unrelated visible event.

## Delivered

- Added `CharacterKnowledgeLedger.canonical_claim_for(source_event_id)`.
- DIRECT perception must exactly match the source policy's canonical claim.
- PARTIAL remains available for subjective impressions but retains PARTIAL mode and uncertainty.
- HEARSAY now preserves root_observation_id and the full relay_chain.
- HEARSAY source_actor_id records the origin source actor rather than only the immediate relay.

## Verification

- Workflow: [Run 50882217134](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50882217134)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Existing perception regression tests: **8 PASS**
- New provenance laundering tests: **8 PASS**
- Clean-process walkthrough: PASS
- Rumor-as-DIRECT attempt: BLOCKED.
- Canonical claim/source binding: PASS.
- PARTIAL uncertainty and HEARSAY root/relay preservation: PASS.
- Runtime and Knowledge ledgers unchanged.

## Test correction record

The first runner failed because two legacy tests still labelled free-form paraphrases as DIRECT. Those fixtures were corrected to use the canonical source claim; the subsequent full run passed both eight-test suites. This was a test-fixture mismatch exposed by the stricter contract, not a reason to weaken the provenance check.

## Boundaries

- PARTIAL remains a subjective perception and must not be treated as canonical fact.
- No SAVE persistence, canonical MAIN modification, or deployment.

## Next increment

Walkthrough 027 — incomplete, forged, and cyclic provenance. Validate root observations, parent rumor links, relay chain continuity, and actor ownership. Missing or unverifiable ancestry must remain UNKNOWN/HOLD and never be silently upgraded to an independent source.
