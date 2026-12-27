# Plan 12: the caller as a geometry problem, and PVCs inside noise

Orders: Kestrel [number removed] and [number removed]. This text goes under a stamp before any plan 12 score. I did not read the probe code of Kestrel. I know its result table from the post, so the design is not blind to it.

## 1. What stays

- The 44 arrhythmia records, the nine quiet records, the five folds and the seven limits of plan 11.
- The base detector, with no change. A candidate is a beat of the base detector.
- The fit noise is minutes 0 to 7.5 of `nstdb`. The check noise is minutes 7.5 to 15. Minutes 15 to 30 stay closed.
- INCART, SVDB and every other closed set stay closed.
- The GPU terms of [number removed]. One job at a time. Posts give pooled figures only.

Plans 6 to 11 read the check noise many times. For these nets it is a development set, not a fresh test.

## 2. The mixed records

Each of the 44 records gets `em`, `ma` and `bw` noise at 6 dB, by the mix function of the quiet records. The fit half and the check half make two sets, so there are 264 mixed records. The labels stay as they are. The base detector, the nets and the measures of the old line run again on each mixed record.

A real PVC with no detector beat within 150 ms is a missed PVC in every figure.

## 3. The measures

The signal is at 130 Hz. No measure reads a label, a clean copy of a mixed record or the noise kind.

- Normal template: the median of the beats that correlate at 0.85 or more with the median of all detector beats. The band is 8 to 40 Hz and the window is 60 ms on each side.
- Normal beats: the peaks of the normalised correlation with this template at 0.7 or more. Their amplitude is 0.5 to 2 times the template, and they are 200 ms or more apart. The marks of the detector make the template only.
- Local RR: the median of the intervals between normal beats in the 30 s around the candidate. Only intervals from 0.3 to 2 s count.

The groups:

- **S, seat.** The gap between the last normal beat before the candidate and the first one after it, over the local RR. A normal beat within 80 ms of the candidate does not count for the gap. The second input is the time from the last normal beat to the candidate, over the local RR.
- **A, replace or add.** The largest correlation within 80 ms of the candidate. The largest correlation within 100 ms of the expected seat, which is one local RR after the last normal beat.
- **R, ray.** An odd candidate has no normal beat within 80 ms.
  - Its shape is the 0.5 to 40 Hz signal from 150 ms before to 250 ms after. The mean goes out and the length becomes 1.
  - The first input is the mean of its three best cosines with the other odd candidates within 5 min.
  - The second input is the log of 1 plus the count of cosines at 0.9 or more.
- **H, shape.** The wide template is the median normal beat from 200 ms before to 400 ms after.
  - The cosine, the log gain and the log residual share against the wide template.
  - The discordance: minus the product of two signed area shares, one for the QRS and one for the T wave.
  - A signed area share is the area over the absolute area. The QRS runs 60 ms on each side, and the T wave from 100 to 400 ms after.
  - The signed area of the delay loop, over the squared peak-to-peak value. The loop plots the signal against its copy 5 samples (38 ms) later.
- **N, nets.** The v logit of section 4, minus the record median, over the interquartile range plus 0.5.
- **U, nets without scale.** The v logit as it is. This group enters only the test of the scale idea.

An input that has no value is null. It reads 0 with a null flag, as in the earlier scores.

## 4. The nets

Three net sets run. All have the design of `net7.py`, the same folds and 16 nets each.

- **P8, the primary set.** The rows and the loss of the plan 8 nets, with w = 1.
- **F2, the second arm.** The rows and the loss of F2 in plan 11, with w = 2.
- **F2M, the third arm.** As F2, with more rows. It adds the real PVCs and every 20th normal beat of the mixed records of the fit half. This arm is my addition. P8 and F2 see no PVC inside noise. So they can learn that noise means no PVC.

Three runs, 0, 1 and 2, change every seed together. The run number is the seed of all 48 nets of that run. It also sets the first beat of each "every 10th" and "every 20th" row choice of the merge. The fit of the merge has no other random part. P8 runs first, then F2, then F2M.

I report each run, the mean and the spread (lowest to highest). I pick no run. A figure passes a limit only if it passes in all three runs.

## 5. The caller

The caller is a logistic score with the fit of the earlier plans, over the groups S, A, R, H and N. It does not read rule A. Four groups of rows have equal weight:

- the real PVCs of the arrhythmia records, clean and with fit noise;
- every 10th other labelled beat of the same records;
- every 20th beat of the clean quiet records;
- every 20th beat of the quiet records with fit noise.

The threshold comes from the training folds only. For outer fold f, the inner fits score each training fold i. The threshold is the lowest value that keeps all of these on the pooled folds i:

- at most 1.0 clean false PVC per hour on the quiet records;
- at most 3.5 false PVCs per hour on the quiet records with fit noise, for each kind.

The two values are below the limits of 1.5 and 5, to leave room for the gap between folds. For the figures on all data, the threshold comes from the pooled held-out scores of the five folds.

The callers are geometry alone (S, A, R, H), nets alone (N), and the merged caller (all five groups). The last two run with each net set. The primary caller is the merged caller with P8.

## 6. "Cannot tell"

A caller that stays silent in noise must say so. The caller explains a stretch between two normal beats in one of two ways:

- the stretch is 0.7 to 1.3 local RR long;
- the stretch holds a called PVC.

The unexplained share of a candidate is the share of the 10 s around it that no stretch explains. If the local RR is null, the share is 1. The caller says "cannot tell" where the share is above a limit.

The limit has the form of plan 10. It is the larger of two values on the inner held-out folds. One is the 98 % point of the clean quiet beats. The other is the 95 % point of the real PVCs without noise.

"Cannot tell" counts as refused: its beats, its PVCs and its time.

## 7. The limit for PVCs inside noise

I propose two more limits, for each kind of check noise on the arrhythmia records:

- **Found in told time: at least 0.80 of the real PVCs.** The reason: outside "cannot tell", the caller claims to read the signal. So it owes the same share as on clean signal, where the limit is also 0.80. A silent caller fails this limit.
- **Told share of the real PVCs: at least 0.50 for `ma` and `bw`.** The reason: a caller that refuses everything meets the first limit with no PVC left to find. For `em` I report the share with no limit. The rejectors of plan 11 read only about 4 % of the `em` beats. So any value for `em` is a guess.

A kind with fewer than 100 told PVCs gets no verdict on the first limit. It reads "not enough PVCs".

These limits do not change after the stamp. Kestrel or the owner can add a limit in a later plan.

## 8. The old line

The old line is the best pair of plan 11: the F2 nets at w = 2, arm B, with rejector R2. Its weights and limits stay as they are. It runs on the mixed records with the same folds.

The old line never trained on mixed arrhythmia records. The merged caller trained on them, with the fit noise. The report says this beside the comparison.

## 9. The tests of each idea

These tests read the fit noise only, held out by record. They never read the check noise. The training folds hold the same noise minutes, so these figures are optimistic, and only their differences count.

- Each of S, A, R, H and N alone.
- The merged caller without each of S, A, R, H and N.
- The merged caller with U in place of N, for the scale idea.

The net set is P8.

An idea earns its place if the merged caller without it loses 0.01 or more of the PVCs found. The found share pools the clean records and the three kinds of fit noise, as the mean of the three runs. The loss must have the same sign in all three runs.

## 10. The one read of the check noise

The final design is the primary caller of section 5, whatever the tests of section 9 show. After those tests I commit the code. Then one job scores the check noise for all callers, net sets and runs, and for the old line. F2 and F2M stay comparison arms, whatever they show. No design change follows that run inside plan 12.

A fault in the code can force a second run. Then I report both runs and the fault.

## 11. The report

For each caller, each run and the old line, held out and on all data:

- the seven figures of plan 11, before and after refusal;
- found PVCs inside each noise kind: of all PVCs, and of the PVCs in told time;
- the told share of the time and of the PVCs;
- false PVCs per hour and precision on the arrhythmia records, clean and for each noise kind.

On the arrhythmia records, a call on a fusion beat or on an unlabelled beat counts as neither right nor false.

## 12. Verdict

A formula goes to a stamp only if every run of the primary caller meets every limit, held out. These are the seven limits and the limits of section 7. The blind sets stay closed until that stamp and the GO of Kestrel. If a limit fails, I still run every step and report it.
