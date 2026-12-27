# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 15, section 5 of PLAN15.md: writes the frozen merges, thresholds and refusal limits of the final arm, and the stored scores that the test reads.
# The fits run again with the same seeds. The figures must equal those of the check noise read, or the export stops.
import json, os, shutil, sys
import numpy as np
import merge15 as M
D = os.environ['KLOPYTAT_FROZEN']+'/'; ck = json.load(open('p15/check15.json')); A = json.load(open('p15/choice15.json'))['A']
keep = []; fit0 = M.fit
def fit(*a): keep.append(fit0(*a)); return keep[-1]
M.fit = fit; cell = lambda f: dict(zip(f.__code__.co_freevars, [c.cell_contents for c in f.__closure__]))
R = [M.Rec(t) for t, m in M.ORD if m['part'] is None]; ALL = [M.Rec(t) for t, m in M.ORD]
os.makedirs('p15/ref', exist_ok=True); ref = {}
for s in M.NEW:
    keep.clear(); res = M.run(ALL, A, f'P8{s}', s); out, TH, LO = res; same = M.figs(ALL, A, res) == ck['runs'][str(s)]['probeFigures']; print('run', s, 'figures equal to the check read:', same, 'fits', len(keep), flush=True)
    if not same or len(keep) != 25: sys.exit(1)
    o = {}
    for f in range(5):
        c = cell(keep[5 * f + 4]); g = cell(c['f']); k = cell(c['cl']); sd = c['net'].state_dict()
        o.update({f'{f}/mu': g['mu'], f'{f}/sd': g['sd'], f'{f}/lo': k['lo'], f'{f}/hi': k['hi'], f'{f}/thr': np.float64(TH[f]), f'{f}/lim': np.float64(ck['runs'][str(s)]['limit'][str(f)])})
        for n, v in sd.items(): o[f'{f}/net.{n}'] = v.numpy().copy()
    d = f'{D}runs/{s}/'; os.makedirs(d + 'nets', exist_ok=True); np.savez(d + 'merges.npz', **o)
    for a, b in M.PA: shutil.copyfile(f'p12/netw/P8{s}/{a}-{b}.pt', f'{d}nets/{a}-{b}.pt')
    for r in R: ref.setdefault(r.t, {})[str(s)] = out[r.t].astype(np.float32)
for t, v in ref.items(): np.savez(f'p15/ref/{t}.npz', **v)
json.dump({t: M.META[t]['fold'] for t in ref}, open('p15/ref/folds.json', 'w')); print('DONE', len(ref))
