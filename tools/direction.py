# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Klopytat plan 28: finds the direction of the main wave, and gives the beat finder the samples that point up.

It stands in front of the frozen program (plan 15, arm T, run 3) and changes nothing in it. The nets always read the samples as stored.

usage: direction.py --program ROOT --signals DIR --names
       direction.py --program ROOT --signals DIR --out OUT --expect N [--second-choice] TAG ...
  ROOT holds frozen/plan-15. DIR holds <tag>.i16 (int16 microvolts, 130 Hz). OUT gets <tag>.direction.json.
  --names          prints the folder and the count of signals. It opens no signal.
  --expect N       the count of tags that must be there. Another count stops the run before a signal opens.
  --second-choice  a record with no clear direction keeps the calls of the samples as stored (section 4 of the plan)
exit: 0 done, 2 it could not look"""
import hashlib, json, os, shutil, subprocess, sys, tempfile
import numpy as np

FS = 130
AROUND, REACH = 26, 8                   # samples on each side: 0.2 s for the median, 0.06 s for the reach of the wave
TURN, UP = 3.0, 0.7                     # EC_WAVE_TURN and EC_WAVE_UP of ecgdex-dsp.js at 796900c536
BLOCK, BLOCK_BEATS = 600 * FS, 60
SAME = 13                               # samples: two marks at most 100 ms apart are one beat
SUMS = 'a667272e324bbf0fbcc1f88340333a92e1f030cac4ee5829d36d5c0ab2557e51'
BOTH = ('not clear', 'changes')         # the states with a comparison of the two signs
LINES = {
    'turned': 'The main wave points down in this recording. The program turned the signal to find the beats. The electrodes or the shape of the heartbeat can cause this.',
    'not clear': 'The direction of the main wave is not clear. The program gives a call only where both directions agree, so it can miss PVCs.',
    'changes': 'The main wave changes its direction in this recording. The program gives a call only where both directions agree, so it can miss PVCs.',
    'no beats': 'The program found no beats, so it gives no calls.'}
SECOND = {
    'not clear': 'The direction of the main wave is not clear. The program uses the signal as stored, so it can make false PVC calls.',
    'changes': 'The main wave changes its direction in this recording. The program uses the signal as stored, so it can make false PVC calls.'}


class Stop(Exception):
    """The tool could not look. It is never a result."""


def mid(v):  # the upper middle value, as in ECGDex
    return sorted(v)[len(v) >> 1]


def direction(x, P):
    """The state and the figure: the reach below the local median divided by the reach above it, the median of all beats."""
    N, figures, blocks = len(x), [], {}
    for c in P:
        c = int(c)
        if not 0 <= c < N: continue
        m = int(mid(x[max(0, c - AROUND):c + AROUND + 1].tolist())); w = x[max(0, c - REACH):c + REACH + 1]
        lo, hi = min(m, int(w.min())), max(m, int(w.max()))
        if lo == hi: continue           # a flat stretch has no wave, so it has no direction
        r = (m - lo) / max(1, hi - m); figures.append(r); blocks.setdefault(c // BLOCK, []).append(r)
    if not figures: return 'no beats', None
    votes = [mid(b) for b in blocks.values() if len(b) >= BLOCK_BEATS]; f = mid(figures)
    if any(v >= TURN for v in votes) and any(v < UP for v in votes): return 'changes', f
    if 1 <= f < TURN: return 'not clear', f
    return ('turned' if f >= TURN else 'up'), f


def opposite(x):
    """The samples with the opposite sign, and the count of samples that have none: -32768 becomes 32767."""
    return np.where(x == -32768, 32767, -x.astype(np.int32)).astype(np.int16), int((x == -32768).sum())


def pairs(P, Q):
    """One partner at most for each beat, the smallest distance first. The same two lists exchanged give the same pairs."""
    Q = np.asarray(Q, int); near = []
    for i, p in enumerate(P):
        for j in range(int(np.searchsorted(Q, p - SAME)), int(np.searchsorted(Q, p + SAME, 'right'))): near.append((abs(int(p) - int(Q[j])), int(p) + int(Q[j]), i, j))
    a, b, out = set(), set(), []
    for _, _, i, j in sorted(near):
        if i in a or j in b: continue
        a.add(i); b.add(j); out.append((i, j))
    return sorted(out)


def answer(o, k):  # one of three answers for beat k: refused, PVC, or not PVC
    return 'refused' if o['refused'][k] else 'PVC' if o['call'][k] else 'not PVC'


def compare(s, t):
    """The beats of `s` that the two signs do not agree on, and the count of beats that only `t` has."""
    J = dict(pairs(s['beats'], t['beats']))
    return [k not in J or answer(s, k) != answer(t, J[k]) for k in range(len(s['beats']))], len(t['beats']) - len(J)


def record(x, detect, call, second=False):
    """One signal. detect(samples) gives the marks; call(samples, marks) gives beats, score, call and refused."""
    y, low = opposite(x); P = detect(x); state, figure = direction(x, P); Q = None
    if state == 'turned':
        Q = detect(y)
        if direction(y, Q)[0] != 'up': state = 'not clear'    # the guard after the turn
    by, alone = 0, 0
    if state == 'no beats': o = call(x, [])
    elif state == 'turned': o = call(x, Q)
    else:
        o = call(x, P)
        if state in BOTH and not second:
            t = call(x, detect(y) if Q is None else Q); bad, alone = compare(o, t); by = sum(bad)
            o = dict(o, refused=[bool(r or b) for r, b in zip(o['refused'], bad)])
    return dict(o, direction=state, downOverUp=figure, samplesWithNoOpposite=low, refusedByDirection=by, beatsOnlyOnOpposite=alone)


def line(state, second=False):  # what the user reads; `up` prints nothing
    return (SECOND.get(state) if second else None) or LINES.get(state)


def frozen(root):
    """The folder of the frozen program, after each file that this tool uses has its hash."""
    d = os.path.join(root, 'frozen', 'plan-15'); sums = os.path.join(d, 'SHA256SUMS'); sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
    if not os.path.isfile(sums): raise Stop('no frozen/plan-15 in ' + root)
    if sha(sums) != SUMS: raise Stop('the list of hashes is not that of plan 15')
    for l in open(sums).read().split('\n'):
        if not l.strip(): continue
        h, f = l.split(None, 1); f = f.lstrip('*')
        if f.lstrip('./').startswith(('runs/4/', 'runs/5/')): continue      # the released folder has run 3 only
        if not os.path.isfile(os.path.join(d, f)): raise Stop('a frozen file is absent: ' + f)
        if sha(os.path.join(d, f)) != h: raise Stop('a frozen file changed: ' + f)
    return d


def program(root, work):
    """detect and call of the frozen program."""
    d = frozen(root); sys.dont_write_bytecode = True; sys.path.insert(0, d)
    import torch, caller
    torch.set_num_threads(6); W = {3: caller.load(3)}

    def detect(x):
        a, b = os.path.join(work, 's.i16'), os.path.join(work, 's.json'); x.astype('<i2').tofile(a)
        r = subprocess.run(['node', os.path.join(d, 'beats.mjs'), f'{a}={b}'], capture_output=True, text=True)
        if r.returncode: raise Stop('the beat finder failed: ' + r.stderr.strip()[-200:])
        J = json.load(open(b)); os.remove(b)
        if J['N'] != len(x): raise Stop('the beat finder read another signal')
        return J['P']

    def call(x, P):
        P = np.array(P, int)
        if not len(P): return dict(beats=[], score=[], call=[], refused=[])
        o = caller.call(x.astype(np.float32), P, W)
        return dict(beats=P.tolist(), score=[None if not np.isfinite(v) else round(float(v), 4) for v in o['3/score']], call=[bool(v) for v in o['3/call']], refused=[bool(v) for v in o['3/refused']])
    return detect, call


def arguments(argv):
    a, tags, i = {}, [], 0
    while i < len(argv):
        k = argv[i]; i += 1
        if k in ('--names', '--second-choice'): v = True
        elif k in ('--program', '--signals', '--out', '--expect'):
            if i >= len(argv) or argv[i].startswith('--'): raise Stop(k + ' needs a value')
            v = argv[i]; i += 1
        elif k.startswith('-'): raise Stop('unknown flag ' + k)
        else: tags.append(k); continue
        if k in a: raise Stop(k + ' stands there two times')
        a[k] = v
    for k in ('--program', '--signals'):
        if k not in a: raise Stop(k + ' is absent')
    if '--names' in a:
        if tags or len(a) != 3: raise Stop('--names takes the two folders only')
        return a, tags
    for k in ('--out', '--expect'):
        if k not in a: raise Stop(k + ' is absent')
    if not a['--expect'].isdigit() or int(a['--expect']) < 1: raise Stop('--expect needs a count of 1 or more')
    if len(set(tags)) != len(tags): raise Stop('a tag stands there two times')
    if any(os.sep in t for t in tags): raise Stop('a tag is a name and not a path')
    if len(tags) != int(a['--expect']): raise Stop(f"{len(tags)} tags, and not {a['--expect']}")
    return a, tags


def main(argv):
    a, tags = arguments(argv); src = a['--signals']
    if not os.path.isdir(src): raise Stop('no folder ' + src)
    there = sorted(f[:-4] for f in os.listdir(src) if f.endswith('.i16')); print('signals', src, 'count', len(there))
    if not there: raise Stop('no signal in the folder')
    if '--names' in a: return
    out = a['--out']; name = lambda t: os.path.join(out, t + '.direction.json')
    for t in tags:
        if t not in there: raise Stop('no signal for ' + t)
        if os.path.lexists(name(t)): raise Stop('the output is there: ' + name(t))
        if os.path.getsize(os.path.join(src, t + '.i16')) % 2: raise Stop('not whole 16-bit samples: ' + t)
    os.makedirs(out, exist_ok=True); work = tempfile.mkdtemp(prefix='.work-', dir=out)
    try:
        detect, call = program(a['--program'], work); second = '--second-choice' in a
        for t in tags:
            x = np.fromfile(os.path.join(src, t + '.i16'), '<i2')
            if not len(x): raise Stop('an empty signal: ' + t)
            o = record(x, detect, call, second); json.dump(dict(fs=FS, samples=len(x), **o), open(name(t), 'x'))
            c = sum(answer(o, k) == 'PVC' for k in range(len(o['beats']))); print(t, 'beats', len(o['beats']), 'PVC calls', c, 'refused', sum(o['refused']))
            if line(o['direction'], second): print(line(o['direction'], second))
    finally: shutil.rmtree(work)


if __name__ == '__main__':
    try: main(sys.argv[1:])
    except Stop as e: print('STOP:', e, file=sys.stderr); sys.exit(2)
