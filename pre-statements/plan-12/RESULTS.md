# Plan 12 results: the merged caller fails, and the probe is neither confirmed nor refuted

The rules are in `PLAN12.md`, stamped before any score. The small choices are in `PLAN12-DETAILS.md`. All figures are development figures.

## Verdict

**Fail.** No run of the primary caller (merged, P8 nets) meets every limit, held out. So no formula goes to a stamp, and the blind sets stay closed.

- The primary caller finds 0.117 of the PVCs on clean records (0.099 to 0.135). The limit is 0.80.
- Its false calls on clean quiet records are 3.1 to 8.1 per hour. The limit is 1.5.
- It refuses 0.059 to 0.064 of the PVCs. The limit is 0.05.
- Inside check noise it finds 0.021 (em), 0.078 (ma) and 0.068 (bw) in told time. The limit is 0.80 for each.

## What the comparison shows

- **The old line stays far better at finding PVCs.** It finds 0.872 on clean records after refusal, and 0.843 to 0.885 in told time inside noise. It meets that limit for each kind of noise.
- **The old line still fails.** It refuses 0.021 of the clean beats, and it gives 22.5 false calls per readable hour in `em`. Its told share in `ma` is 0.158, below 0.50. In `bw` it is 0.513, which passes.
- **The old line gives many false calls on arrhythmia records.** On clean records it gives 270 per hour, with a precision of 0.507. In `em` the precision is 0.214. No limit of the study measured this before.
- **The merged caller is precise, but nearly silent.** Its precision on clean arrhythmia records is 0.907.
- The old line never trained on mixed arrhythmia records. The merged caller trained on them, with the fit noise.
- F2 nets give 0.119 found and F2M nets give 0.036. More PVCs inside noise in the net rows did not help.

## "Cannot tell" does not work

The merged caller tells 0.89 to 0.94 of the PVCs inside noise, and misses nearly all of them. The rule should make a silent caller refuse. The likely reason is the limit, which follows the unexplained share around real PVCs. A caller that misses PVCs makes that share high, so its own misses loosen the limit. I did not test this reason.

## The ideas (fit noise, `plan-12-ideas.json`)

Three groups earn a place by the stamped rule: A (loss 0.021), R (0.020) and N (0.064). S and H do not. The raw net logit in place of the scaled one finds more: 0.208 against 0.066.

## Why the caller is weak

I found these causes on the fit noise, after the stamp. They are leads, not results of the plan.

- The record scale shrinks the net logit of a PVC in a record with many PVCs.
- The merge is a linear score. One quiet record with large artefacts sets its threshold.
- The probe of Kestrel differs in its merge, its template and its net rows. Order [number removed] did not name these three parts. So plan 12 does not refute the probe, and does not confirm it. Plan 13 tests that.

## Run notes

- The check noise had one read, by one job with exit code 0. No design change followed.
- The job for the last net set (F2M, run 2) stopped with a memory error. All 16 nets were complete by then, and it had begun to score. The kernel log shows no GPU timeout or reset. I ran it again from its saved nets. Two files from before the stop came out byte for byte the same.
- Refused PVC counts read the detector hits. A PVC with no detector beat counts as missed in every found figure.

## Tables

"Geometry" has no net. "Before" is before refusal, and "told" is outside "cannot tell". The strict figure also counts a call with no annotation within 150 ms. `report12.py` makes these tables from `plan-12-final.json`.

### The seven figures, held out

| caller | run | refused clean | refused PVC | found | clean false/h | em | ma | bw | limits passed |
|---|---|---|---|---|---|---|---|---|---|
| old line F2B x R2 | frozen | 0.021 | 0.016 | 0.872 | 1.11 | 22.49 | 0.55 | 0.40 | 5 of 7 |
| geometry | 0 | 0.000 | 0.062 | 0.001 | 3.23 | 2.66 | 2.50 | 2.86 | 4 of 7 |
| geometry | 1 | 0.000 | 0.062 | 0.001 | 3.04 | 2.48 | 2.27 | 2.65 | 4 of 7 |
| geometry | 2 | 0.000 | 0.062 | 0.001 | 3.14 | 2.56 | 2.37 | 2.71 | 4 of 7 |
| merged P8 | 0 | 0.000 | 0.064 | 0.099 | 7.18 | 5.45 | 4.15 | 3.39 | 3 of 7 |
| merged P8 | 1 | 0.000 | 0.059 | 0.135 | 3.11 | 4.42 | 3.29 | 1.51 | 4 of 7 |
| merged P8 | 2 | 0.000 | 0.061 | 0.118 | 8.12 | 5.07 | 4.40 | 5.55 | 2 of 7 |
| nets P8 | 0 | 0.001 | 0.062 | 0.039 | 1.03 | 1.14 | 0.20 | 0.17 | 5 of 7 |
| nets P8 | 1 | 0.001 | 0.061 | 0.077 | 0.38 | 1.04 | 0.52 | 0.04 | 5 of 7 |
| nets P8 | 2 | 0.000 | 0.061 | 0.052 | 6.13 | 4.20 | 1.03 | 1.20 | 4 of 7 |
| merged F2 | 0 | 0.000 | 0.062 | 0.136 | 2.80 | 3.52 | 3.37 | 0.70 | 4 of 7 |
| merged F2 | 1 | 0.000 | 0.060 | 0.094 | 2.57 | 3.83 | 2.83 | 2.64 | 4 of 7 |
| merged F2 | 2 | 0.000 | 0.061 | 0.127 | 4.47 | 3.46 | 3.51 | 2.57 | 4 of 7 |
| nets F2 | 0 | 0.001 | 0.061 | 0.043 | 1.33 | 1.00 | 0.72 | 0.09 | 5 of 7 |
| nets F2 | 1 | 0.001 | 0.062 | 0.087 | 0.80 | 2.80 | 0.45 | 0.11 | 5 of 7 |
| nets F2 | 2 | 0.001 | 0.062 | 0.044 | 0.90 | 0.12 | 0.62 | 0.19 | 5 of 7 |
| merged F2M | 0 | 0.000 | 0.061 | 0.037 | 14.02 | 3.07 | 9.09 | 9.38 | 2 of 7 |
| merged F2M | 1 | 0.000 | 0.061 | 0.038 | 13.39 | 3.19 | 11.27 | 11.89 | 2 of 7 |
| merged F2M | 2 | 0.000 | 0.061 | 0.033 | 12.39 | 2.76 | 10.10 | 10.36 | 2 of 7 |
| nets F2M | 0 | 0.000 | 0.061 | 0.033 | 14.47 | 0.00 | 1.77 | 2.78 | 4 of 7 |
| nets F2M | 1 | 0.000 | 0.061 | 0.036 | 13.03 | 0.00 | 5.59 | 8.89 | 2 of 7 |
| nets F2M | 2 | 0.000 | 0.061 | 0.041 | 12.06 | 0.00 | 7.14 | 7.80 | 2 of 7 |

### PVCs inside noise, held out, check noise, mean (lowest to highest run)

| caller | noise | found, all PVCs | told share of PVCs | found in told time | told share of time |
|---|---|---|---|---|---|
| old line F2B x R2 | clean | 0.885 | 0.985 | 0.885 | 0.948 |
| old line F2B x R2 | em | 0.672 | 0.433 | 0.847 | 0.320 |
| old line F2B x R2 | ma | 0.322 | 0.158 | 0.885 | 0.138 |
| old line F2B x R2 | bw | 0.735 | 0.513 | 0.843 | 0.412 |
| geometry | clean | 0.001 (0.001 to 0.001) | 0.937 (0.937 to 0.937) | 0.001 (0.001 to 0.001) | 0.979 (0.979 to 0.979) |
| geometry | em | 0.000 (0.000 to 0.000) | 0.942 (0.941 to 0.942) | 0.000 (0.000 to 0.000) | 0.978 (0.978 to 0.978) |
| geometry | ma | 0.004 (0.004 to 0.004) | 0.899 (0.898 to 0.899) | 0.004 (0.004 to 0.005) | 0.954 (0.954 to 0.954) |
| geometry | bw | 0.001 (0.001 to 0.001) | 0.934 (0.934 to 0.934) | 0.001 (0.001 to 0.001) | 0.978 (0.978 to 0.978) |
| merged P8 | clean | 0.117 (0.099 to 0.135) | 0.938 (0.935 to 0.940) | 0.125 (0.106 to 0.143) | 0.978 (0.977 to 0.979) |
| merged P8 | em | 0.020 (0.018 to 0.022) | 0.937 (0.934 to 0.938) | 0.021 (0.019 to 0.024) | 0.976 (0.975 to 0.976) |
| merged P8 | ma | 0.069 (0.049 to 0.090) | 0.887 (0.883 to 0.890) | 0.078 (0.056 to 0.101) | 0.948 (0.947 to 0.949) |
| merged P8 | bw | 0.063 (0.048 to 0.074) | 0.932 (0.929 to 0.936) | 0.068 (0.052 to 0.080) | 0.977 (0.976 to 0.977) |
| nets P8 | clean | 0.056 (0.039 to 0.077) | 0.938 (0.937 to 0.938) | 0.060 (0.042 to 0.082) | 0.979 (0.979 to 0.980) |
| nets P8 | em | 0.008 (0.003 to 0.014) | 0.942 (0.942 to 0.943) | 0.009 (0.004 to 0.015) | 0.978 (0.978 to 0.978) |
| nets P8 | ma | 0.019 (0.008 to 0.038) | 0.906 (0.901 to 0.915) | 0.021 (0.008 to 0.042) | 0.955 (0.954 to 0.956) |
| nets P8 | bw | 0.018 (0.013 to 0.023) | 0.935 (0.934 to 0.936) | 0.019 (0.014 to 0.025) | 0.979 (0.979 to 0.979) |
| merged F2 | clean | 0.119 (0.094 to 0.136) | 0.938 (0.937 to 0.939) | 0.127 (0.101 to 0.145) | 0.978 (0.978 to 0.979) |
| merged F2 | em | 0.019 (0.017 to 0.023) | 0.938 (0.934 to 0.942) | 0.021 (0.018 to 0.025) | 0.976 (0.976 to 0.977) |
| merged F2 | ma | 0.062 (0.048 to 0.090) | 0.890 (0.885 to 0.899) | 0.069 (0.053 to 0.101) | 0.950 (0.948 to 0.952) |
| merged F2 | bw | 0.054 (0.045 to 0.069) | 0.935 (0.933 to 0.935) | 0.058 (0.048 to 0.074) | 0.977 (0.976 to 0.978) |
| nets F2 | clean | 0.058 (0.043 to 0.087) | 0.938 (0.937 to 0.938) | 0.062 (0.046 to 0.093) | 0.979 (0.979 to 0.979) |
| nets F2 | em | 0.008 (0.007 to 0.009) | 0.943 (0.942 to 0.944) | 0.008 (0.007 to 0.010) | 0.978 (0.978 to 0.978) |
| nets F2 | ma | 0.016 (0.010 to 0.019) | 0.908 (0.903 to 0.910) | 0.017 (0.011 to 0.021) | 0.955 (0.955 to 0.956) |
| nets F2 | bw | 0.022 (0.016 to 0.027) | 0.936 (0.935 to 0.937) | 0.023 (0.017 to 0.029) | 0.979 (0.979 to 0.979) |
| merged F2M | clean | 0.036 (0.033 to 0.038) | 0.939 (0.938 to 0.939) | 0.039 (0.036 to 0.041) | 0.979 (0.979 to 0.979) |
| merged F2M | em | 0.009 (0.007 to 0.010) | 0.943 (0.943 to 0.943) | 0.009 (0.008 to 0.010) | 0.978 (0.978 to 0.978) |
| merged F2M | ma | 0.012 (0.011 to 0.013) | 0.899 (0.899 to 0.900) | 0.014 (0.012 to 0.014) | 0.954 (0.954 to 0.954) |
| merged F2M | bw | 0.021 (0.019 to 0.021) | 0.936 (0.936 to 0.937) | 0.022 (0.021 to 0.023) | 0.979 (0.979 to 0.979) |
| nets F2M | clean | 0.037 (0.033 to 0.041) | 0.938 (0.938 to 0.938) | 0.039 (0.036 to 0.044) | 0.979 (0.979 to 0.979) |
| nets F2M | em | 0.002 (0.000 to 0.004) | 0.944 (0.944 to 0.944) | 0.002 (0.000 to 0.004) | 0.978 (0.978 to 0.978) |
| nets F2M | ma | 0.001 (0.000 to 0.002) | 0.902 (0.902 to 0.902) | 0.001 (0.000 to 0.002) | 0.955 (0.955 to 0.955) |
| nets F2M | bw | 0.017 (0.013 to 0.021) | 0.936 (0.936 to 0.936) | 0.018 (0.013 to 0.023) | 0.979 (0.979 to 0.979) |

### False PVC calls on the arrhythmia records, held out, mean (lowest to highest run)

| caller | noise | false/h, before | false/h, told | precision, before | precision, told | strict false/h, before | strict precision, before |
|---|---|---|---|---|---|---|---|
| old line F2B x R2 | clean | 269.7 | 278.8 | 0.507 | 0.508 | 273.0 | 0.504 |
| old line F2B x R2 | em | 771.3 | 1436.4 | 0.214 | 0.200 | 1051.4 | 0.167 |
| old line F2B x R2 | ma | 114.4 | 335.2 | 0.468 | 0.486 | 134.5 | 0.428 |
| old line F2B x R2 | bw | 323.5 | 513.8 | 0.416 | 0.390 | 333.6 | 0.408 |
| geometry | clean | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) |
| geometry | em | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.694 (0.667 to 0.750) | 0.694 (0.667 to 0.750) | 0.4 (0.4 to 0.4) | 0.224 (0.200 to 0.273) |
| geometry | ma | 0.1 (0.1 to 0.1) | 0.1 (0.1 to 0.1) | 0.898 (0.893 to 0.903) | 0.898 (0.893 to 0.903) | 0.3 (0.3 to 0.3) | 0.790 (0.781 to 0.800) |
| geometry | bw | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) |
| merged P8 | clean | 3.7 (2.5 to 5.2) | 3.8 (2.6 to 5.2) | 0.907 (0.878 to 0.943) | 0.907 (0.879 to 0.943) | 4.6 (3.1 to 6.2) | 0.887 (0.857 to 0.931) |
| merged P8 | em | 0.5 (0.4 to 0.6) | 0.4 (0.3 to 0.6) | 0.930 (0.905 to 0.945) | 0.940 (0.912 to 0.958) | 1.5 (1.1 to 1.6) | 0.811 (0.775 to 0.847) |
| merged P8 | ma | 0.6 (0.5 to 0.7) | 0.6 (0.5 to 0.7) | 0.973 (0.969 to 0.978) | 0.973 (0.971 to 0.978) | 1.0 (0.8 to 1.3) | 0.953 (0.944 to 0.964) |
| merged P8 | bw | 0.2 (0.0 to 0.5) | 0.2 (0.0 to 0.5) | 0.986 (0.971 to 0.998) | 0.986 (0.971 to 0.998) | 0.3 (0.0 to 0.6) | 0.981 (0.960 to 0.998) |
| nets P8 | clean | 10.7 (7.9 to 12.5) | 11.0 (8.1 to 12.8) | 0.616 (0.566 to 0.672) | 0.616 (0.566 to 0.672) | 11.8 (9.0 to 13.9) | 0.592 (0.540 to 0.656) |
| nets P8 | em | 2.0 (1.0 to 3.3) | 2.1 (1.0 to 3.3) | 0.551 (0.522 to 0.569) | 0.551 (0.522 to 0.569) | 2.7 (1.3 to 4.2) | 0.484 (0.453 to 0.508) |
| nets P8 | ma | 2.3 (1.9 to 2.6) | 2.4 (1.9 to 2.8) | 0.666 (0.559 to 0.820) | 0.666 (0.559 to 0.819) | 2.4 (1.9 to 2.8) | 0.651 (0.559 to 0.810) |
| nets P8 | bw | 1.4 (0.6 to 2.5) | 1.4 (0.6 to 2.6) | 0.824 (0.742 to 0.876) | 0.824 (0.742 to 0.876) | 1.5 (0.6 to 3.0) | 0.809 (0.706 to 0.868) |
| merged F2 | clean | 3.1 (2.5 to 3.9) | 3.2 (2.5 to 3.9) | 0.922 (0.917 to 0.928) | 0.923 (0.917 to 0.928) | 3.9 (3.0 to 4.7) | 0.907 (0.900 to 0.913) |
| merged F2 | em | 0.4 (0.3 to 0.5) | 0.4 (0.2 to 0.5) | 0.937 (0.917 to 0.952) | 0.943 (0.924 to 0.960) | 1.3 (0.9 to 2.1) | 0.830 (0.777 to 0.862) |
| merged F2 | ma | 0.3 (0.2 to 0.5) | 0.4 (0.2 to 0.5) | 0.982 (0.979 to 0.985) | 0.983 (0.982 to 0.985) | 0.7 (0.5 to 1.0) | 0.966 (0.962 to 0.970) |
| merged F2 | bw | 0.2 (0.0 to 0.3) | 0.2 (0.0 to 0.3) | 0.990 (0.981 to 1.000) | 0.990 (0.981 to 1.000) | 0.3 (0.0 to 0.5) | 0.984 (0.966 to 1.000) |
| nets F2 | clean | 11.1 (9.3 to 13.2) | 11.3 (9.5 to 13.5) | 0.608 (0.507 to 0.717) | 0.608 (0.507 to 0.717) | 12.2 (10.4 to 14.2) | 0.586 (0.489 to 0.698) |
| nets F2 | em | 1.9 (0.9 to 2.7) | 2.0 (0.9 to 2.8) | 0.573 (0.495 to 0.708) | 0.573 (0.495 to 0.708) | 2.4 (1.2 to 3.4) | 0.519 (0.457 to 0.639) |
| nets F2 | ma | 1.6 (1.3 to 2.0) | 1.7 (1.3 to 2.1) | 0.737 (0.657 to 0.824) | 0.737 (0.657 to 0.824) | 1.7 (1.3 to 2.0) | 0.730 (0.645 to 0.819) |
| nets F2 | bw | 0.6 (0.6 to 0.7) | 0.6 (0.6 to 0.7) | 0.912 (0.887 to 0.926) | 0.912 (0.887 to 0.926) | 0.7 (0.6 to 0.8) | 0.903 (0.859 to 0.926) |
| merged F2M | clean | 0.3 (0.0 to 0.5) | 0.4 (0.0 to 0.6) | 0.971 (0.957 to 0.996) | 0.971 (0.957 to 0.996) | 0.5 (0.2 to 0.7) | 0.956 (0.943 to 0.979) |
| merged F2M | em | 0.2 (0.1 to 0.2) | 0.2 (0.1 to 0.2) | 0.941 (0.925 to 0.957) | 0.941 (0.925 to 0.957) | 0.2 (0.1 to 0.3) | 0.925 (0.907 to 0.957) |
| merged F2M | ma | 0.1 (0.0 to 0.2) | 0.1 (0.0 to 0.2) | 0.977 (0.956 to 0.989) | 0.977 (0.956 to 0.989) | 0.2 (0.1 to 0.2) | 0.962 (0.945 to 0.978) |
| merged F2M | bw | 0.4 (0.3 to 0.5) | 0.4 (0.3 to 0.5) | 0.943 (0.937 to 0.950) | 0.943 (0.937 to 0.950) | 0.5 (0.5 to 0.6) | 0.926 (0.918 to 0.937) |
| nets F2M | clean | 0.6 (0.3 to 0.7) | 0.6 (0.3 to 0.7) | 0.952 (0.939 to 0.976) | 0.952 (0.939 to 0.976) | 0.9 (0.5 to 1.2) | 0.930 (0.903 to 0.963) |
| nets F2M | em | 0.0 (0.0 to 0.1) | 0.0 (0.0 to 0.1) | 0.956 (0.905 to 1.000) | 0.956 (0.905 to 1.000) | 0.0 (0.0 to 0.1) | 0.956 (0.905 to 1.000) |
| nets F2M | ma | 0.2 (0.0 to 0.3) | 0.2 (0.0 to 0.3) | 0.472 (0.250 to 0.917) | 0.472 (0.250 to 0.917) | 0.2 (0.1 to 0.4) | 0.384 (0.167 to 0.786) |
| nets F2M | bw | 0.5 (0.2 to 1.0) | 0.5 (0.2 to 1.0) | 0.915 (0.874 to 0.946) | 0.915 (0.874 to 0.946) | 0.7 (0.3 to 1.3) | 0.888 (0.839 to 0.935) |

### Quiet records before refusal, held out, mean (lowest to highest run)

| caller | found | clean false/h | em | ma | bw |
|---|---|---|---|---|---|
| old line F2B x R2 | 0.885 | 2.20 | 54.90 | 1.21 | 3.11 |
| geometry | 0.001 (0.001 to 0.001) | 3.14 (3.05 to 3.24) | 2.57 (2.48 to 2.66) | 2.38 (2.27 to 2.50) | 2.74 (2.65 to 2.86) |
| merged P8 | 0.117 (0.099 to 0.135) | 6.15 (3.11 to 8.13) | 4.99 (4.43 to 5.45) | 3.95 (3.30 to 4.41) | 3.49 (1.53 to 5.55) |
| nets P8 | 0.056 (0.039 to 0.077) | 2.52 (0.38 to 6.13) | 2.13 (1.04 to 4.21) | 0.58 (0.20 to 1.03) | 0.47 (0.04 to 1.21) |
| merged F2 | 0.119 (0.094 to 0.136) | 3.29 (2.57 to 4.48) | 3.61 (3.46 to 3.83) | 3.24 (2.83 to 3.51) | 1.98 (0.70 to 2.65) |
| nets F2 | 0.058 (0.043 to 0.087) | 1.01 (0.80 to 1.33) | 1.31 (0.12 to 2.80) | 0.60 (0.45 to 0.72) | 0.13 (0.09 to 0.19) |
| merged F2M | 0.036 (0.033 to 0.038) | 13.27 (12.39 to 14.02) | 3.01 (2.76 to 3.19) | 10.15 (9.08 to 11.26) | 10.54 (9.38 to 11.89) |
| nets F2M | 0.037 (0.033 to 0.041) | 13.18 (12.06 to 14.47) | 0.00 (0.00 to 0.00) | 4.83 (1.77 to 7.13) | 6.49 (2.79 to 8.89) |

### The seven figures, all data

| caller | run | refused clean | refused PVC | found | clean false/h | em | ma | bw | limits passed |
|---|---|---|---|---|---|---|---|---|---|
| old line F2B x R2 | frozen | 0.008 | 0.000 | 0.964 | 0.14 | 14.24 | 0.47 | 0.28 | 6 of 7 |
| geometry | 0 | 0.001 | 0.048 | 0.000 | 0.18 | 0.09 | 0.11 | 0.12 | 6 of 7 |
| geometry | 1 | 0.001 | 0.049 | 0.000 | 0.19 | 0.09 | 0.12 | 0.12 | 6 of 7 |
| geometry | 2 | 0.001 | 0.049 | 0.000 | 0.20 | 0.10 | 0.13 | 0.13 | 6 of 7 |
| merged P8 | 0 | 0.001 | 0.045 | 0.094 | 0.14 | 0.02 | 0.02 | 0.06 | 6 of 7 |
| merged P8 | 1 | 0.000 | 0.040 | 0.279 | 2.64 | 0.54 | 0.44 | 1.12 | 5 of 7 |
| merged P8 | 2 | 0.001 | 0.047 | 0.066 | 0.09 | 0.00 | 0.00 | 0.01 | 6 of 7 |
| nets P8 | 0 | 0.001 | 0.045 | 0.076 | 0.29 | 0.47 | 0.01 | 0.01 | 6 of 7 |
| nets P8 | 1 | 0.000 | 0.042 | 0.313 | 3.07 | 3.83 | 0.53 | 0.46 | 5 of 7 |
| nets P8 | 2 | 0.001 | 0.050 | 0.048 | 0.03 | 0.00 | 0.00 | 0.00 | 6 of 7 |
| merged F2 | 0 | 0.000 | 0.042 | 0.216 | 3.73 | 0.58 | 0.56 | 1.23 | 5 of 7 |
| merged F2 | 1 | 0.000 | 0.036 | 0.289 | 4.81 | 0.76 | 0.55 | 1.14 | 5 of 7 |
| merged F2 | 2 | 0.001 | 0.043 | 0.150 | 0.90 | 0.04 | 0.09 | 0.11 | 6 of 7 |
| nets F2 | 0 | 0.001 | 0.047 | 0.071 | 1.78 | 0.64 | 0.01 | 0.02 | 5 of 7 |
| nets F2 | 1 | 0.000 | 0.041 | 0.227 | 5.31 | 1.78 | 0.03 | 0.08 | 5 of 7 |
| nets F2 | 2 | 0.001 | 0.042 | 0.181 | 0.70 | 1.00 | 1.36 | 0.12 | 6 of 7 |
| merged F2M | 0 | 0.001 | 0.050 | 0.010 | 0.00 | 0.00 | 0.00 | 0.00 | 6 of 7 |
| merged F2M | 1 | 0.001 | 0.050 | 0.009 | 0.01 | 0.00 | 0.00 | 0.00 | 6 of 7 |
| merged F2M | 2 | 0.001 | 0.050 | 0.010 | 0.00 | 0.00 | 0.00 | 0.00 | 6 of 7 |
| nets F2M | 0 | 0.001 | 0.050 | 0.011 | 0.03 | 0.00 | 0.00 | 0.00 | 6 of 7 |
| nets F2M | 1 | 0.001 | 0.050 | 0.013 | 0.04 | 0.00 | 0.00 | 0.00 | 6 of 7 |
| nets F2M | 2 | 0.001 | 0.050 | 0.011 | 0.01 | 0.00 | 0.00 | 0.00 | 6 of 7 |

### PVCs inside noise, all data, check noise, mean (lowest to highest run)

| caller | noise | found, all PVCs | told share of PVCs | found in told time | told share of time |
|---|---|---|---|---|---|
| old line F2B x R2 | clean | 0.964 | 1.000 | 0.964 | 0.998 |
| old line F2B x R2 | em | 0.745 | 0.560 | 0.910 | 0.453 |
| old line F2B x R2 | ma | 0.366 | 0.190 | 0.946 | 0.203 |
| old line F2B x R2 | bw | 0.811 | 0.672 | 0.948 | 0.604 |
| geometry | clean | 0.000 (0.000 to 0.000) | 0.951 (0.951 to 0.952) | 0.000 (0.000 to 0.000) | 0.982 (0.982 to 0.982) |
| geometry | em | 0.000 (0.000 to 0.000) | 0.956 (0.956 to 0.956) | 0.000 (0.000 to 0.000) | 0.983 (0.983 to 0.983) |
| geometry | ma | 0.001 (0.001 to 0.001) | 0.917 (0.917 to 0.918) | 0.001 (0.001 to 0.001) | 0.960 (0.960 to 0.960) |
| geometry | bw | 0.000 (0.000 to 0.000) | 0.952 (0.952 to 0.952) | 0.000 (0.000 to 0.000) | 0.982 (0.982 to 0.982) |
| merged P8 | clean | 0.147 (0.066 to 0.279) | 0.956 (0.953 to 0.959) | 0.153 (0.069 to 0.291) | 0.983 (0.982 to 0.983) |
| merged P8 | em | 0.008 (0.000 to 0.021) | 0.954 (0.951 to 0.956) | 0.008 (0.000 to 0.022) | 0.982 (0.981 to 0.983) |
| merged P8 | ma | 0.031 (0.000 to 0.079) | 0.917 (0.913 to 0.920) | 0.034 (0.000 to 0.086) | 0.958 (0.956 to 0.960) |
| merged P8 | bw | 0.026 (0.001 to 0.074) | 0.950 (0.947 to 0.952) | 0.028 (0.001 to 0.078) | 0.982 (0.981 to 0.982) |
| nets P8 | clean | 0.146 (0.048 to 0.313) | 0.954 (0.950 to 0.958) | 0.152 (0.051 to 0.327) | 0.983 (0.981 to 0.984) |
| nets P8 | em | 0.006 (0.000 to 0.015) | 0.955 (0.954 to 0.956) | 0.006 (0.000 to 0.016) | 0.982 (0.982 to 0.983) |
| nets P8 | ma | 0.017 (0.000 to 0.036) | 0.919 (0.917 to 0.920) | 0.019 (0.000 to 0.039) | 0.960 (0.959 to 0.960) |
| nets P8 | bw | 0.017 (0.000 to 0.044) | 0.951 (0.950 to 0.952) | 0.018 (0.000 to 0.046) | 0.982 (0.981 to 0.983) |
| merged F2 | clean | 0.218 (0.150 to 0.289) | 0.959 (0.956 to 0.964) | 0.227 (0.157 to 0.300) | 0.984 (0.983 to 0.985) |
| merged F2 | em | 0.017 (0.002 to 0.029) | 0.955 (0.954 to 0.956) | 0.017 (0.002 to 0.031) | 0.982 (0.981 to 0.982) |
| merged F2 | ma | 0.077 (0.058 to 0.094) | 0.924 (0.918 to 0.927) | 0.083 (0.063 to 0.102) | 0.959 (0.957 to 0.961) |
| merged F2 | bw | 0.071 (0.042 to 0.087) | 0.953 (0.950 to 0.956) | 0.074 (0.044 to 0.091) | 0.983 (0.982 to 0.984) |
| nets F2 | clean | 0.160 (0.071 to 0.228) | 0.956 (0.953 to 0.958) | 0.167 (0.074 to 0.237) | 0.984 (0.984 to 0.984) |
| nets F2 | em | 0.003 (0.002 to 0.003) | 0.955 (0.954 to 0.956) | 0.003 (0.003 to 0.003) | 0.982 (0.982 to 0.983) |
| nets F2 | ma | 0.031 (0.016 to 0.052) | 0.922 (0.918 to 0.928) | 0.033 (0.017 to 0.056) | 0.961 (0.959 to 0.962) |
| nets F2 | bw | 0.034 (0.021 to 0.050) | 0.952 (0.951 to 0.953) | 0.036 (0.022 to 0.052) | 0.983 (0.983 to 0.984) |
| merged F2M | clean | 0.010 (0.009 to 0.010) | 0.950 (0.950 to 0.950) | 0.010 (0.009 to 0.011) | 0.981 (0.981 to 0.981) |
| merged F2M | em | 0.000 (0.000 to 0.000) | 0.956 (0.956 to 0.956) | 0.000 (0.000 to 0.000) | 0.983 (0.983 to 0.983) |
| merged F2M | ma | 0.000 (0.000 to 0.000) | 0.917 (0.917 to 0.917) | 0.000 (0.000 to 0.000) | 0.960 (0.960 to 0.960) |
| merged F2M | bw | 0.000 (0.000 to 0.000) | 0.950 (0.950 to 0.950) | 0.000 (0.000 to 0.000) | 0.981 (0.981 to 0.981) |
| nets F2M | clean | 0.012 (0.011 to 0.013) | 0.950 (0.950 to 0.950) | 0.012 (0.011 to 0.014) | 0.981 (0.981 to 0.981) |
| nets F2M | em | 0.000 (0.000 to 0.000) | 0.956 (0.956 to 0.956) | 0.000 (0.000 to 0.000) | 0.983 (0.983 to 0.983) |
| nets F2M | ma | 0.000 (0.000 to 0.000) | 0.917 (0.917 to 0.917) | 0.000 (0.000 to 0.000) | 0.960 (0.960 to 0.960) |
| nets F2M | bw | 0.000 (0.000 to 0.001) | 0.950 (0.950 to 0.950) | 0.000 (0.000 to 0.001) | 0.981 (0.981 to 0.981) |

### False PVC calls on the arrhythmia records, all data, mean (lowest to highest run)

| caller | noise | false/h, before | false/h, told | precision, before | precision, told | strict false/h, before | strict precision, before |
|---|---|---|---|---|---|---|---|
| old line F2B x R2 | clean | 102.1 | 98.9 | 0.747 | 0.754 | 106.2 | 0.740 |
| old line F2B x R2 | em | 896.3 | 1517.8 | 0.206 | 0.188 | 1187.4 | 0.164 |
| old line F2B x R2 | ma | 91.8 | 240.2 | 0.555 | 0.536 | 110.8 | 0.508 |
| old line F2B x R2 | bw | 251.3 | 358.6 | 0.502 | 0.479 | 264.1 | 0.490 |
| geometry | clean | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) |
| geometry | em | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | n/a | n/a | 0.1 (0.0 to 0.1) | 0.000 (0.000 to 0.000) |
| geometry | ma | 0.1 (0.1 to 0.1) | 0.1 (0.1 to 0.1) | 0.714 (0.714 to 0.714) | 0.714 (0.714 to 0.714) | 0.2 (0.2 to 0.2) | 0.556 (0.556 to 0.556) |
| geometry | bw | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) |
| merged P8 | clean | 2.2 (0.1 to 4.7) | 2.2 (0.1 to 4.8) | 0.963 (0.946 to 0.993) | 0.963 (0.946 to 0.993) | 2.7 (0.3 to 5.8) | 0.953 (0.935 to 0.985) |
| merged P8 | em | 0.0 (0.0 to 0.1) | 0.0 (0.0 to 0.1) | 0.990 (0.980 to 1.000) | 0.990 (0.980 to 1.000) | 0.2 (0.0 to 0.4) | 0.935 (0.929 to 0.942) |
| merged P8 | ma | 0.0 (0.0 to 0.1) | 0.0 (0.0 to 0.1) | 0.998 (0.994 to 1.000) | 0.998 (0.994 to 1.000) | 0.1 (0.0 to 0.2) | 0.997 (0.991 to 1.000) |
| merged P8 | bw | 0.0 (0.0 to 0.1) | 0.0 (0.0 to 0.1) | 0.999 (0.996 to 1.000) | 0.999 (0.996 to 1.000) | 0.0 (0.0 to 0.1) | 0.999 (0.996 to 1.000) |
| nets P8 | clean | 11.9 (2.7 to 21.7) | 12.1 (2.8 to 22.0) | 0.781 (0.678 to 0.847) | 0.781 (0.678 to 0.847) | 12.9 (3.1 to 23.3) | 0.765 (0.657 to 0.830) |
| nets P8 | em | 1.5 (0.0 to 4.3) | 1.6 (0.0 to 4.4) | 0.617 (0.525 to 0.708) | 0.615 (0.523 to 0.708) | 1.9 (0.0 to 5.0) | 0.526 (0.486 to 0.567) |
| nets P8 | ma | 1.5 (0.0 to 3.9) | 1.5 (0.0 to 4.1) | 0.828 (0.742 to 0.914) | 0.828 (0.742 to 0.914) | 1.5 (0.0 to 4.0) | 0.826 (0.737 to 0.914) |
| nets P8 | bw | 1.6 (0.0 to 4.8) | 1.7 (0.0 to 4.8) | 0.895 (0.744 to 1.000) | 0.895 (0.744 to 1.000) | 2.0 (0.0 to 5.8) | 0.882 (0.704 to 1.000) |
| merged F2 | clean | 4.1 (2.4 to 6.8) | 4.2 (2.4 to 6.9) | 0.942 (0.909 to 0.965) | 0.942 (0.909 to 0.965) | 5.1 (3.1 to 8.1) | 0.929 (0.893 to 0.957) |
| merged F2 | em | 0.1 (0.0 to 0.1) | 0.1 (0.0 to 0.1) | 0.990 (0.976 to 1.000) | 0.990 (0.976 to 1.000) | 0.5 (0.1 to 0.8) | 0.901 (0.882 to 0.923) |
| merged F2 | ma | 0.1 (0.0 to 0.2) | 0.1 (0.0 to 0.2) | 0.997 (0.994 to 1.000) | 0.997 (0.994 to 1.000) | 0.1 (0.0 to 0.2) | 0.995 (0.992 to 1.000) |
| merged F2 | bw | 0.1 (0.0 to 0.2) | 0.1 (0.0 to 0.2) | 0.995 (0.993 to 0.997) | 0.995 (0.993 to 0.997) | 0.2 (0.0 to 0.4) | 0.993 (0.986 to 0.997) |
| nets F2 | clean | 16.9 (15.8 to 18.0) | 17.2 (16.0 to 18.3) | 0.713 (0.552 to 0.819) | 0.713 (0.551 to 0.819) | 18.4 (17.2 to 19.4) | 0.697 (0.533 to 0.806) |
| nets F2 | em | 1.6 (0.9 to 2.7) | 1.7 (0.9 to 2.7) | 0.365 (0.234 to 0.500) | 0.365 (0.234 to 0.500) | 2.1 (1.1 to 3.2) | 0.308 (0.205 to 0.432) |
| nets F2 | ma | 1.5 (0.3 to 3.1) | 1.6 (0.3 to 3.3) | 0.883 (0.840 to 0.939) | 0.883 (0.840 to 0.939) | 1.7 (0.3 to 3.6) | 0.877 (0.820 to 0.939) |
| nets F2 | bw | 2.4 (1.8 to 2.8) | 2.4 (1.8 to 2.8) | 0.808 (0.785 to 0.853) | 0.808 (0.785 to 0.853) | 2.8 (2.1 to 3.4) | 0.781 (0.751 to 0.839) |
| merged F2M | clean | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 0.0 (0.0 to 0.0) | 1.000 (1.000 to 1.000) |
| merged F2M | em | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | n/a | n/a | 0.0 (0.0 to 0.0) | n/a |
| merged F2M | ma | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | n/a | n/a | 0.0 (0.0 to 0.0) | n/a |
| merged F2M | bw | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | n/a | n/a | 0.0 (0.0 to 0.0) | n/a |
| nets F2M | clean | 0.0 (0.0 to 0.1) | 0.0 (0.0 to 0.1) | 0.987 (0.963 to 1.000) | 0.987 (0.963 to 1.000) | 0.0 (0.0 to 0.1) | 0.987 (0.963 to 1.000) |
| nets F2M | em | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | n/a | n/a | 0.0 (0.0 to 0.0) | n/a |
| nets F2M | ma | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | n/a | n/a | 0.0 (0.0 to 0.0) | n/a |
| nets F2M | bw | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 1.000 | 1.000 | 0.0 (0.0 to 0.0) | 1.000 |

### Quiet records before refusal, all data, mean (lowest to highest run)

| caller | found | clean false/h | em | ma | bw |
|---|---|---|---|---|---|
| old line F2B x R2 | 0.964 | 5.70 | 19.34 | 5.61 | 8.58 |
| geometry | 0.000 (0.000 to 0.000) | 0.19 (0.18 to 0.20) | 0.09 (0.09 to 0.10) | 0.12 (0.11 to 0.13) | 0.12 (0.12 to 0.13) |
| merged P8 | 0.147 (0.066 to 0.279) | 0.96 (0.09 to 2.64) | 0.19 (0.00 to 0.54) | 0.15 (0.00 to 0.44) | 0.39 (0.01 to 1.12) |
| nets P8 | 0.146 (0.048 to 0.313) | 1.13 (0.03 to 3.08) | 1.43 (0.00 to 3.83) | 0.18 (0.00 to 0.53) | 0.16 (0.00 to 0.46) |
| merged F2 | 0.218 (0.150 to 0.289) | 3.14 (0.90 to 4.81) | 0.46 (0.04 to 0.76) | 0.40 (0.09 to 0.56) | 0.83 (0.11 to 1.24) |
| nets F2 | 0.160 (0.071 to 0.228) | 2.60 (0.70 to 5.31) | 1.14 (0.64 to 1.77) | 0.47 (0.01 to 1.36) | 0.07 (0.02 to 0.12) |
| merged F2M | 0.010 (0.009 to 0.010) | 0.00 (0.00 to 0.01) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| nets F2M | 0.012 (0.011 to 0.013) | 0.03 (0.01 to 0.04) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
