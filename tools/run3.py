# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Runs the released caller (plan 15, arm T, run 3) on one or more signals. It imports the frozen code and changes nothing in it.

usage: run3.py DIR TAG ...   reads DIR/<tag>.i16 (int16 microvolts, 130 Hz) and DIR/<tag>.json (from frozen/plan-15/beats.mjs)
                             writes DIR/<tag>.run3.json: beat positions in samples, score, call (score above 0), refused
Read `call` together with `refused`: a refused beat has no answer."""
import json, os, sys
import numpy as np, torch
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frozen', 'plan-15'))
import caller
torch.set_num_threads(6); D = sys.argv[1]; W = {3: caller.load(3)}
for tag in sys.argv[2:]:
    J = json.load(open(f'{D}/{tag}.json')); x = np.fromfile(f'{D}/{tag}.i16', np.int16).astype(np.float32); P = np.array(J['P'], int)
    if len(x) != J['N']: sys.exit(f'STOP {tag}: the beat file is about another signal')
    o = caller.call(x, P, W) if len(P) else {'3/score': np.zeros(0), '3/call': np.zeros(0, bool), '3/refused': np.zeros(0, bool)}
    s = [None if not np.isfinite(v) else round(float(v), 4) for v in o['3/score']]
    json.dump(dict(fs=130, samples=J['N'], beats=P.tolist(), score=s, call=[bool(v) for v in o['3/call']], refused=[bool(v) for v in o['3/refused']]), open(f'{D}/{tag}.run3.json', 'w'))
    c, r = np.asarray(o['3/call']), np.asarray(o['3/refused']); print(tag, 'beats', len(P), 'PVC calls', int((c & ~r).sum()), 'refused', int(r.sum()))
