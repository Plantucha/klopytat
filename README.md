<!--
  README.md — Klopytat: early wide heartbeats from one ECG lead
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: Apache-2.0
-->

<div align="center">

# Klopytat — early wide heartbeats from one ECG lead

**A small program that marks premature ventricular beats (PVCs) in a finished one-lead ECG, and refuses the beats
that it cannot read. Fitted on open recordings only. It met its limits there, and it failed on new people.**

*"Klopýtat" is Czech for "to stumble".* Klopytat is a study, and the name of its program.

[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-2a6fdb?style=for-the-badge)](LICENSE)
[![Nets, texts and results: CC BY 4.0](https://img.shields.io/badge/nets_·_texts_·_results-CC_BY_4.0-2a6fdb?style=for-the-badge)](LICENSE-CC-BY-4.0.txt)
[![Not a medical device](https://img.shields.io/badge/not_a-medical_device-b3261e?style=for-the-badge)](model-cards/klopytat.md)

[![New people: failed](https://img.shields.io/badge/new_people-failed-b3261e)](WHAT-DID-NOT-WORK.md)
[![No blind test](https://img.shields.io/badge/blind_test-none_ran-b3261e)](#the-limits-first)
[![Fitted on open recordings](https://img.shields.io/badge/fitted_on-open_recordings-1f8a5b)](ATTRIBUTION.md)
[![Fixed before any score](https://img.shields.io/badge/pre--stated-time--stamped_texts-8a5cf6)](pre-statements/)
[![Checks](https://github.com/Plantucha/klopytat/actions/workflows/check.yml/badge.svg)](https://github.com/Plantucha/klopytat/actions/workflows/check.yml)
[![Built with Claude Code](https://img.shields.io/badge/built_with-Claude_Code-D97757?logo=anthropic&logoColor=white)](https://claude.com/claude-code)

**Klopytat on Zenodo, all versions:** [doi:10.5281/zenodo.25683939](https://doi.org/10.5281/zenodo.25683939)

A byproduct project of **[Tepna](https://tepna.net)**  ·  [github.com/Plantucha/Tepna](https://github.com/Plantucha/Tepna)  ·  [doi:10.5281/zenodo.22068939](https://doi.org/10.5281/zenodo.22068939)

</div>

**Not a medical device. A mark on a beat is not a diagnosis.**

## The limits first

- **The program failed on new people.** On 1,000 people of another set (Icentia11k), run 3 found 0.76 of the PVCs, with 114
  false calls per hour in people who have none. The limit is 1.5. Runs 4 and 5 failed too. The table is in
  [`WHAT-DID-NOT-WORK.md`](WHAT-DID-NOT-WORK.md).
- **The blind test of plan 15 did not run.** Its rules name two other public sets. Both are still closed.
- **The program met its limits only on the records that built it.** The nets that scored a record did not
  train on it. But many plans used the same records, and their results led to the choices of this plan. So each
  figure below is too good.
- **It failed inside noise.** A second verdict line asks for the PVCs that it finds in noise that it does not
  refuse. That line failed.
- **The program for a new record has no figure of its own.** It takes the mean of five callers. The figures below
  test each of the five on the records that it did not see. They do not test the mean.
- **It reads a finished recording only.** The template of the normal beat comes from the full record.
- **The nets learned from the clinic recorders of the MIT-BIH sets.** The only test on another recorder is plan 17, and it
  failed. No figure here is about a chest strap or a watch.
- **The file reader has faults.** It takes an empty sample as signal, and it does not check the length, the gain or the unit.
  The test files of plan 17 have none of these conditions. We did not check three older sets. See
  [the page on what did not work](WHAT-DID-NOT-WORK.md#faults-in-the-file-readers).
- **It knows one type.** It does not name atrial early beats, paced beats or a rhythm.
- **Later plans did not repair it.** Plans 17 to 27 used Icentia11k, which has a non-commercial licence. None passed. The page above gives
  their pooled results. No net, setting, signal or label from that set is here.

## What the release is

The release is **plan 15, arm T, run 3**. An arm is one version of the design. Arm T has one template of the normal
beat for each record. A run is one full training with its own random seed. The plan asked for three runs, 3, 4 and 5,
and each had to pass.

Run 3 is the release because the author chose it for the ECG page of Tepna. It is not the best run on each line. The frozen program needs
all three runs to start, and its time-stamped hash list names them. So runs 4 and 5 are here too, as repeats.

## The figures, on development records only

The records are 44 arrhythmia records (`mitdb`) and nine quiet records (`nsrdb`), with added noise from `nstdb`. The
plan fixed the limits before the scores. A refused beat gets no answer and leaves the other rows.

| limit | run 3 | run 4 | run 5 |
|---|---|---|---|
| refused clean beats, at most 2 % | 0.42 | 0.38 | 0.46 |
| refused PVCs, at most 5 % | 2.74 | 2.64 | 2.50 |
| found share of the PVCs, at least 0.80 | 0.880 | 0.864 | 0.875 |
| precision on arrhythmia records, at least 0.80 | 0.875 | 0.903 | 0.862 |
| false calls per hour, quiet records, at most 1.5 | 0.50 | 0.72 | 0.30 |
| the same with electrode noise (`em`), at most 5 | 0.99 | 0.82 | 0.57 |
| the same with muscle noise (`ma`), at most 5 | 0.37 | 0.33 | 0.49 |
| the same with slow drift (`bw`), at most 5 | 0.14 | 0.23 | 0.18 |

**The line that failed.** "Told" means not refused. The second line has no limit for `em`.

| noise | found share in told noise, at least 0.80 (runs 3, 4, 5) | told share of the PVCs, at least 0.50 (runs 3, 4, 5) |
|---|---|---|
| `em` | 0.55, 0.46, 0.54: fail | 0.78, 0.77, 0.77: no limit |
| `ma` | 0.60, 0.54, 0.62: fail | 0.36, 0.37, 0.35: fail |
| `bw` | 0.70, 0.64, 0.72: fail | 0.84, 0.84, 0.84: pass |

On the arrhythmia records the false calls are 41, 30 and 46 per hour. The full report is
[`pre-statements/plan-15/RESULTS.md`](pre-statements/plan-15/RESULTS.md).

## How it works

1. The beat detector of Tepna finds the beats at 130 Hz.
2. Ten small nets read eight seconds of signal around each beat.
3. Eighteen measures compare the beat with the normal beat of the record in shape, size and time.
4. A small net joins the two. A score above 0 is a PVC call.
5. The program refuses a beat if the normal beats and the calls around it explain too little of the time.

## Use it

You need Node 22 and Python 3.12 with the packages of `requirements.txt`. It runs on the processor.

```sh
python tools/made_up.py work/a.i16 work/a.truth.json        # a made-up ECG; or bring your own signal
node frozen/plan-15/beats.mjs work/a.i16=work/a.json        # the beats
python tools/run3.py work a                                 # writes work/a.run3.json
```

A signal file holds one lead at 130 Hz, as 16-bit whole numbers in microvolts. Read `call` and `refused` together: a
refused beat has no answer.

## Check it

```sh
sha256sum -c --quiet SHA256SUMS                             # each file of the repository
(cd frozen/plan-15 && sha256sum -c --quiet SHA256SUMS)      # the frozen program
python tools/check_stamps.py                                # the plan texts and their time-stamp files
python tests/known_answer.py work-new                       # the full program on a made-up ECG
```

The last check shows that the program runs and gives the same answer. It says nothing about a real recording.

## What is where

| folder | what it holds | licence |
|---|---|---|
| [`WHAT-DID-NOT-WORK.md`](WHAT-DID-NOT-WORK.md) | each plan that did not pass: its idea, its result and why it stopped | CC BY 4.0 |
| [`frozen/plan-15/`](frozen/plan-15/) | the program as it was frozen: code and beat detector | Apache-2.0 |
| `frozen/plan-15/engine/tools/` | two build files of Tepna; `beats.mjs` reads both to load the detector, so the program needs them | Apache-2.0 |
| `frozen/plan-15/runs/` | the nets, the merges and the refusal limits | CC BY 4.0 |
| `frozen/plan-15/engine/ecg-klimbat-feature-net-v0.4.0-f16.json` | a sleep net of Klimbat that the detector file loads; no PVC call uses it | CC BY 4.0 |
| [`pre-statements/`](pre-statements/) | the plans 12 to 15, their time stamps and their results | CC BY 4.0 |
| [`results/`](results/) | the pooled figures of plans 12 to 15 | CC BY 4.0 |
| [`study/`](study/) | the programs that trained and scored | Apache-2.0 |
| [`tools/`](tools/), [`tests/`](tests/) | the release tools and the known answer | Apache-2.0 |
| [`model-cards/`](model-cards/), the texts at the top | what it is, and how to repeat it | CC BY 4.0 |

No recording is in this repository. The sources are in [`ATTRIBUTION.md`](ATTRIBUTION.md). To repeat the study, read
[`REPLICATION.md`](REPLICATION.md).
