# 1111 Development Increment 22 — Behavior After Correction

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; not deployed.  
**Branch:** `node505/walkthrough-021-behavior-after-correction`

## Delivered

Added `game_room_v040/notice_behavior.py` and extended `social_actions.py`.

- Candidate behavior depends on the actor's own notice stance: ACCEPT, DOUBT, REJECT, or DEFER.
- The planner requires a notice actually received by the actor and a recorded response.
- Candidate options do not force action.
- Selection must be explicitly validated against the candidate set.
- New action kinds include ACKNOWLEDGE_CORRECTION, ASK_FOLLOW_UP, VERIFY_INDEPENDENTLY, STATE_DISAGREEMENT, and WAIT_AND_OBSERVE.
- Only an explicit SocialActionProposal reaches World Runtime.

## Verification

- Workflow: [Run 50811419708](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50811419708)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- DEFER produced candidate actions; WAIT_AND_OBSERVE was explicitly selected and committed.
- Runtime version 2 → 4; recipient response IGNORE was recorded independently.
- No forced apology or hostility.

## Repository operation incident

One create_file call omitted the branch argument and briefly created `notice_behavior.py` on the default branch. The file was immediately deleted from the default branch and recreated on the intended isolated branch. The default branch's commit history still contains the create/delete commits; therefore it is inaccurate to claim that MAIN history was untouched. The file itself is absent from the default branch after the corrective deletion.

## Boundaries

- Candidate planning does not implement autonomous NPC policy.
- Runtime transaction is an isolated in-memory test; no SAVE persistence.
- No deployment.

## Next increment

Walkthrough 022 — dual consequences after a social action: preserve actor intent, recipient response, Runtime event, each character's observation, and each character's relationship revision as separate records. No single event may write a universal relationship conclusion for all participants.
