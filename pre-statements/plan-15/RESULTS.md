# Plan 15 results: arm T passes on the check noise in all three runs

The rules are in `PLAN15.md`, stamped before any score. All figures are development figures. All are held out and pooled, after refusal.

## Verdict

**Pass on development data.** Arm T (one template per record) passes the eight limits on the check noise in each of the three new runs. The blind sets stay closed. This pass does not open them.

## Step 1: the arms on the fit noise

Both arms pass 8 of 8 in each new run. The mean found share is 0.864 for the base and 0.873 for T. The two are within 0.01, so the rule makes T final. I committed the choice (f470c3b) before the check read.

The old runs 0, 1 and 2 have no vote. With the new refusal point, both arms pass 8 of 8 there as well.

## Step 2: the one read of the check noise

| limit | run 3 | run 4 | run 5 | mean | spread (SD) |
|---|---|---|---|---|---|
| refused clean beats, at most 2 % | 0.42 | 0.38 | 0.46 | 0.42 | 0.04 |
| refused PVCs, at most 5 % | 2.74 | 2.64 | 2.50 | 2.63 | 0.12 |
| found, at least 0.80 | 0.880 | 0.864 | 0.875 | 0.873 | 0.008 |
| clean false calls per hour, at most 1.5 | 0.50 | 0.72 | 0.30 | 0.51 | 0.21 |
| `em` false calls per hour, at most 5 | 0.99 | 0.82 | 0.57 | 0.79 | 0.21 |
| `ma` false calls per hour, at most 5 | 0.37 | 0.33 | 0.49 | 0.39 | 0.08 |
| `bw` false calls per hour, at most 5 | 0.14 | 0.23 | 0.18 | 0.18 | 0.05 |
| precision, at least 0.80 | 0.875 | 0.903 | 0.862 | 0.880 | 0.021 |

Two figures have no limit. The strict precision is 0.871, 0.901 and 0.860. The false calls on the arrhythmia records are 41, 30 and 46 per hour.

## The second verdict line: found inside told noise

**Fail**, as the plan expected.

| noise | found in told time, at least 0.80 | share of PVCs told, at least 0.50 |
|---|---|---|
| `em` | 0.55, 0.46, 0.54 | no limit |
| `ma` | 0.60, 0.54, 0.62 | 0.36, 0.37, 0.35: fail |
| `bw` | 0.70, 0.64, 0.72 | 0.84 in each run: pass |

So the caller stays quiet in noise, but it does not find enough PVCs there.

## What these figures do not show

- The 97 % point came from the plan 14 figures, on the same records. Many plans used these records, so the figures are optimistic.
- Earlier plans read the check noise. It is a development set.
- The merge of five callers for a new record has no development score of its own.

## The test of the frozen program

- **Same figures:** the program ran on all 53 clean development records, from the signal file on. I compared 3,399,615 fold scores with the stored ones. No call differs. Each run gives the stored figures.
- **Differences at the record ends:** 370 scores differ by more than 0.001, and the largest difference is 0.26. All 370 are within 12 beats of the start or end of a record. A constant fills the net window there. Its spectrum is rounding noise, and the logarithm makes that noise large.
- **Labels:** the label code gives the stored beat types, PVC counts and hours on all 53 records.
- **Dry run:** two made-up sets from development signals went through all steps. The stop rules for the record rate, the lead and a second read work.
- **Fault found there:** a flat record stopped the detector. The program now gives that record an empty beat list, as the plan says. Nine normal records gave the same beats before and after.

## Faults in this plan

- My first stamp (a0ea46d) lost the stop rule for a wrong lead or rate. I edited the wrong line. I put the rule back and stamped again (dc857aa), before any net or score.
- One net job stopped with a segmentation fault (exit 139) after it saved its nets. The kernel log has no GPU event. I ran the scoring step again. Two files from before the fault came out byte for byte the same.
