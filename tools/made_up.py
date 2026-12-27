# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Writes one made-up ECG of ten minutes: no person, no recording. usage: made_up.py OUT.i16 TRUTH.json

Narrow beats with a P and a T wave, and early wide beats with a turned T wave and a long pause after them.
From minute 6 to minute 7 strong made-up noise covers the signal."""
import json, sys
import numpy as np
FS, MIN = 130, 10
rng = np.random.default_rng(20261227); N = FS * 60 * MIN; t = np.arange(N) / FS; x = np.zeros(N)


def wave(at, amp, width):  # one Gaussian wave, in microvolts and seconds
    a, b = max(0, int((at - 5 * width) * FS)), min(N, int((at + 5 * width) * FS) + 2)
    if a < b: x[a:b] += amp * np.exp(-.5 * ((t[a:b] - at) / width) ** 2)


now, k, normal, early = 1.0, 0, [], []
while now < 60 * MIN - 1:
    k += 1; rr = .84 + .02 * np.sin(k / 6) + .008 * rng.standard_normal()
    if k % 17 == 0:  # an early wide beat, then the pause
        at = now - .36 * rr; early.append(round(at, 3))
        wave(at, 1300, .042); wave(at + .07, -500, .035); wave(at + .28, -420, .06); now += rr * .98
    else:
        normal.append(round(now, 3))
        wave(now - .16, 110, .022); wave(now - .026, -110, .009); wave(now, 1100, .011); wave(now + .028, -220, .010); wave(now + .27, 260, .045); now += rr
x += 40 * np.sin(2 * np.pi * .22 * t) + 8 * rng.standard_normal(N)
m = (t >= 360) & (t < 420); x[m] += 900 * np.convolve(rng.standard_normal(N), np.ones(4) / 2, 'same')[m]
np.clip(np.rint(x), -32768, 32767).astype('<i2').tofile(sys.argv[1]); json.dump(dict(normal=normal, early=early, noise=[360, 420]), open(sys.argv[2], 'w'))
