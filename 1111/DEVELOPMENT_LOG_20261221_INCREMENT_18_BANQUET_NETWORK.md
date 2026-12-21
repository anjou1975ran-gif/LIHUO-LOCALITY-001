# 1111 Development Increment 18 — Banquet Information Network

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-017-banquet-information-network`

## Delivered

Added `game_room_v040/banquet_information_network.py`.

- Per-character information states: VERIFIED, RUMOR_ONLY, NO_ACCESS.
- Snapshots retain observation IDs, rumor IDs, relay sources, and uncertainty labels.
- Candidate relay routes are represented separately from actual deliveries.
- Private business information remains restricted to authorized observers.
- Snapshot is read-only and does not mutate the knowledge ledger or World Runtime.

## Verification

- Workflow: [Run 50810077159](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50810077159)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Public fact chain: npc-host → npc-companion → player; npc-senior-guest had no access.
- Private business dispute: only npc-host and npc-senior-guest had access.
- npc-companion held both a verified public fact and a separate uncertain rumor without conflating them.
- Unauthorized private relay rejected.
- Rumor-only recipient could not use the fact-only relay mechanism to forward a rumor.
- World Runtime remained version 2; no event mutations.

## Boundaries

- Rumor forwarding is not implemented; the current ledger only relays from verified observations. This is an explicit protocol gap, not a behavior to bypass.
- The snapshot reports current actor-owned ledger state, not a universal view of the scene.
- No SAVE persistence, canonical MAIN modification, or deployment.

## Next increment

Walkthrough 018 — controlled rumor forwarding and provenance preservation. Design an explicit rumor-to-rumor relay chain that preserves original source, each intermediary, transformation history, uncertainty, authorization at every hop, and correction/retraction links. A forwarded rumor must never become a verified fact merely because it has been repeated.
