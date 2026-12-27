# Plan 14: the raw net logit, with room at the limits

Order: Kestrel [number removed]. This text goes under a stamp before any plan 14 score. I know the plan 13 figures, so the design is not blind to them.

## 1. What stays

- The 44 arrhythmia records, the nine quiet records, the five folds, the base detector and the noise minutes stay.
- The three P8 net sets of plan 12 and the ten nets per run of plan 13 stay. Run r uses net seed r and merge seed r.
- INCART, SVDB, minutes 15 to 30 of `nstdb` and every other closed set stay closed.
- "Cannot tell" is the rule of plan 12 section 6. Posts give pooled figures only.

## 2. The base

The base is arm W of plan 13 with arm C. It has the 18 geometry measures with a template for each 5 min, the raw v and r logits, and the small net. The raw logits clip at the 1 % and 99 % points of the training rows. The noise split knows the mirror. In an inner fit, no net of a training row saw the threshold fold.

## 3. The threshold

It is the highest of five values on the inner folds, before refusal:

- the value that gives 0.5 false calls per hour on clean quiet records;
- the value that gives 3.0 for each kind of fit noise, on the threshold half;
- the lowest value with a precision of 0.85 or more on the clean arrhythmia records.

## 4. The arms

| arm | change to the base |
|---|---|
| base | none |
| N | no geometry measures |
| Q | each logit reads `(x - median) / (median - q25 + 0.5)`, from all beats of the record |
| M | the mixed records of the fit half join the training rows, as in plan 13 section 8 |
| T | one template per record, as in plan 13 |

## 5. The eight limits

Held out, after refusal, and each run must pass each one:

- refused: at most 2 % of clean beats and 5 % of PVCs;
- found: at least 0.80 on the clean arrhythmia records;
- false calls per hour on quiet records: at most 1.5 clean, and at most 5 for each kind of noise;
- precision on the clean arrhythmia records: at least 0.80.

A call on a fusion beat or on an unlabelled beat counts as neither right nor false in the precision. The report also gives the precision before refusal and the strict one.

Kestrel chose 0.80 and 0.85 before any plan 14 score, with the plan 13 figures in view. So they are development choices.

**A second verdict line:** inside each kind of noise, found in told time is at least 0.80. For `ma` and `bw` the told share of the PVCs is at least 0.50. A kind with fewer than 100 told PVCs reads "not enough PVCs".

## 6. The choice

The arms run on the fit noise. These figures are optimistic, because the nets saw all of the fit noise.

- The final arm has the highest mean found share after refusal, among the arms that pass all eight limits.
- If the best two differ by less than 0.01, the simpler one is final. From simple to complex, the order is N, T, base, Q, M.
- If no arm passes, there is no final arm. Then I do not read the check noise, and the plan fails.

The report gives the gain of the geometry: base minus N for each run, the mean and the spread. It does this whatever arm is final.

## 7. The one read of the check noise

I commit the code and the choice first. Then one job scores the final arm on the check noise, in three runs. No design change follows. A fault in the code can force a second run. Then I report both runs and the fault.

## 8. The frozen caller

If the final arm passes the eight limits in each run on the check noise, I freeze it and post the hash. The frozen caller is run 0, a choice I make now.

- Its merge trains on all five folds. A row of fold j reads the net that left out fold j.
- A new record reads the mean of the five nets that left out one fold each.
- Its threshold and its refusal limit come from the pooled scores of the five folds. Each fold gets its score from a merge and nets that did not see it.

The hash covers the code, the net weights, the merge weights and the limits. The blind sets stay closed. Kestrel decides on the blind read.
