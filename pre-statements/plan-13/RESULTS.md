# Plan 13 results: the final arm fails, and the raw net logit is the strongest lead

The rules are in `PLAN13.md`, stamped before any score. All figures are development figures.

## Verdict

**Fail.** The final arm passes six of the seven limits in each run, on the check noise. It fails the main one.

- It finds 0.57 of the PVCs on clean records after refusal (0.526 to 0.603). The limit is 0.80.
- Inside check noise, in told time, it finds 0.24 (em), 0.43 (ma) and 0.56 (bw). The limit is 0.80 for each.
- Its false calls are low: 0 per hour on clean quiet records, and at most 1.7 in any check noise.
- Its precision on clean arrhythmia records is 0.971 to 0.986. The old line has 0.507.

No formula goes to a stamp. The blind sets stay closed.

The final arm already failed the found limit on clean records before the check read. I did the read because the stamped plan asks for each step.

## What the steps show

1. **The probe reproduces.** The unchanged code gives 0.805 found. My own version gives the same figures with the leaky split.
2. **The leak was small.** The corrected split gives 0.787, with the old nets and one seed.
3. **The nets matter more than the leak.** With three new net sets, the base finds 0.706 (0.616 to 0.777). No run reaches 0.80. So the 0.805 of the probe does not hold when the seeds change.
4. **The small net is the main gain.** A linear merge on the same inputs finds 0.288.
5. **The raw net logit gives the largest gain.** Arm W finds 0.930 (0.927 to 0.932), and the three runs agree.
6. **Mixed records make the caller strict.** They cut found from 0.77 to 0.58 on clean records, and raise the precision from 0.88 to 0.98.

## Why arm W did not join

Two of its three runs give 1.53 and 1.57 clean false calls per hour. The limit is 1.5. The stamped rule asks each run to keep it, so W is out. Arm B fails the same limit.

Arm W also has a cost. On clean arrhythmia records it gives 91 to 120 false calls per hour, with a precision of 0.708 to 0.762. That is better than the old line, and worse than the base (0.904 to 0.945).

W has no check read, and its fit noise figures are optimistic. It is a lead, not a result.

## The written formula

A score with 12 terms, fitted to the net, finds 0.55 on clean records before refusal. The net finds 0.58. So the mean loss is about 0.03, but one of the three runs gains and two lose. In `em` the precision falls from 0.64 to 0.40.

A person can compute the 12 terms by hand. But the inputs still come from the beat measures and the nets. The 12 terms also differ between folds.

## Limits of this result

- The nets saw both halves of the fit noise, so each fit noise figure is optimistic.
- The caller needs the full record. A live device cannot run it.
- The check noise is a development set, because plans 6 to 12 read it before.
- The formula step has no check read. I made three small choices for it after the check read of the final arm.
  - It samples 60000 rows.
  - It clips the output of the net at 8.
  - Each input has five fixed values.
- The check noise had one read, by one job with exit code 0.

## Tables

`report13.py` makes these tables.

- L: linear merge. T: one template per record.
- I: nets that saw the row. C: closed second path.
- W: raw logit. B: both logits.

### Arms, before refusal, fit noise (optimistic), mean (lowest to highest run)

| arm | found | clean false/h | em | ma | bw | arrhythmia false/h | precision | found, one quiet record left out: low, median, high |
|---|---|---|---|---|---|---|---|---|
| probe, leaky split, old nets | 0.805 | 0.06 | 1.02 | 0.76 | 0.24 | 35.8 | 0.876 | 0.792, 0.798, 0.830 |
| corrected split, old nets | 0.787 | 0.02 | 1.34 | 1.31 | 0.16 | 31.7 | 0.886 | 0.780, 0.783, 0.817 |
| base | 0.706 (0.616 to 0.777) | 0.14 (0.01 to 0.36) | 1.44 (0.97 to 2.05) | 0.69 (0.53 to 0.91) | 0.09 (0.06 to 0.15) | 20.0 (11.2 to 24.9) | 0.919 (0.904 to 0.945) | 0.693, 0.700, 0.787 |
| L | 0.288 (0.198 to 0.343) | 1.04 (0.94 to 1.18) | 0.13 (0.05 to 0.26) | 0.19 (0.13 to 0.27) | 0.04 (0.01 to 0.08) | 1.3 (1.2 to 1.4) | 0.985 (0.978 to 0.989) | 0.231, 0.243, 0.519 |
| T | 0.752 (0.672 to 0.795) | 0.20 (0.02 to 0.43) | 3.77 (1.40 to 4.98) | 1.35 (0.83 to 2.25) | 0.36 (0.27 to 0.44) | 29.4 (24.3 to 35.6) | 0.890 (0.875 to 0.898) | 0.739, 0.742, 0.809 |
| I | 0.694 (0.658 to 0.740) | 0.42 (0.03 to 0.87) | 2.08 (0.93 to 3.26) | 0.44 (0.26 to 0.57) | 0.85 (0.34 to 1.45) | 22.3 (19.1 to 26.2) | 0.907 (0.891 to 0.915) | 0.675, 0.686, 0.749 |
| W | 0.930 (0.927 to 0.932) | 1.12 (0.25 to 1.57) | 1.85 (0.45 to 3.67) | 0.89 (0.31 to 1.43) | 0.90 (0.24 to 1.36) | 108.7 (90.7 to 120.1) | 0.729 (0.708 to 0.762) | 0.927, 0.928, 0.939 |
| B | 0.891 (0.833 to 0.925) | 2.28 (1.69 to 3.23) | 0.76 (0.24 to 1.57) | 0.33 (0.21 to 0.45) | 1.21 (0.61 to 2.11) | 78.4 (65.6 to 91.7) | 0.781 (0.757 to 0.815) | 0.882, 0.883, 0.939 |
| C | 0.699 (0.685 to 0.711) | 0.06 (0.01 to 0.18) | 0.74 (0.32 to 1.19) | 0.39 (0.31 to 0.45) | 0.05 (0.03 to 0.07) | 19.8 (18.1 to 21.0) | 0.917 (0.914 to 0.922) | 0.681, 0.690, 0.754 |
| C and T | 0.773 (0.756 to 0.804) | 0.19 (0.05 to 0.46) | 5.83 (1.63 to 8.87) | 1.86 (1.06 to 2.98) | 0.40 (0.19 to 0.54) | 33.2 (27.0 to 40.9) | 0.880 (0.860 to 0.898) | 0.762, 0.768, 0.811 |

### The seven figures, held out, after refusal

| arm | run | refused clean | refused PVC | found | clean false/h | em | ma | bw | limits passed |
|---|---|---|---|---|---|---|---|---|---|
| final arm, check noise | 0 | 0.002 | 0.038 | 0.603 | 0.00 | 1.27 | 0.61 | 1.06 | 6 of 7 |
| final arm, check noise | 1 | 0.002 | 0.048 | 0.526 | 0.00 | 1.70 | 0.35 | 1.33 | 6 of 7 |
| final arm, check noise | 2 | 0.002 | 0.049 | 0.582 | 0.00 | 1.19 | 0.05 | 0.27 | 6 of 7 |
| final arm, fit noise | 0 | 0.002 | 0.038 | 0.603 | 0.00 | 2.30 | 0.59 | 0.33 | 6 of 7 |
| final arm, fit noise | 1 | 0.002 | 0.048 | 0.526 | 0.00 | 3.14 | 0.47 | 0.26 | 6 of 7 |
| final arm, fit noise | 2 | 0.002 | 0.049 | 0.582 | 0.00 | 1.63 | 0.17 | 0.00 | 6 of 7 |
| no mixed records, fit noise | 0 | 0.004 | 0.027 | 0.797 | 0.04 | 4.30 | 3.42 | 0.54 | 6 of 7 |
| no mixed records, fit noise | 1 | 0.004 | 0.042 | 0.748 | 0.08 | 1.04 | 1.46 | 0.27 | 6 of 7 |
| no mixed records, fit noise | 2 | 0.003 | 0.028 | 0.753 | 0.38 | 5.14 | 1.84 | 0.65 | 5 of 7 |
| formula, fit noise | 0 | 0.002 | 0.061 | 0.549 | 0.48 | 1.08 | 0.22 | 0.38 | 5 of 7 |
| formula, fit noise | 1 | 0.001 | 0.045 | 0.593 | 0.34 | 0.72 | 0.16 | 0.30 | 6 of 7 |
| formula, fit noise | 2 | 0.001 | 0.050 | 0.483 | 0.05 | 0.07 | 0.04 | 0.05 | 6 of 7 |

### PVCs by noise kind, mean (lowest to highest run)

| arm | noise | found, all PVCs | told share | found in told time | told time | false/h | precision |
|---|---|---|---|---|---|---|---|
| final arm, check noise | clean | 0.576 (0.530 to 0.609) | 0.953 (0.948 to 0.959) | 0.599 (0.553 to 0.629) | 0.972 (0.971 to 0.973) | 4.1 (2.5 to 5.8) | 0.978 (0.971 to 0.986) |
| final arm, check noise | em | 0.224 (0.206 to 0.249) | 0.908 (0.895 to 0.929) | 0.243 (0.227 to 0.272) | 0.938 (0.933 to 0.944) | 47.9 (23.4 to 75.2) | 0.612 (0.462 to 0.742) |
| final arm, check noise | ma | 0.334 (0.316 to 0.357) | 0.747 (0.725 to 0.773) | 0.427 (0.406 to 0.460) | 0.824 (0.814 to 0.837) | 2.5 (2.2 to 2.8) | 0.977 (0.974 to 0.979) |
| final arm, check noise | bw | 0.526 (0.496 to 0.551) | 0.937 (0.933 to 0.940) | 0.556 (0.524 to 0.582) | 0.968 (0.966 to 0.969) | 4.3 (3.4 to 5.1) | 0.974 (0.971 to 0.980) |
| final arm, fit noise | clean | 0.576 (0.530 to 0.609) | 0.953 (0.948 to 0.959) | 0.599 (0.553 to 0.629) | 0.972 (0.971 to 0.973) | 4.1 (2.5 to 5.8) | 0.978 (0.971 to 0.986) |
| final arm, fit noise | em | 0.248 (0.232 to 0.271) | 0.889 (0.880 to 0.907) | 0.275 (0.258 to 0.302) | 0.933 (0.928 to 0.940) | 47.6 (21.3 to 73.5) | 0.639 (0.497 to 0.780) |
| final arm, fit noise | ma | 0.315 (0.296 to 0.341) | 0.742 (0.719 to 0.770) | 0.408 (0.387 to 0.443) | 0.818 (0.808 to 0.830) | 2.6 (2.1 to 2.9) | 0.975 (0.971 to 0.977) |
| final arm, fit noise | bw | 0.536 (0.508 to 0.564) | 0.931 (0.927 to 0.936) | 0.571 (0.539 to 0.600) | 0.966 (0.964 to 0.967) | 4.4 (3.9 to 4.9) | 0.974 (0.973 to 0.977) |
| no mixed records, fit noise | clean | 0.773 (0.756 to 0.804) | 0.964 (0.954 to 0.969) | 0.795 (0.777 to 0.823) | 0.966 (0.958 to 0.976) | 33.2 (27.0 to 40.9) | 0.880 (0.860 to 0.898) |
| no mixed records, fit noise | em | 0.370 (0.349 to 0.410) | 0.812 (0.754 to 0.868) | 0.441 (0.393 to 0.488) | 0.902 (0.876 to 0.925) | 159.6 (106.7 to 217.4) | 0.431 (0.371 to 0.506) |
| no mixed records, fit noise | ma | 0.336 (0.319 to 0.369) | 0.569 (0.507 to 0.614) | 0.518 (0.466 to 0.551) | 0.694 (0.668 to 0.718) | 83.3 (59.6 to 119.4) | 0.568 (0.492 to 0.627) |
| no mixed records, fit noise | bw | 0.658 (0.630 to 0.706) | 0.907 (0.881 to 0.922) | 0.713 (0.679 to 0.753) | 0.955 (0.943 to 0.966) | 45.8 (35.3 to 53.5) | 0.819 (0.802 to 0.850) |
| formula, fit noise | clean | 0.549 (0.491 to 0.601) | 0.946 (0.937 to 0.953) | 0.573 (0.510 to 0.622) | 0.980 (0.979 to 0.982) | 7.3 (4.7 to 11.0) | 0.960 (0.945 to 0.970) |
| formula, fit noise | em | 0.219 (0.176 to 0.293) | 0.910 (0.901 to 0.917) | 0.235 (0.186 to 0.315) | 0.950 (0.947 to 0.956) | 101.7 (100.5 to 102.5) | 0.398 (0.351 to 0.472) |
| formula, fit noise | ma | 0.249 (0.211 to 0.308) | 0.751 (0.730 to 0.774) | 0.320 (0.262 to 0.395) | 0.850 (0.839 to 0.868) | 14.9 (12.4 to 16.4) | 0.837 (0.806 to 0.855) |
| formula, fit noise | bw | 0.469 (0.411 to 0.534) | 0.928 (0.921 to 0.934) | 0.500 (0.436 to 0.566) | 0.976 (0.974 to 0.978) | 4.6 (3.1 to 7.3) | 0.971 (0.958 to 0.978) |
