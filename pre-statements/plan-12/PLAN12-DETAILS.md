# Plan 12: small choices that the stamped plan leaves open

I wrote this before the first plan 12 score. No limit and no design rule of PLAN12.md changes here.

## Measures

- The two seat inputs stop at 4 local RR.
- The local RR needs one interval or more, with both normal beats within 15 s of the candidate.
- The correlation removes the mean of each window. The gain of a normal beat is its projection on the template.
- If fewer than three other odd candidates are near, the first ray input is the mean of those present. With none it is null.
- The log residual share is the log of 1 minus the squared cosine. It does not go below 0.0001.
- The baseline of the discordance is the median from 200 to 80 ms before the candidate.

## Fit and calls

- A row group of quiet beats holds no beat with a PVC, fusion or dead-time label.
- An inner fit reads one net for its training rows and its held-out rows, as plans 7 to 11 do.
- A called PVC within 80 ms of the end of a stretch belongs to that stretch.

## Figures

- A missed PVC and each second of time take the "cannot tell" state of the nearest detector beat. This holds for the old line too.
- Readable hours on the quiet records keep the form of plan 11: the hours times the share of beats told.
- Section 11 counts a call on an unlabelled beat as neither right nor false. That can hide a call on a noise peak. So I also report a strict figure. In it, a call with no annotation within 150 ms is false.
- An idea "loses with the same sign in all three runs" if each run loses more than zero.

## Repair

The engine folder of plan 5 was gone. The mixed records use the saved copy `base-f95`. On four clean records the copy gives the old output files byte for byte, at all three detector steps.
