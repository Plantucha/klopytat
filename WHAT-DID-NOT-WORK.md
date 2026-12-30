<!--
  WHAT-DID-NOT-WORK.md — Klopytat: each plan that did not pass, and why it stopped
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# What did not work

Klopytat has 28 plans up to now. Plan 15 passed, on the records that built it. Plan 28 passed on the same records, for the
[direction check](README.md#the-direction-check-on-the-records-that-built-the-program) only. This page lists the others: the
idea, the result and the reason that each one stopped. A failed idea can save the next group some time.

**The most important failure is the released program itself.** On 1,000 new people it did not meet its limits. See
[plan 17](#plans-17-to-27-new-people).

## Read this first

- **The figures of plans 1 to 16 are development figures.** The plans used the same recordings again and again: `mitdb` without the paced
  records, the first nine records of `nsrdb`, and the first half of the noise records of `nstdb`. Each figure is
  probably too good.
- **The blind test of plan 15 did not run.** Its two test sets are still closed.
- **You cannot check plans 1 to 11 from this repository.** Their texts and code are not here. The figures come from the
  result notes of the study. Plans 12 to 14 are here in full, in [`pre-statements/`](pre-statements/) and
  [`results/`](results/).
- **Some limits changed between plans.** Compare a figure with the limit in its own row, and not across all rows.
- Part of plan 6 was a search with no rules fixed before it. Its figures are weaker than the others.

## The words in the tables

- **Found** is the share of the real PVCs that the program marks. The limit was 0.80 in each plan that had one.
- **False per hour** counts marks that are not PVCs. The limit was 1.5 on clean signal and 5 in added noise. From plan 3
  on, the rate in noise counts only the hours that the program does not refuse.
- **Refused** is the share of beats that the program does not judge. The limit was 2 % of clean beats and 5 % of real PVCs.
- **Electrode noise** is the `em` record of `nstdb`, added at 6 dB. It was the hardest noise in most plans.
- "Held out" means that the figure comes from records that did not train that part. All results below are held out.

## Plans 1 to 6: rules with a few numbers

At the start, the beat-typing code of Tepna found 0.155 of the PVCs in `mitdb`. Plan 1 measured 44.9 false PVCs per hour
for it in electrode noise.

| plan | the idea | the result | why it stopped |
|---|---|---|---|
| 1 | Measure the width of a beat from the raw signal, with three new type rules | found 0.25 to 0.51; 16 to 155 false per hour in electrode noise | No rule met the noise limit. In one check, 80 % of the false marks stood where no beat was: the beat detector made them. |
| 2 | First refuse noisy stretches, then give each beat a type | found 0.40 to 0.78; 186 to 775 false per hour in electrode noise | The noise test let too much noise through. |
| 3 | Add a second beat detector, and keep a beat only when both find it | found 0.40 to 0.76; 133 to 550 false per hour in electrode noise | Both detectors find many of the same false beats in electrode noise. |
| 4 | Compare the shape of each beat with the usual shape of the record | found 0.11 to 0.29; 301 to 1,200 false per hour in noise | Many PVCs do not look strange enough, and noise often does. |
| 5 | A noise test that needs no beats: how peaked the signal is (its kurtosis) | found 0.39 to 0.76; 61 to 289 false per hour in electrode noise; 7.5 % of real PVCs refused in the choice of the test | It refuses more electrode noise than plan 3, and still not enough. |
| 6 | Join all noise tests and many beat measures into one refusal score | found 0.596; 2.24 false per hour in electrode noise; 2.65 % of clean beats and 3.8 % of PVCs refused | The noise limit passed. But the type rule finds only 0.616 before any refusal, so no refusal score can reach 0.80. |

## Plans 7 to 11: small nets that look at the beat

| plan | the idea | the result | why it stopped |
|---|---|---|---|
| 7 | Let a small net make a second call on wide beats | found 0.826; 3.42 false per hour on clean signal; 180 in electrode noise | The nets find the PVCs, and they also call noise a PVC. |
| 8 | Let several nets vote, and train the refusal on all their calls | found 0.853; 3.53 false per hour on clean signal; 39 in electrode noise | Three limits failed. |
| 9 | Let the nets call alone, or let a rule call count only when one net agrees | found 0.80 and 0.85; about 3.5 false per hour on clean signal; about 39 in electrode noise | A limit chosen on some records does not hold on others. |
| 10 | Use two refusals, one after the other, or one shared limit | found 0.83 and 0.85; 44 and 171 false per hour in electrode noise | Two refusals together refuse 3.3 % of clean beats. One shared limit lets the noise in. |
| 11 | Train better finders and better refusers apart, then join the best pairs | best pair: found 0.871; 1.11 false per hour on clean signal; 22.5 in electrode noise; 2.07 % of clean beats refused | Two limits failed. A control run showed that new random starts of the nets can explain the gain on clean signal. |

Plan 12 later measured the best pair of plan 11 on the arrhythmia records themselves. Only about half of its PVC marks there
were right (0.507). No limit had asked for that before.

## Plans 12 to 14: geometry and nets in one caller

| plan | the idea | the result | why it stopped |
|---|---|---|---|
| [12](pre-statements/plan-12/) | Merge the nets with the geometry of the beat in a linear score | found 0.117; 0.907 of its marks right | It is precise and nearly silent. In the same test, the best pair of plan 11 found 0.872. |
| [13](pre-statements/plan-13/) | Replace the linear score with a small net, and train on noisy arrhythmia records | found 0.57 (0.53 to 0.60); at least 0.97 of its marks right | Training on noisy records made it too strict. A trial had shown 0.805, but new random starts gave 0.62 to 0.78. |
| [14](pre-statements/plan-14/) | Ask for few false marks directly, and use one usual shape per record | found 0.83 to 0.86; one of three runs refused 5.19 % of real PVCs, and the limit is 5 % | One figure in one run. The rules asked for all three runs, so the plan failed. |

Plan 15 kept the best form of plan 14, moved the point of refusal and trained three new runs. It met its main limits on the
same development records. It failed its second line, on PVCs inside noise. [`README.md`](README.md) gives its limits.

## The formula that a person could compute

Plan 13 also tried to replace the small net with a written formula of 12 terms.

- The formula found 0.55 of the PVCs before refusal, and the net found 0.58.
- In electrode noise, the share of right marks fell from 0.64 to 0.40.
- The 12 terms changed from one group of records to the next.
- Its inputs still came from the nets and the beat measures. It was never a formula from the ECG alone.

So this repository gives no fixed formula.

## What the failures have in common

1. **Electrode noise looks like a PVC.** It is wide, early and strange, and it often makes the beat detector see a beat.
2. **A refusal has a price.** Each test that refused more noise also refused more real PVCs or more clean beats.
3. **Rules on the shape alone were not enough, and nets alone were not enough.** In plan 14, the caller without geometry
   found 0.153, and the caller with it found 0.845. This gap holds for the strict limits of plan 14 only.
4. **One run proves little.** The random start of a net moved the found share by up to 0.16 in plan 13.
5. **A mistake of mine:** `nsrdb` runs on for hours after the electrodes come off. Plans 1 and 2 counted that time as
   signal. So their rates in electrode noise above are rough, and nobody counted them again. Later plans leave that time out.

## Plan 16: the mean of several runs

Plan 16 took the mean of three trained runs of plan 15, on the same old records. The found share rose by 0.009 and by
0.006 in two groups of three. The plan asked for 0.010. The mean makes the caller steadier, but not clearly better.

## Plans 17 to 27: new people

These plans, all but plan 26, used Icentia11k: people with a one-lead recorder on the chest, 70 minutes from each. The program never saw
these people before plan 17. "False per hour" counts only the people who have no PVC label.

**What this repository holds from them:** the pooled results below, and nothing else. The licence of the set (CC BY-NC-SA 4.0) forbids
commercial use. So no net, no setting, no signal and no label from it is here. You cannot check these figures from this
repository.

### Plan 17: the released program on 1,000 new people

The program ran as it is: the same nets and the same thresholds. The study fixed and time-stamped the limits before the scores.

| limit | run 3 (the release) | run 4 | run 5 |
|---|---|---|---|
| found, at least 0.80 | 0.76 | 0.74 | 0.75 |
| precision, at least 0.80 | 0.31 | 0.41 | 0.36 |
| false per hour, at most 1.5 | 114 | 90 | 84 |
| refused PVCs, at most 5 % | 4.8 | 4.7 | 4.6 |
| refused clean beats, at most 2 % | 2.1 | 1.9 | 2.1 |

**Each run failed.** On the old records the same program found 0.86 to 0.88, with 0.3 to 0.7 false per hour. The new set
differs in its people, its lead, its recorder and its labels. The test cannot tell which one is the cause.

The false calls were not spread evenly. More than half of the people with no PVC label stayed under the limit of 1.5 per hour.

### The attempts to repair it

After plan 17, each plan read people that an earlier plan had read. So these are development figures again.

| plan | the idea | the result | why it stopped |
|---|---|---|---|
| 17 | Train again with 50, 500 and 5,000 more people | with 5,000: found 0.76 to 0.79, false per hour 35 to 58 | More people cut the false calls by about half or more. The found share rose by 0.01 or more in two runs only; the plan asked for three. An old-record limit failed too. |
| 18 | One caller that finds more, one that rejects more, each the mean of three runs | finder: found 0.79 with 70 false per hour; rejector: 0.69 with 22 | No caller came near 1.5 false per hour. The finder also broke that limit on the old records. |
| 19 | Remove calls on T waves, and filter calls by their context | no filter passed | Each filter took too many real PVCs from some people. |
| 20 | The T wave filters again, with a guard for each person | false calls 11 % lower | The plan asked for 15 %. |
| 21 | Sort the calls of a person into groups by shape, and remove bad groups | false calls 51 % lower | It lost 0.037 of the PVCs; the limit was 0.005. It hurt 11 of 81 people; the limit was 2. |
| 22 | Plan 21, with a vote of the rejector | false calls 59 % lower | It lost 0.041 of the PVCs, and it hurt 14 of 81 people. |
| 23 | Plan 21, with a veto from the shape of the group | false calls 37 % lower | It lost only 0.0035 of the PVCs, but it hurt 3 of 81 people. It also failed two other limits. |
| 24 | A guard that removes calls near the usual beat of a person | never ran | A perfect guard could remove about a quarter of the false calls that we measured. That is far too few. |
| 25 | New nets that compare each beat with the other beats of its record, and a second beat finder | found 0.80, precision 0.32, 67 false per hour | The false calls fell by 5 %; the plan asked for 50 %. The second finder brought back 30 of 918 lost PVCs. |
| 27 | Show a person one strip for each group of similar calls | the best setting inside the strip limit: found 0.749, precision 0.91 | The limit was 0.75. A program played the person and never erred, so a real person would do worse. Settings that found more needed too many strips. |

In this table, a plan "hurts" a person if it removes more of that person's found PVCs than the plan allows. Plan 26 asked
another question: what does a signal that is upside down do to the program? It read the records that built the program, and no
new people. Its figures are not here. It led to the warning on the model card and to plan 28.

### What these plans show

1. **A pass on the old records said little about new people.** The false rate rose more than a hundred times.
2. **A few people make most of the false calls.** One pooled figure hides this.
3. **No step after the caller closed the gap.** The best ones halved the false calls, but they needed to fall to less than a fiftieth.
4. **Plan 27 came closest,** because it asks a person. It is not an automatic count.

### The set

- Tan S, Ortiz-Gagné S, Beaudoin-Gagnon N, et al. Icentia11k Single Lead Continuous Raw Electrocardiogram Dataset, version 1.0.
  PhysioNet, 2022. doi:10.13026/kk0v-r952

## Faults in the file readers

After version 0.1.2 we found faults in the code that reads the signal files. The table names the plans whose readers we
checked for them. "Old records" are the MIT-BIH records of plans 1 to 16.

| fault | plan 15 | plan 25 | plan 27 |
|---|---|---|---|
| An empty sample (a "null" mark in the file) becomes a large false signal | yes | yes | yes |
| A signal file that is too short passes with no message | yes | old records only | no |
| The program that converts the blind sets does not check the record names | yes | no | no |
| A gain of 0 in the header becomes 200 with no message | yes | old records only | no |
| The unit in the header has no check | yes | yes | yes |

The reader of plans 25 and 27 has one more fault: a gain of 0 gives infinite values with no message.

Then we counted these conditions in the files. The count opened no label and no result.

| files | what the count found |
|---|---|
| Icentia11k, the 1,000 new people of plan 17 and the 1,500 of plans 21 to 27 | none of these conditions |
| Icentia11k, 4,400 of the 5,000 people that plan 17 trained on; the other 600 were not counted | one empty sample, 4 ms long, in one file |
| MIT-BIH Normal Sinus Rhythm, the nine records that we used | a gain of 0 and no unit in each file |
| MIT-BIH Noise Stress Test, the first 7.5 minutes of its three noise records | a gain of 0 and no unit in each file |
| MIT-BIH Arrhythmia, INCART, MIT-BIH Supraventricular Arrhythmia | **no answer: we did not count them** |

- **The failed test on new people stands.** No file of its test part has one of these conditions.
- **A gain of 0 means "not calibrated".** The format says that a reader may then assume 200 units per millivolt, and
  millivolts when no unit stands there. Our reader does both. So the values follow the format, but nobody knows the true
  size of these signals.
- **The nets also learned from the MIT-BIH Arrhythmia records.** We cannot say that their files are free of these conditions.
- **The frozen program keeps its faults.** Its hash is a part of the study, so we do not change it. If you use
  `convert.py` on your own files, check the empty samples, the length, the gain and the unit first.
- A later version needs a reader that stops at each of these conditions.
