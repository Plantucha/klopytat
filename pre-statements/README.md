<!--
  pre-statements/README.md
  Copyright 2026 Michal Planicka
  SPDX-License-Identifier: CC-BY-4.0
-->

# The plans and their time stamps

Each plan fixed its limits before its own scores. Each plan knew the results of the plans before it.

| plan | result | proof |
|---|---|---|
| 12 | fail | plan and details: `.ots` |
| 13 | fail | plan: `.ots`; the details have no stamp |
| 14 | fail, by one figure in one run | plan: `.ots` |
| 15 | pass on development records; the second line about noise failed | plan: `.ots` |
| 28 | pass on the records that built the program; it tests the direction check only | plan: `.ots` |

Plans 1 to 11 gave no program that passed, and they are not here. Plans 16 to 27 are not here either. [`WHAT-DID-NOT-WORK.md`](../WHAT-DID-NOT-WORK.md) gives the idea and the result of each one, except plan 26. For plan 26, it gives the question and no result. The blind test of plan 15 did not run.

## The texts here are not byte for byte the stamped texts

The five plan texts named internal messages by number. Those numbers are gone, and `[number removed]` stands in their
place. **Nothing else in them changed.** A time stamp is about the original bytes, so it does not fit the text here.
[`texts.json`](texts.json) gives for each text the SHA-256 of the original, the SHA-256 of the text here, and the count of
the removed numbers. Each `.ots` file names the SHA-256 of the original. `python tools/check_stamps.py` checks this.

To check the Bitcoin part, give the hash of the original:
`ots verify -d <original_sha256> pre-statements/plan-15/PLAN15.md.ots`.
You cannot check from this folder that the original differs only in the numbers. That part rests on my word.

`PLAN12-DETAILS.md`, `PLAN13-DETAILS.md` and the frozen program are the originals, byte for byte.

The result texts of plans 12 to 15 had no stamp. In them, the words "and stay private" and one message number are gone. The result text of plan 28 is new, and it has no stamp.

## Words in the texts

- **Kestrel** is the session of the AI assistant that ordered the plans and set some limits.
- **Osprey** is the session that wrote plan 28 and ran it.
- **Tern** is the session that read plan 28 before its stamp.
- **The probe** is a trial program that Kestrel wrote before plan 12.
- A short code such as `dc857aa` is a commit of the private work folder. You cannot open it.
- **The old line** is the best caller of plan 11. It is not in this repository.
