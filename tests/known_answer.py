# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Runs the whole program on the made-up ECG of tools/made_up.py and compares the result with tests/known-answer.json.

usage: known_answer.py WORK_DIR [--write]    WORK_DIR must be new or empty. Needs `node` on the path.
It tests that the program runs and gives the same answer. It says nothing about how well the program reads a person."""
import hashlib, json, os, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]; KEY = os.path.join(ROOT, 'tests', 'known-answer.json')
os.makedirs(W, exist_ok=True)
if os.listdir(W): sys.exit('STOP: WORK_DIR is not empty')
env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1'); run = lambda *a: subprocess.run(a, check=True, env=env)
run(sys.executable, f'{ROOT}/tools/made_up.py', f'{W}/a.i16', f'{W}/truth.json')
run('node', f'{ROOT}/frozen/plan-15/beats.mjs', f'{W}/a.i16={W}/a.json')
run(sys.executable, f'{ROOT}/tools/run3.py', W, 'a')
run(sys.executable, f'{ROOT}/frozen/plan-15/caller.py', W, 'a')
R = json.load(open(f'{W}/a.run3.json')); T = json.load(open(f'{W}/truth.json')); Z = np.load(f'{W}/a.npz')
P = np.array(R['beats']) / R['fs']; call = np.array(R['call']); ref = np.array(R['refused']); quiet = (P < T['noise'][0] - 5) | (P > T['noise'][1] + 5)
early = np.array([a for a in T['early'] if a < T['noise'][0] - 5 or a > T['noise'][1] + 5]); near = [int(np.abs(P - a).argmin()) for a in early]
found = sum(bool(abs(P[k] - a) <= .15 and call[k] and not ref[k]) for a, k in zip(early, near))
got = dict(signal_sha256=hashlib.sha256(open(f'{W}/a.i16', 'rb').read()).hexdigest(), beats=len(P), early_outside_noise=len(early), found_outside_noise=found,
           calls_outside_noise=int((call & ~ref & quiet).sum()), refused_outside_noise=int((ref & quiet).sum()), refused_in_noise=int((ref & ~quiet).sum()),
           beat_list=R['beats'], score=R['score'], call=[int(v) for v in call], refused=[int(v) for v in ref])
if '--write' in sys.argv: json.dump(got, open(KEY, 'w')); print('written'); sys.exit(0)
want = json.load(open(KEY)); bad = 0


def say(ok, text):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', text)


for k in want:
    if k == 'score': continue
    say(got[k] == want[k], k if isinstance(want[k], list) else f'{k}: {got[k]}, stated {want[k]}')
a, b = (np.array([np.nan if v is None else v for v in s['score']], float) for s in (got, want))
say(len(a) == len(b) and np.array_equal(np.isnan(a), np.isnan(b)) and float(np.nanmax(np.abs(a - b))) < .3, 'scores within 0.3 of the stated scores')
say(np.array_equal(Z['3/call'], call) and np.array_equal(Z['3/refused'], ref), 'the frozen caller and tools/run3.py agree on run 3')
print('faults', bad); sys.exit(1 if bad else 0)
