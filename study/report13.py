# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 13: the tables of RESULTS.md. usage: report13.py > tables.md
import json, os, numpy as np
P = os.environ['KLOPYTAT_WORK']+'/p13/'; J = lambda n: json.load(open(P + n)); K = ('em', 'ma', 'bw')
def c(v, n=3): return f'{np.mean(v):.{n}f} ({min(v):.{n}f} to {max(v):.{n}f})' if len(v) > 1 else f'{v[0]:.{n}f}'
rp, ar, fi, ck, fo = J('repro13.json'), J('arms13.json'), J('final13.json'), J('check13.json'), J('formula13.json')
L = [('probe, leaky split, old nets', [rp['leaky']]), ('corrected split, old nets', [rp['mirror']]), ('base', ar['base'])] + [(k, ar[k]) for k in 'LTIWBC'] + [(k.replace('C+T', 'C and T'), v['runs']) for k, v in fi['tries'].items()]
print('\n### Arms, before refusal, fit noise (optimistic), mean (lowest to highest run)\n\n| arm | found | clean false/h | em | ma | bw | arrhythmia false/h | precision | found, one quiet record left out: low, median, high |\n|---|---|---|---|---|---|---|---|---|')
for n, v in L: print(f"| {n} | {c([x['found'] for x in v])} | " + ' | '.join(c([x[k] for x in v], 2) for k in ('n', 'em0', 'ma0', 'bw0')) + f" | {c([x['arrFph'] for x in v], 1)} | {c([x['precision'] for x in v])} | " + ', '.join(f"{np.mean([x['leaveOneQuietOut'][i] for x in v]):.3f}" for i in range(3)) + ' |')
S = [('final arm, check noise', ck['final arm']), ('final arm, fit noise', fi['final arm']), ('no mixed records, fit noise', fi['without mixed records']), ('formula, fit noise', fo['formula, 12 terms'])]
print('\n### The seven figures, held out, after refusal\n\n| arm | run | refused clean | refused PVC | found | clean false/h | em | ma | bw | limits passed |\n|---|---|---|---|---|---|---|---|---|---|')
for n, v in S:
    for i, x in enumerate(v): print(f'| {n} | {i} | ' + ' | '.join(f'{q:.{3 if j < 3 else 2}f}' for j, q in enumerate(x['seven'])) + f" | {sum(x['pass'])} of 7 |")
print('\n### PVCs by noise kind, mean (lowest to highest run)\n\n| arm | noise | found, all PVCs | told share | found in told time | told time | false/h | precision |\n|---|---|---|---|---|---|---|---|')
for n, v in S:
    for k in ('clean',) + K:
        g = lambda q, d=3: c([x[k][q] for x in v], d); print(f"| {n} | {k} | {g('found')} | {g('toldShare')} | {g('foundTold')} | {g('toldTime')} | {g('arrFphBefore', 1)} | {g('arrPrecBefore')} |")
