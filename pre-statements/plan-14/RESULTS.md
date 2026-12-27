# Plan 14 results: no arm passes, by one figure in one run

The rules are in `PLAN14.md`, stamped before any score. All figures are development figures.

## Verdict

**Fail.** No arm passes the eight limits in all three runs. So there is no final arm, no read of the check noise and no freeze. The blind sets stay closed.

All figures here come from the fit noise, which the nets saw in training. They are optimistic inside noise.

## The arms

Held out, after refusal, mean of three runs. "Passed" counts the limits for each run.

| arm | found | precision | refused PVCs | clean false/h | em false/h | passed |
|---|---|---|---|---|---|---|
| base | 0.845 | 0.870 | 5.04 % | 0.16 | 0.79 | 8, 7, 7 |
| N, no geometry | 0.153 | 0.612 | 2.93 % | 0.00 | 0.01 | 6, 6, 6 |
| Q, lower-half scale | 0.722 | 0.925 | 5.77 % | 0.14 | 0.74 | 6, 7, 7 |
| M, mixed records | 0.454 | 0.999 | 3.40 % | 0.15 | 2.78 | 6, 7, 7 |
| T, one template | 0.851 | 0.882 | 4.84 % | 0.43 | 0.86 | 8, 8, 7 |

- **Arm T comes closest.** Its found share is 0.833, 0.858 and 0.862. Its third run refuses 5.19 % of the PVCs, and the limit is 5 %. That is the only limit it fails.
- The base fails the same limit in two runs, with 5.13 % and 5.16 %.
- The new precision limit sets the threshold in 14 of 15 folds, for the base and for T alike.
- The clean false calls now have room. The largest run gives 0.56 per hour, and the limit is 1.5.

## The gain of the geometry

Base minus N, in found share after refusal: 0.701, 0.684 and 0.689. The mean is 0.691, with a standard deviation of 0.009. Before refusal the gain is 0.714.

This gain holds at the plan 14 limits only. Without the geometry, the net logits need a very high threshold to reach a precision of 0.85. A looser precision limit gives a smaller gain.

## The second verdict line: found inside told noise

**Fail.** No arm finds 0.80 in told time in all kinds of noise. Arm T finds 0.57 (em), 0.60 (ma) and 0.76 (bw), as means. In `ma` it can tell only 0.22 of the PVCs, and the limit is 0.50.

## Why the refusal limit fails by chance

The refusal rule and its limit aim at the same number. I found this after the scores.

- The rule reads two points: 95 % of the real PVCs of the inner folds, and 98 % of clean quiet beats. It takes the larger one.
- In all 30 folds of the base and of T, the PVC point is the larger one. So the rule refuses about 5 % of the PVCs by design.
- The held-out limit is also 5 %. So each run passes or fails by a small chance difference.

The fault is in the design of plan 12, which is mine. It does not change this verdict.

## A proposal for plan 15

Put the refusal limit at a higher point of the inner PVCs, for example 97 %, and change nothing else. The limit of 5 % stays. I ran no score of this change. More beats then stay told in noise, so the false calls and the found share there can move either way.
