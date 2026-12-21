# 1111 Development Increment 08 — Controlled Information Relay

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-007-controlled-information-relay`

## Delivered

Extended `game_room_v040/character_knowledge.py` with explicit information relay and rumor provenance.

- Source policies may authorize exact relay actor → recipient pairs.
- A relay actor must already hold the fact in their own knowledge view.
- Exact relay preserves the canonical claim, original World Runtime event, relay actor, and parent observation ID.
- Multi-hop relays retain the complete parent-observation chain.
- Unauthorized forwarding is rejected.
- Paraphrase/distortion is recorded as a separate InformationRumor with original source, relay actor, recipient, parent observation, transformed claim, transformation type, and uncertainty label.
- Rumors are not promoted to verified knowledge.
- The knowledge/relay layer does not mutate World Runtime.

## Verification

- Workflow: [Run 50802947672](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50802947672)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **7 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Exact relay chain: host → companion → player; source and parent chain preserved.
- Private relay without explicit grant: BLOCKED.
- Paraphrase: recorded as rumor, not verified fact.
- World Runtime event ledger unchanged.

## Boundaries

- Relay authorization is explicit per source event; policy author correctness remains an upstream responsibility.
- Rumors are recorded separately but are not yet eligible as evidence for belief formation or onward rumor relay.
- No persistence/SAVE integration; no canonical MAIN modification; no deployment.

## Next increment

Walkthrough 008 — perception and source reliability. Distinguish direct observation, hearsay, partial perception, and inference; allow beliefs to be revised by later evidence without mutating the original world event or deleting prior belief history.
