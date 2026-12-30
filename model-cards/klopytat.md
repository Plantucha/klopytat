<!--
  model-cards/klopytat.md
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# Model card: Klopytat 0.2.0 (plan 15, arm T, run 3, with a direction check)

**Not a medical device.** A mark on a beat is not a diagnosis. Do not change a treatment because of it.

**If the signal is upside down, this program makes many more false PVC calls.** Check the direction first.

`tools/direction.py` does this check, and it turns the signal when the direction is clear. When it is not clear, the program can
miss PVCs, and it prints a warning. `tools/run3.py` has no check.

The test of the check read only the records that built the
program. It shows no harm there, and it says nothing about new people. In that test the program itself turned the recordings
over. A strap that a person wears upside down can differ.

| | |
|---|---|
| Input | one ECG lead, whole microvolts, 130 Hz, a finished recording |
| Output for each beat | a score, a call (PVC or not) and a refusal |
| Output for the recording | the direction of the main wave: `up`, `turned`, `not clear`, `changes` or `no beats` |
| Fitted on | 44 records of `mitdb`, nine records of `nsrdb`, minutes 0 to 7.5 of the noise records of `nstdb` |
| Scored on | the same records, held out in five folds, with minutes 7.5 to 15 of the noise records |
| New people | failed: 1,000 people of Icentia11k, found 0.74 to 0.76, 84 to 114 false calls per hour (runs 3 to 5) |
| Blind test | the one of plan 15 did not run |
| State | met its eight limits on development records; failed the second line about noise; failed on new people |

## Use

- Research on methods, and a visible mark that a person then checks.

## Not for

- a diagnosis, an alarm or a live device;
- a count of PVCs that nobody checks;
- a paced heart: no paced record was in the fit;
- a lead or a recorder that is far from the MIT-BIH recordings, before you test it there.

## Known faults

- On new people it makes far too many false calls. See [`WHAT-DID-NOT-WORK.md`](../WHAT-DID-NOT-WORK.md).
- In noise that it does not refuse, run 3 finds 0.55 (`em`), 0.60 (`ma`) and 0.70 (`bw`) of the PVCs.
- On the arrhythmia records it makes 41 false calls per hour (run 3).
- Scores near the start and the end of a record can move. The largest move in a test was 0.26, and no call changed.
- It needs a record with enough normal beats. A record in which most beats are wide can give a wrong template.

The figures and their limits are in [`README.md`](../README.md).
