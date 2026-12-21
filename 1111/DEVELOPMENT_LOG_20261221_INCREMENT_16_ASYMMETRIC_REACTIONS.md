# 1111 Development Increment 16 — Asymmetric Knowledge and Reactions

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-015-asymmetric-knowledge-reactions`

## Delivered

Added `game_room_v040/social_reactions.py`.

- Reaction planning reads only the current actor's own knowledge and rumor ledger.
- Directly known facts permit acknowledge, follow-up, or silence options.
- Rumor-only access permits discreet verification, seeking the source, or silence; it never permits treating the rumor as verified fact.
- No-access characters receive no event-specific reaction candidates.
- Plans retain observation IDs, rumor IDs, and uncertainty labels.
- Planning is read-only; it does not execute actions or mutate World Runtime.

## Verification

- Workflow: [Run 50807877667](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50807877667)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Three characters had three different access states for the same event:
  - npc-host: KNOWN_FACT
  - npc-companion: RUMOR_ONLY
  - npc-senior-guest: NO_ACCESS
- Rumor remained a rumor; World Runtime unchanged.

## Boundaries

- Reaction options are candidates only; no NPC policy or autonomous action is executed.
- This prototype consumes the existing knowledge/rumor ledger and does not persist SAVE data.
- No canonical MAIN modification and no deployment.

## Next increment

Walkthrough 016 — relationship memory revision after interaction. An accepted, declined, ignored, or countered interaction may influence an actor's relationship assessment, but updates must be actor-local, evidence-backed, versioned, and uncertainty-preserving. One event must not turn into a permanent trust or hostility flag.
