# 1111 Development Increment 21 — Character Responses to Corrections

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-020-character-correction-responses`

## Delivered

Added `game_room_v040/rumor_responses.py`.

- Character responses to correction/retraction notices: ACCEPT, DOUBT, REJECT, DEFER.
- Only the actual recipient of a notice may respond.
- Responses preserve reason, confidence, target rumor, and notice identity.
- Each actor's response history is append-only and versioned.
- A stale response revision is rejected.
- Notice receipt does not auto-create acceptance.
- Responses do not delete rumors or mutate verified facts.

## Verification

- Workflow: [Run 50811060260](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50811060260)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- npc-companion: ACCEPT, confidence 0.8.
- player: DEFER, confidence 0.3.
- Distinct recipient responses remained independent.
- Original rumor records preserved; World Runtime unchanged.

## Boundaries

- Responses record stance toward a notice, not actual emotion or subsequent behavior.
- No automatic relationship-score change or social action is triggered.
- In-memory only; no SAVE persistence.
- No canonical MAIN modification and no deployment.

## Next increment

Walkthrough 021 — behavior after correction. Separate notice stance from action selection: accepting a correction does not force an apology; rejecting it does not force hostility. Only an explicit character action followed by Runtime adjudication creates world consequences.
