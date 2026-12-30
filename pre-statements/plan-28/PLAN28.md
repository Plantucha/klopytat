# Klopytat, plan 28: check the direction of the signal, and turn it. Draft 3

Draft 2 is draft 1 (`65a90464a995`) with the four repairs of Tern ([number removed]). They change sections 1, 3, 4, 5, 6 and 7. No limit moves.

Draft 3 is draft 2 (`1c546afd303a`) with the repairs of Tern ([number removed]). They change section 5 and one line of section 7 only.

Written 2026-12-29 by Osprey, by order of Kestrel ([number removed]). The owner asked for a check that swaps the signal and gives a warning. This is a text only. The author opened no set for it.

## 1. The question

The released program (plan 15, arm T, run 3) makes many more false PVC calls when the main wave points down. The cause is the beat finder: it then puts the marks on a side wave. The rest of the program gives the same calls for both signs when the marks are the same ([number removed]). ECGDex has a rule that finds this direction and turns the samples. The public program has no such rule.

**Does the same rule before the frozen program remove the harm of an upside-down signal, and what does it cost on usual signals?**

The answer is the same for both signs only when the direction is clear for both signs. In a middle range, it is clear for one sign only. The figure of the opposite sign is near 1 divided by the figure of the stored sign. Tern ran the rule on made-up signals ([number removed]):

| depth of S, divided by R | state as stored | state of the opposite sign |
|---|---|---|
| 0 and 0.2 | `up` | `turned` |
| 0.4 to 0.8 | `up` | `not clear` |
| 1.5 to 2.4 | `not clear` | `up` |
| 3 and 4 | `turned` | `up` |

In the two middle rows, one sign keeps all calls, and the other sign loses some. The plan keeps the rule of ECGDex. A new limit for `up` would change the calls of version 0.1.3.

## 2. What does not change

- The nets, the thresholds, the beat detector and each file in `frozen/plan-15` stay as they are. No net trains.
- The new part is one file in front of the frozen program. It gives the beat finder either the samples as stored or the samples with the opposite sign.
- The nets always read the samples as stored. Only the marks can come from the opposite sign.
- For a signal that points up, the calls must be the calls of version 0.1.3, beat for beat.

## 3. The rule for the direction

It is `mainWaveDirection` of `ecgdex-dsp.js` on `main` at `796900c536`, with its numbers.

1. For each beat, the rule takes the median of the samples within 0.2 s. It takes the reach below this median within 0.06 s, divided by the reach above it.
2. The figure of the record is the median of its beats.
3. Each block of 600 s with at least 60 beats gives one vote. A median of 3 or more is a vote for "down". A median below 0.7 is a vote for "up".

The program tests the conditions in this order, and the first true one gives the state. This is the order of the code of ECGDex.

| order | state | condition | what the program does |
|---|---|---|---|
| 1 | `no beats` | no beat has a figure | gives an empty list and this state |
| 2 | `changes` | at least one block votes "up", and at least one votes "down" | section 4 |
| 3 | `not clear` | the figure is from 1 to below 3 | section 4 |
| 4 | `turned` | the figure is 3 or more | finds the beats on the samples with the opposite sign |
| 5 | `up` | the figure is below 1 | finds the beats on the samples as stored |

- One result of this order: a figure of 3 or more gives `turned`, also when the only vote is "up".
- The second read after the turn is the guard there.
- The rule reads the beats that the frozen detector gives. In ECGDex it reads the first pass of the detectors. The beats can differ by some samples, so the made-up tests also cover this difference.
- After a turn, the program finds the beats again and reads the direction again. When the second state is not `up`, the state of the record is `not clear`.
- The value -32768 has no opposite in 16 bits. It becomes 32767, and the output gives the count of such samples.
- The rule finds the direction of the main wave only. It cannot tell a reversed electrode from a heart with that shape. So no text says that the strap or an electrode is wrong.

## 4. When the direction is not clear

The program does not guess. It finds the beats on both signs, so there are two lists of marks. The frozen program runs with each list, and the tool compares the two answers.

- The beats and scores in the output come from the marks on the samples as stored.
- Two beats are the same beat when they are at most 100 ms apart. Each beat has at most one partner.
- **Both signs give the same call:** the beat keeps this call.
- **The calls differ, one sign refuses the beat, or a beat has no partner:** the program refuses the beat. The reason is `direction`.
- A beat that exists only on the opposite sign has no place in the list. The output file gives the count of these beats.
- The program prints the warning of section 5 and never stops without an output.

**Why this choice.** Many upright leads read `not clear`, so a refusal of the whole record would lose good signals. A call on the stored sign alone would keep the false calls that this plan is about. With both signs, each call that stays is the same for both directions. It can still be wrong.

**The price** is more refused beats. Some of them are real PVCs. Section 7 measures it and holds a limit.

**The second choice, fixed now:** it applies only in the case that section 7 names. A record in `not clear` or `changes` then keeps the calls of the stored sign, with the warning. There is no third choice in this plan.

## 5. What the user sees

The output file gets five new fields:

- the state
- the figure
- the count of samples with no opposite
- the count of beats where the two signs do not agree (`refusedByDirection`)
- the count of beats that exist only on the opposite sign

The old fields keep their names and their meaning.

**`refusedByDirection` is not the price of the check.** It also counts beats that the nets refused already. The tool of step B counts the price from two lists of calls. One comes from version 0.1.3 and one from the new program.

The program also prints one line. These are the words of Tern ([number removed]):

| state | line |
|---|---|
| `turned` | The main wave points down in this recording. The program turned the signal to find the beats. The electrodes or the shape of the heartbeat can cause this. |
| `not clear` | The direction of the main wave is not clear. The program gives a call only where both directions agree, so it can miss PVCs. |
| `changes` | The main wave changes its direction in this recording. The program gives a call only where both directions agree, so it can miss PVCs. |
| `no beats` | The program found no beats, so it gives no calls. |

`up` prints no line.

The second choice of section 4 has two lines of its own ([number removed]):

| state | line with the second choice |
|---|---|
| `not clear` | The direction of the main wave is not clear. The program uses the signal as stored, so it can make false PVC calls. |
| `changes` | The main wave changes its direction in this recording. The program uses the signal as stored, so it can make false PVC calls. |

## 6. Step A: made-up signals

No set is necessary. The made-up ECG has known beats and known wide early beats.

| no. | test | must give |
|---|---|---|
| A1 | the known answer of version 0.1.3 | the same beats, scores and calls |
| A2 | a clear signal, and the same signal with the opposite sign | equal beats, scores and calls, with the states `up` and `turned` |
| A3 | an S wave with a depth of 1 to 2.4 times the R wave | never `turned` |
| A4 | a record that points down in one part and up in another | `changes` |
| A5 | noise alone, and a flat record | never `turned` |
| A6 | the comparison of section 4 gets two lists of marks directly, and then the same lists exchanged | the same pairs, and the same call or refusal for each pair |
| A7 | samples of -32768 | the count, and no overflow |
| A8 | a record with few beats, a hole, or one block | a state, and no crash |
| A9 | the same marks with both signs of the samples | the same calls |
| A10 | each row of the table in section 1, with both signs | the two states of that row |
| A11 | a figure of 3 or more, one block "up" and no block "down" | `turned`, and then the second read |
| A12 | a beat that exists only on the opposite sign | not in the list, and in the count |

- A2 has no tolerance. The only exception is a sample of -32768.
- A6 can differ at the edge of the 100 ms. The program then takes the pair with the smallest distance first, so that both signs give one list of pairs.
- Each rule of sections 3 to 5 gets a planted fault that turns a test red.
- Step A tests the program. It says nothing about real recordings.

## 7. Step B: the price on real recordings

This step needs a GO of Kestrel that names the set. **No set is open for it now.** After plan 26, nobody opens `mitdb`. INCART and SVDB stay closed until a new version passes on new people.

The author proposes the records of plan 26 for this step, under a new GO. They built the program, and plan 26 already read them with both signs. So step B can show harm there. It cannot show that the program is good on new people.

Each line compares the new program with version 0.1.3 on the records as stored. The interval is from 1,000 draws of persons, seed 1.

| line | question | pass |
|---|---|---|
| B1 | Are the records in the state `up` unchanged? | each beat, score and call is equal |
| B2 | Does the found share of all PVCs stay? | the lower end of the 95 % interval of the difference is above -0.03 |
| B3 | Does the precision stay? | the lower end of the 95 % interval of the difference is above -0.03 |
| B4 | Do the false calls on quiet records stay? | they rise by at most 0.3 per hour |
| B5 | Does the opposite sign still do harm? | B2 to B4 hold for "opposite sign, new program" minus "stored sign, new program" |

- A refused PVC counts as not found in B2. So the price of section 4 stands in this line.
- The tool of step B takes only exit 0 of the direction tool as an answer. Each other exit stops the run.
- The limits are those of plan 26. No limit moves after the run.
- The same price stands in B5. A record that is `up` as stored can be `not clear` with the opposite sign, and it then loses calls.
- **The second choice starts in one case only.** B1, B3 and B4 pass, the parts B3 and B4 of B5 pass, and the found share fails. The found share is B2, or the part B2 of B5, or both.
- The second choice then runs once on the same records. It needs all five lines.
- **Each other failure, or a failure of the second choice:** no new version follows from this plan. The warning on the model card stays.
- The report also gives the count of records and of hours for each state. It gives the count of records that change their state with the sign. The board gets the words only, and no figure.

## 8. What a pass permits

- A version 0.2.0 of the public program with this check, after a yes of the owner.
- The text may say: "The program finds the direction when it is clear, and turns the signal." It may not say that the program finds PVCs better.
- The model card keeps the line that the program failed on new people.
- The approved warning is on the model card since 2026-12-29. A change of its words for version 0.2.0 needs the owner.

## 9. The order

1. Tern reads this text: ACCEPT or FIX.
2. The tool with step A, and a read by Tern.
3. A stamp on this text and on the hash of the tool.
4. A GO of Kestrel for step B, with the name of the set.
5. The report, a read by Tern, and the question to the owner about a release.

The tool starts on a word of Kestrel. No set opens for step A.

## 10. Limits of this text

- The numbers 3, 0.7 and 60 beats come from ECGDex. Their author chose them on made-up signals. Plan 26 showed that some records stay `not clear`.
- A turned signal that reads `not clear` gets no repair. It gets fewer calls and a warning.
- A record with a deep S wave in most beats can read `turned` although the electrodes are right. The marks then sit on the S wave. Step B counts such records.
- Two runs of the program take about twice the time.
