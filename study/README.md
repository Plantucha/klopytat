<!--
  study/README.md
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# The programs of plans 12 to 15

These programs trained and scored. They are a record. They do not run from this repository alone. The reason and the order
are in [`REPLICATION.md`](../REPLICATION.md). To use Klopytat, take `frozen/plan-15/` and `tools/direction.py`.

| file | what it does |
|---|---|
| `prep.py`, `prep2.py`, `mkmix.py`, `net6signal.py` | the signals at 130 Hz, and the added noise |
| `lib.mjs`, `lib2.mjs`, `dead.mjs`, `exp12.mjs` | the beats, their labels and the time with no label |
| `geo12.py`, `geo13.py` | the measures of each beat |
| `net12.py`, `net13.py`, `hb6.py` | the training of the nets |
| `merge12.py` to `merge15.py` | the merges, the thresholds, the refusal and the scores of plans 12 to 15 |
| `report12.py`, `report13.py`, `formula13.py`, `which14.py` | side tables of plans 12 to 14 |
| `export15.py`, `test15.py` | the freeze of plan 15, and its test against the stored scores |

A trial run of the blind path used made-up sets. Its program and its log are not here, because the log prints the names of the
two unread sets beside made-up figures.
