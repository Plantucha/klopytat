# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 12 section 2 (PLAN12.md, stamped 7403df8): the 44 arrhythmia records with em, ma and bw noise at 6 dB, fit part 0 and check part 1.
# The mix is prep.mix, as for the quiet records. Output p12/mit/<rec>_<kind><part>_6.i16, with the label file beside it.
import glob, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prep import mix, w16
from net6signal import part
R = os.environ['KLOPYTAT_WORK']+'/'
recs = [r for r in sorted(os.path.basename(p)[:-4] for p in glob.glob(R + 'mit/*.i16')) if r not in ('102', '104', '107', '217')]
assert len(recs) == 44
V = {(k, p): part(k, p) for k in ('em', 'ma', 'bw') for p in (0, 1)}
clip = 0; tot = 0
for r in recs:
    y = np.fromfile(R + f'mit/{r}.i16', np.int16).astype(np.float32)
    for (k, p), v in V.items():
        t = f'{r}_{k}{p}_6'; m = mix(y, v, 6.0); clip += int((np.abs(m) > 32767).sum()); tot += len(m)
        w16(R + f'p12/mit/{t}.i16', m); shutil.copy(R + f'mit/{r}.ann', R + f'p12/mit/{t}.ann')
print('files', len(recs) * 6, 'clipped', clip, 'of', tot)
