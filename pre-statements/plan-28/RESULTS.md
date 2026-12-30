<!--
  pre-statements/plan-28/RESULTS.md
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# Plan 28: the direction check. Results

## The limits first

- **These 53 records built the program.** So the run can show harm. It says nothing about new people.
- **Each figure is too good, for both programs.** The program takes the mean of five callers, and four of them trained on each record.
- **The program itself turned the recordings over.** A strap that a person wears upside down can differ.
- An outside audit read `mitdb` before this run. Plan 26 also read these records before it.
- The false calls come from the nine quiet people only.
- The program that scored this run is not here. It reads the private work folder.

## Step A: made-up signals

Passed. `tests/direction_test.py` is this test, with other paths and the wider score tolerance of `tests/known_answer.py`. `tools/direction.py` is the tool of the run, byte for byte.

## Step B: 44 records of `mitdb` and nine of `nsrdb`

The run was on 2026-12-30, after the stamp on the plan. A refused PVC counts as not found. The false calls are per hour of the nine quiet records.

| signal and program | found | precision | false calls per hour |
|---|---|---|---|
| as stored, version 0.1.3 | 0.918 | 0.925 | 0.005 |
| as stored, with the check | 0.922 | 0.931 | 0.000 |
| turned over by the program, with the check | 0.921 | 0.934 | 0.005 |

The interval holds 95 % of 1,000 draws of people.

| difference | found | precision | false calls per hour |
|---|---|---|---|
| with the check minus version 0.1.3, as stored | 0.004 (-0.003 to 0.019) | 0.006 (0.000 to 0.024) | -0.005 |
| turned over minus as stored, with the check | -0.001 (-0.002 to 0.000) | 0.003 (-0.001 to 0.010) | 0.005 |

| line | limit | answer |
|---|---|---|
| B1 | each record in the state `up` keeps each beat, score and call | pass |
| B2 | found: the lower end of the interval is above -0.03 | pass |
| B3 | precision: the lower end of the interval is above -0.03 | pass |
| B4 | false calls: they rise by at most 0.3 per hour | pass |
| B5 | B2 to B4 hold for the turned signal against the stored one | pass |

As stored, 49 of the 53 records read `up`. Turned over, 34 read `turned`, 15 read `not clear` and four read `up`. None of these
four read `up` as stored. So each of them changed its state with the turn. In a record that reads `not clear`, the program gives a
call only where both directions agree.

The second choice of the plan did not run, because no line failed.

## What this permits

The text may say that the program finds the direction when it is clear, and turns the signal. It may not say that the program finds
PVCs better.
