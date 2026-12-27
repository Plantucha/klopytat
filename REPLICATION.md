<!--
  REPLICATION.md — Klopytat: what you can repeat
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# Repeat the study

One author made this study, with sessions of one AI assistant. The time stamps show that a plan existed before a date.
They cannot show that nobody looked at a score first. No second group has repeated any part of it.

## What you can repeat, from the least work to the most

1. **The hashes, the stamps and the known answer** (no data). The commands are in [`README.md`](README.md),
   "Check it". Add `ots verify` for the Bitcoin proofs.
2. **The calls on a public record**. Get a record of `mitdb`. Make a 130 Hz signal of its first
   channel, as `read` and `to130` in `study/prep.py` do. Then run `beats.mjs` and `tools/run3.py`. The nets trained on
   `mitdb`, so your figures will be too good.
3. **The training** (it needs a graphics card). This is not a one-command repeat. See the next section.
4. **The blind test** (nobody has done it). Plan 15, sections 6 and 7, fixes the two sets, the labels and the limits.
   `frozen/plan-15/README.md` gives the order of the steps. A group that never saw this study is the best one to run it.
   Write down the hash of the call files before you open a label. Then report the first verdict, pass or fail.

## What the training code is, and what it is not

The programs in `study/` are the record of what ran in plans 12 to 15. Three things changed for this release:

- the paths of the build machine became three variables: `KLOPYTAT_DATA` (the folder with `mitdb`, `nsrdb` and `nstdb`),
  `KLOPYTAT_WORK` (the work folder) and `KLOPYTAT_FROZEN` (the frozen program);
- the numbers of internal messages are gone;
- each file got its licence line.

**The chain does not run from this repository alone.** Plan 12 starts from beat lists, noise measures and row lists that the
programs of earlier plans wrote. Those plans gave no program that passed, and their code is not here. [`WHAT-DID-NOT-WORK.md`](WHAT-DID-NOT-WORK.md) lists them. I did not run the
training again from this folder. The frozen program does run from this folder alone, and the known answer tests it.

The order was: `prep.py`, `prep2.py`, `mkmix.py`, `exp12.mjs`, `geo12.py`, `net12.py`, `net13.py`, `geo13.py`, then
`merge12.py` to `merge15.py`, `export15.py` and `test15.py`.

## If you report a result

Please state the version, the hash of `frozen/plan-15/SHA256SUMS`, the run, the set, and the share of refused beats beside
each other figure. A found share without the refused share says little.
