# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# plan 6c: the signal loader of net6.py, without torch
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prep import read, to130, mix, N as NAS


def part(kind, p):  # a copy of prep2.part: half p of the nstdb noise (p 0 the fit part, p 1 the check part)
    x, fs, _ = read(NAS + 'nstdb', kind, 0); q = int(7.5 * 60 * fs); x = x[p * q:(p + 1) * q]
    return to130(x - x.mean(), fs)



def signal(src, N):
    if src['set'] == 'm':
        y = np.fromfile(f"mit/{src['rec']}.i16", np.int16)
    else:
        y = np.fromfile(f"dev/n{src['rec']}.i16", np.int16)
        if 'kind' in src:  # the same mix as prep2.py, rounded and clipped as w16 writes it
            m = mix(y.astype(np.float32), part(src['kind'], src['part']), float(src['snr']))
            y = np.clip(np.rint(m), -32768, 32767).astype(np.int16)
    if len(y) != N:
        raise SystemExit(f"length {len(y)} != {N} for {src}")
    return y.astype(np.float32)


