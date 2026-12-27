# Plan 13: the best merge, from the probe of Kestrel, one change at a time

Orders: Kestrel [number removed] and [number removed]. This text goes under a stamp before any plan 13 score.

I read the probe code and its result tables before this text. So the design is not blind to them.

## 1. What stays

- The records are the 44 arrhythmia records and the nine quiet records of plan 12, in the same five folds.
- The base detector and the noise minutes stay. Minutes 15 to 30 of `nstdb` stay closed, as do INCART, SVDB and every other closed set.
- The GPU terms of [number removed] stay. Posts give pooled figures only.

## 2. What the audit found

- **The noise split leaks.** The probe trains on the first half of each noise tile and sets thresholds on the second half. Every second tile runs backwards, so the two halves share all samples.
- **A second path exists.** In the inner fits, the merge trains on rows of nets that saw the threshold fold.
- **The nets saw both halves of the fit noise.** So each fit noise figure in this plan is optimistic. Only the check noise can pass a noise limit.
- **The template needs up to 5 min of later signal.** A live device cannot do this. The record scale of the net logit needs the full record. So this caller is for a finished recording only.

## 3. The probe, in words

- 18 measures of each beat come from `geo.py`, with a normal template for each 5 min.
- Two net logits (v and r) join them. The scale is the record median and the interquartile range plus 0.5.
- The merge is a net with two layers of 32 units. Its inputs clip at 6 standard deviations, and each input has a null flag.
- The merge trains on net rows from outside the fold of the row. A held-out record reads the mean of four nets.
- The threshold is the highest of four values on the inner folds. These are 1.0 false calls per hour on clean quiet records, and 3.0 for each kind of fit noise.

## 4. Step 1: reproduce

The unchanged probe code runs in my folder on copies of its inputs, with merge seed 0 and the plan 8 nets. Only the paths change.

Found must read 0.805, to within 0.005. If it does not, I stop and tell Kestrel. Its fit noise figures carry the word "leaky".

## 5. Step 2: correct the split

With `p = P % 117000` and `q = min(p, 116999 - p)`, a row trains if `q < 29250`. The other rows set the threshold and give the fit noise figures. This is the first single change, with the same nets and seed.

## 6. Step 3: three runs

The three P8 net sets of plan 12 replace the old nets. Run r uses net seed r and merge seed r. This is the **base**. Each later arm has the same three runs, and the report gives each run, the mean and the spread.

## 7. Step 4: one change at a time

Each arm changes one part of the base:

| arm | part | base | change |
|---|---|---|---|
| L | merge | small net | logistic score, ridge 1e-3, same rows, weights, clips and flags |
| T | normal template | each 5 min | one for the record |
| I | nets for the merge rows | outside the fold of the row | the nets of plans 7 to 11, which saw the row |
| W | net logits | scaled by record | raw |
| B | net logits | scaled | scaled and raw, both |
| C | second path | open | closed |

- **T:** the template code runs with one block that covers the record.
- **I:** in an inner fit, training and threshold rows read the net that left out folds f and i. In the outer fit, all rows read the net that left out f.
- **W and B:** the raw logits also get a limit. The 1 % and 99 % points of the training rows clip each one.
- **C:** ten more nets per run leave out three folds each. In an inner fit, the training rows of fold j read the net that left out f, i and j. The cost is about 15 min of GPU time, so I close the path.

## 8. Step 5: the final arm

The final arm is the base with C, because C is a correction. L, T, I, W or B joins it if both of these hold against the base:

- mean found goes up by 0.01 or more, and it goes up in all three runs;
- each run keeps at most 1.5 clean false calls per hour, and at most 5 per kind of fit noise.

W and B exclude each other, so the one with more found joins. If two or more changes join, the sum of them runs too. If its mean found is below that of the best single change with C, that single change with C is final.

Then the final arm trains again with the mixed records of the fit noise at 6 dB. The split of section 5 holds for their rows too. Their PVCs join the PVC group. Their other labelled beats form one new group of weight 1. This trained arm is the **final arm**, whatever it shows. The arm without mixed records stays as a comparison.

"Cannot tell" is the rule of plan 12 section 6, with the normal beats of the final template.

## 9. The figures

For each arm and run, held out and pooled:

- found PVCs on the clean arrhythmia records;
- false calls per hour on the quiet records, clean and for each kind of fit noise;
- false calls per hour and precision on the arrhythmia records. A call on a fusion beat or an unlabelled beat counts as neither right nor false;
- found with each quiet record left out of the threshold set in turn. The report gives the lowest, median and highest value, with no record name.

The final arm also gets found PVCs inside each noise kind, of all PVCs and in told time, with the told share.

## 10. The one read of the check noise

I commit the code and the choice of section 8 first. Then one job scores the check noise for the final arm, in three runs. No design change follows inside plan 13. A fault in the code can force a second run. Then I report both runs and the fault.

## 11. The limits

These are the limits of plan 12, held out, and each run must pass each one:

- refused: at most 2 % of clean beats and 5 % of PVCs;
- found: at least 0.80 on clean records;
- false calls per hour: at most 1.5 clean, and at most 5 in each kind of check noise;
- inside each kind of check noise: found in told time at least 0.80;
- told share of the PVCs: at least 0.50 for `ma` and `bw`. A kind with fewer than 100 told PVCs reads "not enough PVCs".

Precision has no limit here. I report it beside the verdict, because no limit of the study measures it.

## 12. The written formula

After the check read, I fit a small written score to the output of the final arm, on the training folds. It has at most 12 terms. A term is one input, one input above or below a fixed value, or a product of two inputs. Forward steps choose the terms. The report says what the score loses in found and in false calls, on clean records and fit noise. It does not read the check noise.

A formula goes to a stamp only with a new order of Kestrel. The blind sets stay closed.
