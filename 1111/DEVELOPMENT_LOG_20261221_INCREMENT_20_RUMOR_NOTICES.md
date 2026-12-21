# 1111 Development Increment 20 — Rumor Corrections and Retractions

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-019-rumor-corrections-retractions`

## Delivered

Extended `game_room_v040/character_knowledge.py`.

- Added RumorNoticeType: CORRECT and RETRACT.
- Added append-only RumorNotice records with target rumor, issuer, correction/retraction content, explanation, source event, parent notice, and notice chain.
- Initial correction/retraction requires a verified source observation and explicit source-policy relay authorization.
- Downstream forwarding requires the recipient to hold the direct child rumor and each hop to be authorized.
- `notices_for(actor)` reports only notices actually delivered to that actor.
- Original rumor records are never deleted or rewritten.

## Verification

- Workflow: [Run 50810831496](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50810831496)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- Correction chain: npc-host → npc-companion → player.
- Both recipients had separate delivered-notice records.
- Original rumor and downstream rumor remained unchanged.
- Runtime event ledger unchanged.

## Boundaries

- Notice receipt does not imply belief, acceptance, or behavior change.
- A notice is currently routed one direct-child rumor at a time.
- No SAVE persistence, canonical MAIN modification, or deployment.

## Next increment

Walkthrough 020 — character response to corrections and retractions. Model ACCEPT, DOUBT, REJECT, and DEFER as actor-local belief responses; receiving a correction must not automatically erase the earlier rumor or force belief revision.
