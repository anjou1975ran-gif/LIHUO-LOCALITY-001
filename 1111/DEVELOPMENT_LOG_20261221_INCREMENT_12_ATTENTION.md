# 1111 Development Increment 12 — Attention and Working Memory

**Date:** 2026-12-21  
**Status:** Isolated candidate PASS; no canonical integration or deployment.  
**Branch:** `node505/walkthrough-011-attention-working-memory`

## Delivered

Added `game_room_v040/attention_controller.py`.

- Attention cues must reference actor-owned known facts, perceptions, or received rumors.
- Four competing factors: goal relevance 35%, urgency 25%, salience 20%, social pressure 20%.
- A configurable bounded capacity selects the highest-ranked cues.
- Cues below threshold are marked BELOW_ATTENTION_THRESHOLD.
- Cues displaced by higher-ranked candidates are marked CAPACITY_DEFERRED.
- Unselected cues are explicitly not treated as perceived or known.
- Uncertainty labels and source provenance remain attached.
- Stable tie-breaking uses cue ID.
- Evaluation is read-only; no knowledge, perception, or World Runtime mutation.

## Verification

- Workflow: [Run 50806144693](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50806144693)
- Environment: Ubuntu 22.04 / Python 3.12.16
- Compileall: PASS
- Unit tests: **8 PASS, 0 FAIL, 0 ERROR**
- Clean-process walkthrough: PASS
- With capacity 2, business and social cues were attended; background noise was deferred.
- Cross-actor cues and private facts not known by the actor were rejected.
- Partial-perception uncertainty label preserved.
- World Runtime version remained 2; event history unchanged.

## Boundaries

- Scoring weights and cue dimensions are explicit scenario inputs, not an empirically calibrated cognitive model.
- This prototype selects a frame but does not yet model task interruption, attention switching cost, or restoration of a suspended focus.
- In-memory only; no SAVE persistence.
- No canonical MAIN modification and no deployment.

## Next increment

Walkthrough 012 — attention switching and interruption recovery. Preserve the suspended focus/task, interruption cause, priority, and recovery cost. A character should not instantaneously resume the prior task as if no context switch occurred.
