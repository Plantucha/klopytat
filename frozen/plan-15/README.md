# Klopytat plan 15, the frozen program

The rules are in `pre-statements/plan-15/PLAN15.md`. After I post its hash, this folder does not change.

| file | what it does |
|---|---|
| `convert.py` | writes the blind signals as 130 Hz microvolt files; reads headers and signals, and no label |
| `beats.mjs`, `engine/` | the ECGDex beat detector |
| `caller.py` | the nets, the geometry and the merge: a score, a call and a refusal for each beat |
| `runs/<run>/nets/` | the ten pair nets of a run |
| `runs/<run>/merges.npz` | the five merges with their scales, clip points, thresholds and refusal limits |
| `score.py` | opens the labels, and writes pooled figures and the verdict |
| `SHA256SUMS` | the hash of each file above |

## The order of the one read

It needs a written GO from Kestrel on the hash of `SHA256SUMS`.

1. `sha256sum -c SHA256SUMS`
2. `convert.py SET SIGNAL_DIR CALL_DIR`
3. `beats.mjs CALL_DIR/<tag>.i16=CALL_DIR/<tag>.json` for each record
4. `caller.py CALL_DIR <tag> ...`
5. Commit the hash of each call file, for both sets.
6. `score.py SET CALL_DIR LABEL_DIR OUT.json`

`SET` is `incart` or `svdb`. A wrong record count, lead or rate stops step 2, before any label opens. `score.py` refuses a second read into the same output file.

## Versions

Python with torch 2.13.0, numpy 2.5.4 and scipy 1.18.1, and node 22.23.1. All steps run on the CPU.
