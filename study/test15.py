# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 15, section 5: the test of the frozen program on the 53 clean development records, from the signal file on.
import glob, json, os, subprocess, sys
import numpy as np
Z = os.environ['KLOPYTAT_FROZEN']+'/'; sys.path.insert(0, Z); sys.dont_write_bytecode = True
import caller as K, convert as V, score as S
os.chdir(os.environ['KLOPYTAT_WORK']); D = 'p15/try'; os.makedirs(D, exist_ok=True); FO = json.load(open('p15/ref/folds.json')); META = json.load(open('p12/lab/meta.json')); T = sorted(FO)
src = {t: (f'mit/{t[1:]}' if META[t]['set'] == 'm' else f'dev/{t}') for t in T}
for t in T:
    if not os.path.lexists(f'{D}/{t}.i16'): os.symlink(os.path.abspath(src[t] + '.i16'), f'{D}/{t}.i16')
todo = [t for t in T if not os.path.exists(f'{D}/{t}.json')]
if todo: subprocess.run(['node', '--max-old-space-size=4000', Z + 'beats.mjs', *[f'{D}/{t}.i16={D}/{t}.json' for t in todo]], check=True)
todo = [t for t in T if not os.path.exists(f'{D}/{t}.npz')]
if todo: subprocess.run([sys.executable, '-B', Z + 'caller.py', D, *todo], check=True)
ck = json.load(open('p15/check15.json')); mx = 0; dc = db = nb = 0; labok = 0; tot = {r: {'m': 0, 'n': 0} for r in K.RUNS}; M = {r: dict(np.load(f'{Z}runs/{r}/merges.npz')) for r in K.RUNS}
for t in T:
    o = np.load(f'{D}/{t}.npz'); P = o['P']; f = FO[t]; ref = np.load(f'p15/ref/{t}.npz'); A = json.load(open(src[t] + '.ann')); L, pv, h = S.label(P, A, int(o['N'])); L0 = np.fromfile(f'p12/lab/{t}.u8', np.uint8); L0[L0 == 81] = 2
    labok += len(L) == len(L0) and bool((L == L0).all()) and pv == META[t]['totV'] and abs(h - META[t]['hours']) < 1e-6
    for r in K.RUNS:
        a = o[f'{r}/fold'][f]; b = ref[str(r)]; th = M[r][f'{f}/thr']; assert len(a) == len(b); e = np.abs(a - b); mx = max(mx, float(e.max())); dc += int(((a > th) != (b > th)).sum()); nb += len(a)
        c = b > th; x = K.unexplained(P, o['B'], o['rr'], a > th, int(o['N'])) > M[r][f'{f}/lim']; q = S.counts(L, pv, h, a > th, x); live = (L != 1) & (L != 70); q = np.r_[q, (x & live).sum(), live.sum(), ((a > th) & ~x & live & (L != 86)).sum()]; tot[r]['m' if META[t]['set'] == 'm' else 'n'] += q
print('records', len(T), 'labels and hours equal on', labok, '| fold scores compared', nb, 'largest difference', mx, 'calls that differ', dc)
for r in K.RUNS:
    F = S.figures(tot[r]['m'][:10]); n = tot[r]['n']; e = ck['runs'][str(r)]['eight']; mine = [n[10] / n[11], F['refusedPVC'], F['found'], n[12] / n[7], F['precision']]; print('run', r, 'program', [round(v, 5) for v in mine], 'stored', [round(e[k], 5) for k in (0, 1, 2, 3, 7)])
# the WFDB reader against the development files (labels already read)
rec = sorted(glob.glob(os.environ['KLOPYTAT_DATA']+'/mitdb/*.hea'))[0][:-4]; from scipy.signal import resample_poly
x, fs = V.read(rec, None); y = np.clip(np.rint(resample_poly(x, 13, 36)), -32768, 32767); z = np.fromfile(f'mit/{os.path.basename(rec)}.i16', np.int16); print('WFDB signal: rate', fs, 'largest difference in microvolt', float(np.abs(y - z).max()), '| labels equal', S.ann(rec + '.atr', 360) == json.load(open(f'mit/{os.path.basename(rec)}.ann')))
