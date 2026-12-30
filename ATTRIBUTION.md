<!--
  ATTRIBUTION.md — Klopytat: data, parts and methods
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# Attribution

No recording is in this repository. The nets learned from the open sets below. Each set stays under its own licence.
If you use or pass on the nets, keep this file with them and cite the sets.

## Fitted and scored on

| set | licence | record | part in the study |
|---|---|---|---|
| MIT-BIH Arrhythmia Database (`mitdb`) | ODC-By 1.0 | doi:10.13026/C2F305 | 44 records, in five folds; the four paced records are out |
| MIT-BIH Normal Sinus Rhythm Database (`nsrdb`) | ODC-By 1.0 | doi:10.13026/C2NK5R | nine records, in the same folds |
| MIT-BIH Noise Stress Test Database (`nstdb`) | ODC-By 1.0 | doi:10.13026/C2HS3T | minutes 0 to 15 of the three noise records |

The text of ODC-By 1.0 is at <https://opendatacommons.org/licenses/by/1-0/>.

Papers that the sets ask for:

- Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng in Med and Biol 2001;20(3):45-50.
- Moody GB, Muldrow WE, Mark RG. A noise stress test for arrhythmia detectors. Computers in Cardiology 1984;11:381-384.
- Goldberger AL, Amaral LAN, Glass L, et al. PhysioBank, PhysioToolkit, and PhysioNet: components of a new research
  resource for complex physiologic signals. Circulation 2000;101(23):e215-e220.

## Read in later plans, with nothing of it here

| set | licence | record | part in the study |
|---|---|---|---|
| Icentia11k, version 1.0 | CC BY-NC-SA 4.0 | doi:10.13026/kk0v-r952 | plans 17 to 25 and 27; only pooled results are in [`WHAT-DID-NOT-WORK.md`](WHAT-DID-NOT-WORK.md) |

No net in this repository learned from Icentia11k. No signal, label or setting from it is here.

## Named in the plans, not read

Plan 15 names two sets for a blind test: the St Petersburg INCART database (doi:10.13026/C2V88N) and the MIT-BIH
Supraventricular Arrhythmia Database (doi:10.13026/C2V30W). Both are ODC-By 1.0. This study opened no signal and no
label of the two sets for this program, and there is no figure of them.

## Parts of other projects

| part | source | licence |
|---|---|---|
| `frozen/plan-15/engine/`, all files but the one below | [Tepna](https://github.com/Plantucha/Tepna), commit `f95aa3e1f` of [pull request 8308](https://github.com/Plantucha/Tepna/pull/8308), doi:10.5281/zenodo.22068939 | Apache-2.0 |
| the direction rule in `tools/direction.py`, and its copy in `tests/ecgdex-wave.js` | [Tepna](https://github.com/Plantucha/Tepna), commit `796900c536` | Apache-2.0 |
| `frozen/plan-15/engine/ecg-klimbat-feature-net-v0.4.0-f16.json` | Klimbat, release 0.4.0, doi:10.5281/zenodo.25029926 | CC BY 4.0 |

The Klimbat file is a sleep net. The detector file loads it, and no PVC call uses it. Its fit used twelve open
sleep sets, and this study uses none of them. The file `THIRD-PARTY.md` of Tepna lists them with their licences.

## Methods

| source | use in this study |
|---|---|
| uPVC-Net, arXiv 2506.11238 | the design of the beat nets follows it: a mel picture of eight seconds, a two-way recurrent net and a weighted loss. The method was read from the paper. No code was copied. The folds differ. |
| Martinez JP, Almeida R, Olmos S, Rocha AP, Laguna P. A wavelet-based ECG delineator. IEEE Trans Biomed Eng 2004;51(4):570-581, doi:10.1109/TBME.2003.821031 | a measure of earlier plans only. The released program does not use it. |
| Broman K. AndroidPolarPVC2. Zenodo 2024, doi:10.5281/zenodo.11626183 | a measure of earlier plans only. The released program does not use it. |

## Built with

The author made the programs and the texts with an AI assistant, Claude Code.
