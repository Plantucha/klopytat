# Plan 13, small choices

I write these before the first score of steps 2 to 5. They change no rule of `PLAN13.md`.

- **Arm T.** One template covers the record for the QRS band and one for the wide band. The fires, the counts and the match with other beats stay in the 5 min blocks. One block for all of a day would need too much memory. It would also change more than the template.
- **Labels.** The base records keep the labels of the probe. The mixed records and the final arm use the label files of plan 12. The two sources agree on each PVC. They differ in the dead time of about 1200 of 1.1 million beats.
- **Record order.** The rows go in the order of the probe, because the seed draws from that order.
- **Mixed rows.** The PVCs and the other labelled beats come from the training half of the noise only. An unlabelled beat of a mixed record does not enter.
- **Nets of a mixed record.** The nets never trained on mixed records.
- **Leave one quiet record out.** The clean record and its noise copies leave the threshold set together. The fits stay the same.
- **Arm I and arm C** exclude each other, because arm I has no second path. If I joins, it takes the place of C.
- **Precision** on the arrhythmia records counts a call on a normal or a supraventricular beat as false. A strict figure per hour also counts each unlabelled beat, as the probe did.
- **Fit noise figures** of the arms read the threshold half of the noise. Those of the final arm read all of it.
