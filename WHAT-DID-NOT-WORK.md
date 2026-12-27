<!--
  WHAT-DID-NOT-WORK.md — Klopytat: plans 1 to 14, and why each one stopped
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# What did not work

Klopytat needed fifteen plans. Fourteen of them did not pass. This page lists each one: the idea, the result and the
reason that it stopped. A failed idea can save the next group some time.

## Read this first

- **All figures here are development figures.** The plans used the same recordings again and again: `mitdb` without the paced
  records, the first nine records of `nsrdb`, and the first half of the noise records of `nstdb`. Each figure is
  probably too good.
- **No blind test ran**, for these plans or for plan 15.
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

## Work after plan 15

Later plans used a set with a licence that forbids commercial use. They did not pass their limits. Their nets and figures
are not in this repository, and this page gives no figure from them.
