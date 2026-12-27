# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# plan 6: one heartbeat line per finished unit (Tool Build Standard 2.4, 2.5): done/total, rate, ETA, to stdout, flushed.
import time


class Beat:
    def __init__(s, total, done0):
        s.t0 = time.time(); s.total = total; s.done0 = done0; s.done = done0  # the baseline by value (standard 3.1)

    def unit(s, tag, n):
        s.done += 1; el = time.time() - s.t0; new = s.done - s.done0
        rate = new / el if el > 0 else float('nan'); eta = (s.total - s.done) / rate if new else float('nan')
        print(f"{tag} beats {n} | {s.done}/{s.total} units | {rate*60:.1f}/min | eta {eta:.0f}s", flush=True)
