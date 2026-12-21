# 1111 Development Increment 41 — Banquet Information Flow

**Date:** 2026-12-22  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-040-banquet-information-flow`

## Delivered

Added `game_room_v040/banquet_information_flow_040.py`.

- Public scene facts can be separately observed by explicitly selected characters.
- Private business-dispute facts remain limited to authorized observers.
- Exact relay requires an explicit source-policy relay edge and retains provenance.
- Paraphrase becomes an uncertainty-labelled rumor, never a verified observation.
- Knowledge and relay operations do not mutate World Runtime.

## Verification

- Workflow: [Run 50896135845](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50896135845)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **10 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Host sees private dispute; companion does not.
- Rumor count: 1; rumor not promoted to verified fact.
- Authorized exact relay makes fact visible to recipient with provenance.
- Runtime unchanged; source ledger integrity PASS.
- SAVE: none; MAIN modified: no; deployment: no.

## Test correction

The first Runner exposed a malformed singleton tuple in the fixture's authorized relay edge. The fixture was corrected and the second Runner passed.

## Boundaries

This is a fixed scene fixture, not a complete sensory model, persistent SAVE, or deployed world. Visibility and relay permissions remain explicit policy inputs.

## Next increment

Walkthrough 041 — multi-turn rumor evolution and correction. Test rumor relay chains, uncertainty preservation, authorized correction/retraction notices, and verify that correcting a rumor never deletes the original rumor or mutates canonical World Runtime facts.
