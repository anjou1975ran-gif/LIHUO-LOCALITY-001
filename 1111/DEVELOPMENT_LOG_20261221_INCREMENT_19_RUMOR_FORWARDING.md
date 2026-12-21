# 1111 Development Increment 19 — Controlled Rumor Forwarding

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-018-controlled-rumor-forwarding`

## Delivered

Extended `game_room_v040/character_knowledge.py`.

- InformationRumor now carries parent_rumor_id, relay_chain, hop_count, and transformation_chain.
- Added `CharacterKnowledgeLedger.relay_rumor`.
- Only a rumor actually received by the relay actor may be forwarded.
- Every hop checks the original source policy's explicit relay authorization.
- Exact forwarding preserves the claim and uncertainty.
- Paraphrase/distortion records a new transformation and requires a new uncertainty label.
- Original source event and parent observation remain attached.
- Cycle forwarding is rejected.
- A forwarded rumor never creates a KnowledgeObservation.

## Verification

- Workflow: [Run 50810377564](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50810377564)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Rumor chain: npc-host → npc-companion → player; hop_count=2.
- Original source, parent observation, parent rumor, uncertainty, and transformation history preserved.
- Per-hop authorization and cycle rejection PASS.
- Final recipient held one rumor and no verified fact.
- World Runtime unchanged.

## Boundaries

- Relay permission is still defined by the original source policy; no dynamic delegation or revocation is implemented.
- Corrections and retractions are not yet implemented.
- Rumor ledger remains in-memory only; no SAVE persistence.
- No canonical MAIN modification and no deployment.

## Next increment

Walkthrough 019 — rumor correction, retraction, and downstream notification. A correction must point to the rumor it corrects, preserve the original record, and track which downstream recipients have actually received the correction. No correction may retroactively erase what a character previously heard.
