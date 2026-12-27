# Plan 15: room at the refusal limit, three new net sets, and the rules of the blind test

Order: Kestrel [number removed]. This text goes under a stamp before any plan 15 score. I know the plan 14 figures.

## 1. What changes

- The refusal rule reads the 97 % point of the inner PVCs, not the 95 % point. This is a development choice from plan 14. The 98 % point of the clean quiet beats stays, and so does the limit of 5 % refused.
- Three new net sets train, with the seeds 3, 4 and 5. Each merge takes the seed of its net set.
- Nothing else in the caller changes. Data, folds, base, threshold and the eight limits are those of `PLAN14.md`.

## 2. The arms and the choice

The arms are the base and T (one template per record).

- An arm passes if each new run passes the eight limits on the fit noise.
- The old runs 0, 1 and 2 stand beside the new ones. They have no vote, because they led to this change.
- If both arms pass, the one with the higher mean found share after refusal is final. Within 0.01, T is final.
- If no arm passes, the plan fails and stops. I do not read the check noise, and no second value moves on the same figures.

## 3. The one read of the check noise

I commit the choice first. Then one job scores the final arm on the check noise, with the three new runs. Each run must pass the eight limits, with the check noise in the place of the fit noise. Earlier plans read this noise, so it is a development set. These nets did not train on it.

Found inside told noise keeps its own verdict line, with the limits of plan 14. I expect it to fail.

## 4. How the caller reads a new record

The caller is the mean of the five outer fold callers of a run.

- Fold caller f has its own merge, its own threshold and its own refusal limit. It reads the mean of the four pair nets that left out fold f.
- The score of a beat is the mean over f of the merge score minus the threshold. A score above 0 is a PVC call.
- The refusal rule reads these calls. Its limit is the mean of the five limits.

The reason: these five callers are the parts that the folds test. One fit on all records needs a new threshold and a new limit that no fold tested. The cost is that the mean of five has no development score of its own.

This replaces section 8 of `PLAN14.md`, which never came into use.

## 5. The freeze

It happens only if the final arm passes section 3 in each run. The frozen folder holds these files for each of the three runs:

- the ten pair nets;
- the five merges, with their scales and clip points;
- the five thresholds and the five refusal limits;
- the code from the raw signal to the call, and the code that scores.

Before the freeze I test the frozen program on development records, from the signal file on. Fold caller f must give the stored scores of the records of fold f. A list of SHA-256 sums covers all files, and I post the hash of that list.

## 6. The blind sets

I took these facts from the public pages of PhysioNet and from plan 1. I opened no signal and no label.

| step | INCART | SVDB |
|---|---|---|
| size | 75 records of 30 min, 32 persons | 78 records of 30 min |
| rate | 257 Hz | 128 Hz |
| lead | II, found by its name in the header | the first channel |
| resample to 130 Hz | polyphase, 130/257 | polyphase, 65/64 |

- The leads are those that plan 1 fixed. The nets read the signal at 200 Hz, as in development.
- The header gives the gain and the zero, and the signal becomes whole microvolts, as in development.
- The job stops before it opens a label if a record has no lead II. It also stops if a header disagrees with the rate above.

**The label map:**

| type | public codes |
|---|---|
| normal | N, L, R, B, e, j, n |
| supraventricular | A, a, J, S |
| PVC | V, r |
| neither right nor false | F, E, /, f, Q, ?, and the flutter mark |

The code `n` is new against the development map, which has no entry for it. It goes with the other escape beats.

A beat matches a label within 150 ms. A gap of more than 10 s between labels is dead time and does not count. Both rules are those of development.

## 7. The blind test

It runs only after a written GO from Kestrel on the hash. It is one read of both sets:

1. The frozen program reads the signals and writes its calls. I commit the hash of the calls.
2. Then the scoring code opens the labels one time.

The limits for each set, pooled over its records, after refusal:

- found: at least 0.80 of all PVCs, where a PVC with no detected beat is not found;
- precision: at least 0.80, by the rule of `PLAN14.md` section 5;
- refused PVCs: at most 5 %.

Each set gets its own verdict, and each of the three runs must pass. No verdict covers both sets together.

These figures have no limit there:

- the false calls per labelled hour;
- the share of the false calls on supraventricular beats;
- the strict precision, where a call on a beat with no label is false;
- a 95 % interval for found and precision, from 1,000 draws of persons with seed 1. INCART takes the persons of plan 1, section 8. In SVDB each record counts as one person.

A record in which the detector finds no beat stays in the count, and all its PVCs are not found. A fault in the code can force a second run. Then I report both runs and the fault, and the first verdict stays in the report.
