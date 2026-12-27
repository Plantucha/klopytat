# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 12: the tables of RESULTS.md from p12/final12.json. usage: report12.py > tables.md
import json, os, numpy as np
d = json.load(open(os.environ['KLOPYTAT_WORK']+'/p12/final12.json')); K = ('em', 'ma', 'bw')
def c(v, n=3):
    v = [x for x in v if x is not None]
    if not v: return 'n/a'
    if len(v) == 1: return f'{v[0]:.{n}f}'
    return f'{np.mean(v):.{n}f} ({min(v):.{n}f} to {max(v):.{n}f})'
NM = [k for k in d if k != 'fit']; tag = {'held': 'held out', 'all': 'all data'}
for mode in ('held', 'all'):
    print(f'\n### The seven figures, {tag[mode]}\n\n| caller | run | refused clean | refused PVC | found | clean false/h | em | ma | bw | limits passed |\n|---|---|---|---|---|---|---|---|---|---|')
    for nm in NM:
        for i, x in enumerate(d[nm][mode]):
            print(f"| {nm} | {i if len(d[nm][mode]) > 1 else 'frozen'} | " + ' | '.join(f'{v:.{3 if j < 3 else 2}f}' for j, v in enumerate(x['seven'])) + f" | {sum(map(bool, x['pass']))} of 7 |")
    print(f'\n### PVCs inside noise, {tag[mode]}, check noise, mean (lowest to highest run)\n\n| caller | noise | found, all PVCs | told share of PVCs | found in told time | told share of time |\n|---|---|---|---|---|---|')
    for nm in NM:
        for k in ('clean',) + K:
            g = lambda q: c([x[k][q] for x in d[nm][mode]]); print(f"| {nm} | {k} | {g('found')} | {g('toldShare')} | {g('foundTold')} | {g('toldTime')} |")
    print(f'\n### False PVC calls on the arrhythmia records, {tag[mode]}, mean (lowest to highest run)\n\n| caller | noise | false/h, before | false/h, told | precision, before | precision, told | strict false/h, before | strict precision, before |\n|---|---|---|---|---|---|---|---|')
    for nm in NM:
        for k in ('clean',) + K:
            g = lambda q, n=3: c([x[k][q] for x in d[nm][mode]], n)
            print(f"| {nm} | {k} | {g('arrFphBefore', 1)} | {g('arrFphTold', 1)} | {g('arrPrecBefore')} | {g('arrPrecTold')} | {g('arrStrictFphBefore', 1)} | {g('arrStrictPrecBefore')} |")
    print(f'\n### Quiet records before refusal, {tag[mode]}, mean (lowest to highest run)\n\n| caller | found | clean false/h | em | ma | bw |\n|---|---|---|---|---|---|')
    for nm in NM:
        L = d[nm][mode]; print(f"| {nm} | {c([x['clean']['found'] for x in L])} | " + ' | '.join(c([x[k]['fphBefore'] for x in L], 2) for k in ('clean',) + K) + ' |')
