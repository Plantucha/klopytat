# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Tests tools/direction.py on made-up signals, with the frozen program behind it. No recording is needed. It takes about a minute.

It covers a signal as stored (the state `up`), a turned signal (`turned`), a direction that is not clear (`not clear`), a signal that
changes its direction, noise, a flat signal, the rule at each of its limits, the command line and a changed frozen file.
The tests A1 to A12 are those of section 6 of pre-statements/plan-28/PLAN28.md.

usage: direction_test.py --work DIR [--cache DIR] [--tool FILE] [--only GROUP,...]
  DIR of --work must be new or empty. --cache keeps the answers of the frozen program between runs. --tool tests another copy of the tool.
exit: 0 all green, 1 a red test, 2 it could not look"""
import hashlib, importlib.util, json, os, subprocess, sys
import numpy as np
sys.dont_write_bytecode = True
A = {}; I = sys.argv[1:]
while I:
    if len(I) < 2 or I[0] not in ('--work', '--cache', '--tool', '--only') or I[0] in A: print('STOP: usage', I[:1], file=sys.stderr); sys.exit(2)
    A[I[0]] = I[1]; I = I[2:]
if '--work' not in A: print('STOP: --work is necessary', file=sys.stderr); sys.exit(2)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); TOOL = os.path.abspath(A.get('--tool', os.path.join(ROOT, 'tools', 'direction.py'))); W = os.path.abspath(A['--work']); os.makedirs(W, exist_ok=True)
if os.listdir(W): print('STOP: --work is not empty', file=sys.stderr); sys.exit(2)
s = importlib.util.spec_from_file_location('direction_tool', TOOL); D = importlib.util.module_from_spec(s); s.loader.exec_module(D)
FS = 130; n = red = 0; ONLY = A.get('--only')


def ok(name, good, got=''):
    global n, red
    n += 1; red += not good; print('ok  ' if good else 'RED ', name, '' if good else f'| {str(got)[:300]}')


def ecg(minutes=5, depth=.2, seed=1, rr=.84, early=17, noise=8, at=None):
    """Narrow beats with an S wave of `depth` times R, and early wide beats. The samples point up when depth is small."""
    r = np.random.default_rng(seed); N = int(FS * 60 * minutes); t = np.arange(N) / FS; x = np.zeros(N)

    def wave(c, a, w):
        i, j = max(0, int((c - 5 * w) * FS)), min(N, int((c + 5 * w) * FS) + 2)
        if i < j: x[i:j] += a * np.exp(-.5 * ((t[i:j] - c) / w) ** 2)
    now, k, E = 1., 0, []
    while now < 60 * minutes - 1:
        k += 1; d = rr + .02 * np.sin(k / 6) + .008 * r.standard_normal()
        if at is not None and not any(a <= now < b for a, b in at): now += d; continue
        if early and k % early == 0:
            c = now - .36 * d; E.append(c); wave(c, 1300, .042); wave(c + .07, -500, .035); wave(c + .28, -420, .06); now += d * .98
        else:
            wave(now - .16, 110, .022); wave(now, 1100, .011); wave(now + .030, -1100 * depth, .011); wave(now + .27, 200, .045); now += d
    return np.clip(np.rint(x + noise * r.standard_normal(N)), -32768, 32767).astype(np.int16), E


def flip(x): return np.where(x == -32768, 32767, -x.astype(int)).astype(np.int16)      # the author wrote it again, and not from the tool
def same(a, b): return all(a[k] == b[k] for k in ('beats', 'score', 'call', 'refused'))
def fake(beats, call=None, refused=None): return dict(beats=list(beats), score=[0.] * len(beats), call=list(call or [False] * len(beats)), refused=list(refused or [False] * len(beats)))


try: detect0, call0 = D.program(ROOT, W)
except D.Stop as e: print('STOP:', e, file=sys.stderr); sys.exit(2)


def kept(kind, f):
    def g(x, *P):
        if '--cache' not in A: return f(x, *P)
        os.makedirs(A['--cache'], exist_ok=True); p = os.path.join(A['--cache'], kind + hashlib.sha256(x.tobytes() + repr([list(map(int, q)) for q in P]).encode()).hexdigest())
        if not os.path.exists(p): json.dump(f(x, *P), open(p + '.new', 'w')); os.rename(p + '.new', p)
        return json.load(open(p))
    return g


detect, call = kept('d', detect0), kept('c', call0); run = lambda x, second=False: D.record(x, detect, call, second); state = lambda x: D.direction(x, detect(x))[0]
RUN = lambda *a: subprocess.run([sys.executable, '-B', TOOL, *a], capture_output=True, text=True)


def a1():
    d = os.path.join(W, 'a1'); os.makedirs(d); R = ROOT; subprocess.run([sys.executable, '-B', R + '/tools/made_up.py', d + '/a.i16', W + '/truth.json'], check=True)
    K = json.load(open(R + '/tests/known-answer.json')); x = np.fromfile(d + '/a.i16', '<i2'); o = run(x)
    ok('A1 the made-up signal is the released one', hashlib.sha256(x.tobytes()).hexdigest() == K['signal_sha256'])
    ok('A1 the state is up', o['direction'] == 'up', o['direction']); ok('A1 the beats of the known answer', o['beats'] == K['beat_list'])
    ok('A1 the calls of the known answer', [int(v) for v in o['call']] == K['call']); ok('A1 the refusals of the known answer', [int(v) for v in o['refused']] == K['refused'])
    f = lambda v: [np.nan if q is None else q for q in v]
    ok('A1 the scores of the known answer', len(o['score']) == len(K['score']) and np.allclose(f(o['score']), f(K['score']), rtol=0, atol=.3, equal_nan=True))   # 0.3 as in known_answer.py: scores move between machines
    ok('A1 up gives no refusal and no line', o['refusedByDirection'] == 0 and o['beatsOnlyOnOpposite'] == 0 and D.line('up') is None)
    d2, out = os.path.join(W, 'b1'), os.path.join(W, 'o1'); os.makedirs(d2); x[:FS * 120].tofile(d2 + '/a.i16')
    subprocess.run(['node', ROOT + f'/frozen/plan-15/beats.mjs', f'{d2}/a.i16={d2}/a.json'], check=True); subprocess.run([sys.executable, '-B', R + '/tools/run3.py', d2, 'a'], check=True, capture_output=True)
    r = RUN('--program', ROOT, '--signals', d2, '--out', out, '--expect', '1', 'a'); ok('A1 the command line ends with 0', r.returncode == 0, r.stderr)
    if r.returncode: return
    g, w = json.load(open(out + '/a.direction.json')), json.load(open(d2 + '/a.run3.json')); ok('A1 the command line gives the calls of tools/run3.py', same(g, w) and len(w['beats']) > 100)
    ok('A1 the old fields and five new ones', set(g) == set(w) | {'direction', 'downOverUp', 'samplesWithNoOpposite', 'refusedByDirection', 'beatsOnlyOnOpposite'} and g['fs'] == 130 and g['samples'] == w['samples'], sorted(g))
    ok('A1 no work folder stays', os.listdir(out) == ['a.direction.json'], os.listdir(out))
    r = RUN('--program', ROOT, '--signals', d2, '--out', out, '--expect', '1', 'a'); ok('cli: an output that is there stops the run', r.returncode == 2 and 'the output is there' in r.stderr, r.stderr)


def a2():
    x, E = ecg(); u, t = run(x), run(flip(x)); ok('A2 the states are up and turned', (u['direction'], t['direction']) == ('up', 'turned'), (u['direction'], t['direction']))
    ok('A2 equal beats, scores and calls', same(u, t)); c = [p / FS for p, a, r in zip(u['beats'], u['call'], u['refused']) if a and not r]
    ok('A2 the signal has PVC calls near the made-up early beats', len(c) >= 15 and all(min(abs(q - e) for e in E) < .15 for q in c), (len(c), len(E)))
    ok('A2 turned refuses no beat by direction', t['refusedByDirection'] == 0 and t['beatsOnlyOnOpposite'] == 0)


def a3():
    for d in (1, 1.2, 1.5, 1.8, 2.1, 2.4):
        for q in (3, 25): s = state(ecg(3, d, seed=5, noise=q, early=0)[0]); ok(f'A3 S of {d} times R, noise {q} µV: never turned', s != 'turned', s)


def a4():
    x, _ = ecg(20, .1, seed=2); y = x.copy(); y[600 * FS:] = flip(x[600 * FS:]); o = run(y); ok('A4 up and then down reads changes', o['direction'] == 'changes', (o['direction'], o['downOverUp']))
    ok('A4 the beats are those of the stored sign', o['beats'] == detect(y))
    s = call(y, detect(y)); t = call(y, detect(flip(y))); ok('A4 changes: the program refuses beats that the two signs do not agree on', o['refusedByDirection'] == sum(D.compare(s, t)[0]) > 0, o['refusedByDirection'])


def a5():
    for k in range(4): s = state(np.rint(150 * np.random.default_rng(k).standard_normal(FS * 300)).astype(np.int16)); ok(f'A5 noise alone {k}: never turned', s != 'turned', s)
    o = run(np.zeros(FS * 300, np.int16)); ok('A5 a flat record: no beats and an empty list', o['direction'] == 'no beats' and o['beats'] == [] and o['downOverUp'] is None, o)
    ok('A5 marks on a flat stretch have no figure', D.direction(np.full(5000, 7, np.int16), [100, 300, 700]) == ('no beats', None))
    o = D.record(np.full(5000, 7, np.int16), lambda x: [100, 300], lambda x, P: fake(P)); ok('A5 marks with no figure give an empty list', o['beats'] == [], o)


def a6():
    r = np.random.default_rng(3); good = half = True; many = 0
    for _ in range(200):
        p = np.cumsum(r.integers(5, 60, 40)); q = np.unique(p + r.integers(-20, 21, 40)); a, b = D.pairs(p, q), D.pairs(q, p); many += len(a)
        good &= sorted((j, i) for i, j in b) == a; half &= all(abs(p[i] - q[j]) <= 13 for i, j in a) and len({i for i, _ in a}) == len(a) == len({j for _, j in a})
        s, t = (fake(z, list(r.random(len(z)) < .5), list(r.random(len(z)) < .3)) for z in (p, q)); u, v = D.compare(s, t), D.compare(t, s); good &= all(u[0][i] == v[0][j] for i, j in a)
        good &= u[1] == len(q) - len(a) and v[1] == len(p) - len(a)
    ok('A6 the exchanged lists give the same pairs and the same words', good); ok('A6 at most 100 ms apart, and one partner each', half and many > 2000, many)
    ok('A6 100 ms is a pair, and one sample more is not', D.pairs([100], [113]) == [(0, 0)] and D.pairs([100], [114]) == [] and D.pairs([100], [87]) == [(0, 0)] and D.pairs([100], [86]) == [])
    ok('A6 the smallest distance goes first', D.pairs([100, 110], [109]) == [(1, 0)] and D.pairs([109], [100, 110]) == [(0, 1)])
    T = lambda c1, r1, c2, r2: D.compare(fake([50], [c1], [r1]), fake([52], [c2], [r2]))[0][0]
    ok('A6 equal answers keep the beat', not T(1, 0, 1, 0) and not T(0, 0, 0, 0)); ok('A6 two calls that differ refuse it', T(1, 0, 0, 0) and T(0, 0, 1, 0)); ok('A6 one refusal refuses it', T(1, 1, 1, 0) and T(0, 0, 0, 1)); ok('A6 two refusals are one answer', not T(1, 1, 0, 1))


def a7():
    x = np.array([-32768, -5, 0, 7, 32767, -32768], np.int16); y, c = D.opposite(x); ok('A7 each sample turns, -32768 becomes 32767, and the count is 2', y.tolist() == [32767, 5, 0, -7, -32767, 32767] and c == 2 and y.dtype == np.int16, (y, c))
    x, _ = ecg(3, early=0); x[5000:5003] = -32768; ok('A7 the output has the count', run(x)['samplesWithNoOpposite'] == 3)
    z = np.zeros(400, np.int16); z[200] = 32767; z[203] = -32768; f = D.direction(z, [200]); ok('A7 the full range does not overflow', f[0] == 'not clear' and abs(f[1] - 32768 / 32767) < 1e-9, f)
    for m, near_, far, want in ((-1000, -2000, 32767, ('up', 1000 / 33767)), (1000, 2000, -32768, ('turned', 33768 / 1000))):
        z = np.full(400, m, np.int16); z[200], z[203] = far, near_; f = D.direction(z, [200]); ok(f'A7 the full range does not overflow, base line {m}', f[0] == want[0] and abs(f[1] - want[1]) < 1e-9, f)


def a8():
    x, _ = ecg(1 / 3, early=0); o = run(x); ok('A8 a record of 20 s has a state', o['direction'] in ('up', 'no beats'), o['direction'])
    ok('A8 a record of 10 samples has a state', run(np.arange(10, dtype=np.int16))['direction'] == 'no beats')
    x, _ = ecg(15, early=0, at=[(0, 200), (700, 900)]); o = run(x); ok('A8 a record with a hole reads up', o['direction'] == 'up' and len(o['beats']) > 300, (o['direction'], len(o['beats'])))
    x, _ = ecg(9, early=0); ok('A8 one block reads up, and its opposite reads turned', (state(x), state(flip(x))) == ('up', 'turned'))


def a9():
    for d in (.2, 1.8):
        x, _ = ecg(5, d, seed=4); P = detect(x); a, b = call(x, P), call(flip(x), P); ok(f'A9 the same marks give the same calls, S of {d}', a == b and len(P) > 300)


def a10():
    for d, w in ((0, ('up', 'turned')), (.2, ('up', 'turned')), (.4, ('up', 'not clear')), (.6, ('up', 'not clear')), (.8, ('up', 'not clear')), (1.5, ('not clear', 'up')), (2, ('not clear', 'up')), (2.4, ('not clear', 'up')), (3, ('turned', 'up')), (4, ('turned', 'up'))):
        x, _ = ecg(5, d, seed=6, early=0); g = D.direction(x, detect(x)), D.direction(flip(x), detect(flip(x))); ok(f'A10 S of {d} times R gives {w[0]} and {w[1]}', (g[0][0], g[1][0]) == w, g)


def spikes(n):  # samples with chosen figures: n = list of (place, reach above, reach below)
    x = np.zeros(max(c for c, _, _ in n) + 200, np.int16)
    for c, h, l in n: x[c], x[c + 3] = h, -l
    return x, [c for c, _, _ in n]


def rule(name, groups, want):  # groups: (block, count, above, below)
    x, P = spikes(sorted((b * 78000 + 100 + 100 * k, h, l) for b, c, h, l in groups for k in range(c))); g = D.direction(x, P); ok(name, g[0] == want[0] and (g[1] is None or abs(g[1] - want[1]) < 1e-9), g)


def a11():
    rule('A11 3 or more, one vote up and none down: turned', [(0, 60, 1000, 100), (1, 59, 100, 500), (2, 59, 100, 500)], ('turned', 5)); rule('rule: 60 beats are a vote', [(0, 60, 1000, 100), (1, 60, 100, 500), (2, 59, 100, 500)], ('changes', 5))
    rule('rule: 59 beats are no vote', [(0, 59, 1000, 100), (1, 60, 100, 500), (2, 59, 100, 500)], ('turned', 5)); rule('rule: 3 is turned', [(0, 5, 100, 300)], ('turned', 3)); rule('rule: below 3 is not clear', [(0, 5, 100, 299)], ('not clear', 2.99))
    rule('rule: 1 is not clear', [(0, 5, 100, 100)], ('not clear', 1)); rule('rule: below 1 is up', [(0, 5, 100, 99)], ('up', .99)); rule('rule: a block of 0.7 is no vote up', [(0, 60, 1000, 700), (1, 70, 100, 500)], ('turned', 5))
    rule('rule: a block below 0.7 is a vote up', [(0, 60, 1000, 699), (1, 70, 100, 500)], ('changes', 5)); rule('rule: a block of 3 is a vote down', [(0, 61, 1000, 100), (1, 60, 100, 300)], ('changes', .1)); rule('rule: a block below 3 is no vote down', [(0, 61, 1000, 100), (1, 60, 100, 299)], ('up', .1))
    rule('rule: the upper middle of two beats', [(0, 1, 100, 50), (0, 0, 1, 1), (1, 1, 100, 400)], ('turned', 4)); rule('rule: nothing above the median counts as 1', [(0, 5, 0, 40)], ('turned', 40)); rule('rule: a block has 600 s', [(0, 30, 1000, 100), (1, 30, 1000, 100), (2, 61, 100, 500)], ('turned', 5))
    x = np.zeros(400, np.int16); x[200], x[208], x[209] = 100, -200, -900; ok('rule: the reach is 8 samples after the mark', D.direction(x, [200])[1] == 2, D.direction(x, [200])); ok('rule: and 8 before it', D.direction(x[::-1], [199])[1] == 2)
    x = np.zeros(400, np.int16); x[174:187] = 50; x[187:227] = 0; x[174:201] = 50; x[200] = 150; ok('rule: the median takes 26 samples on each side', D.direction(x, [200])[1] == .5, D.direction(x, [200]))
    ok('rule: a mark outside the signal has no figure', D.direction(np.arange(300, dtype=np.int16), [-5, 300, 900]) == ('no beats', None))
    J = '''const m=require(process.argv[1]);let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{console.log(JSON.stringify(JSON.parse(s).map(([x,p])=>{const w=m.mainWaveDirection(Int16Array.from(x),p,130);return [w.ratio==null?'no beats':w.reason==='main-wave-direction-changes'?'changes':w.reason?'not clear':w.turnedOver?'turned':'up',w.ratio]})))})'''
    r = np.random.default_rng(8); C = []
    for k in range(60):
        x = np.rint(r.normal(0, 300, 160000) + 200).astype(int); x[::7] = r.integers(-3000, 3000) if k % 2 else 0; x[80000:] *= -1 if k % 3 else 1; C.append((x.tolist(), sorted(r.integers(-20, 160020, 150).tolist())))
    g = json.loads(subprocess.run(['node', '-e', J, os.path.join(HERE, 'ecgdex-wave.js')], input=json.dumps(C), capture_output=True, text=True, check=True).stdout); w = [list(D.direction(np.array(x, np.int16), p)) for x, p in C]
    ok('rule: the same state and figure as the code of ECGDex on 60 made-up records', g == w and len({q[0] for q in w}) >= 3, {q[0] for q in w})
    x, _ = ecg(30, .1, seed=9, early=0, noise=0, at=[(0, 58), (600, 646), (1200, 1246)]); y = flip(x); y[:600 * FS] = x[:600 * FS]; p = detect(y); s, f = D.direction(y, p); o = run(y); b = [sum(c // 78000 == k for c in p) for k in range(3)]
    ok('A11 through the beat finder: turned, and then the second read', b[0] >= 60 > max(b[1:]) and s == 'turned' and o['direction'] in ('turned', 'not clear'), (s, f, b, o['direction']))


def a12():
    s, t = fake([100, 300, 500], [1, 0, 0]), fake([101, 200, 302, 700], [1, 1, 0, 0]); b, c = D.compare(s, t); ok('A12 a beat on the opposite sign only is counted', b == [False, False, True] and c == 2, (b, c))
    x, _ = ecg(5, 1.8, seed=4); y = flip(x); o, s, t = run(x), call(x, detect(x)), call(x, detect(y)); J = {i: j for i, p in enumerate(s['beats']) for j, q in enumerate(t['beats']) if abs(p - q) <= 5}
    ans = lambda z, k: (True, None) if z['refused'][k] else (False, z['call'][k]); hand = [bool(s['refused'][k] or k not in J or ans(s, k) != ans(t, J[k])) for k in range(len(s['beats']))]
    ok('A12 not clear: the list is that of the stored sign', o['direction'] == 'not clear' and o['beats'] == s['beats'] and o['score'] == s['score'] and o['call'] == s['call'], o['direction']); ok('A12 not clear: the refusals agree with a count by hand', o['refused'] == hand, (sum(o['refused']), sum(hand)))
    ok('A12 the two counts', o['beatsOnlyOnOpposite'] == len(t['beats']) - len(J) and o['refusedByDirection'] == sum(k not in J or ans(s, k) != ans(t, J[k]) for k in range(len(s['beats']))), (o['beatsOnlyOnOpposite'], o['refusedByDirection']))
    q = run(x, True); ok('second choice: the calls of the stored sign stay', same(q, s) and q['direction'] == 'not clear' and q['refusedByDirection'] == 0 and q['beatsOnlyOnOpposite'] == 0)
    # made-up answers, because the two signs can agree on each beat of a made-up ECG
    x, P = spikes([(100 + 200 * k, 100, 130) for k in range(20)]); x[0] = 1; Q = [p + 2 for p in P[1:]] + [P[-1] + 60, P[-1] + 90]
    def c(z, M):
        M = list(M); r = fake(M, [False] * len(M), [False] * len(M)); at = {p: i for i, p in enumerate(M)}; own = P[1] in at      # own: the marks of the stored sign
        for k in ((1, 4) if own else (3, 4)): r['refused'][at[P[k] + (0 if own else 2)]] = True
        if own: r['call'][at[P[2]]] = True
        return r
    o = D.record(x, lambda z: P if z[0] > 0 else Q, c); hand = [k in (0, 1, 2, 3, 4) for k in range(20)]
    ok('A12 made-up answers: the refusals agree with a count by hand', o['direction'] == 'not clear' and o['beats'] == P and o['refused'] == hand, (o['direction'], o['refused']))
    ok('A12 made-up answers: the two counts are 4 and 2', (o['refusedByDirection'], o['beatsOnlyOnOpposite']) == (4, 2), (o['refusedByDirection'], o['beatsOnlyOnOpposite']))
    q = D.record(x, lambda z: P if z[0] > 0 else Q, c, True); ok('second choice: made-up answers keep the calls of the stored sign', same(q, c(x, P)) and (q['refusedByDirection'], q['beatsOnlyOnOpposite']) == (0, 0), q['refused'])


def guard():  # made-up beat finders: the marks depend on the sign of the first sample
    x, P = spikes([(100 + 200 * k, 100, 500) for k in range(20)]); x[0] = 1; bad = [c + 60 for c in P]; seen = []; x[[c + 60 for c in P]] = 300; x[[c + 63 for c in P]] = -200
    c = lambda z, M: (seen.append((int(z[0]), list(M))), fake(M, [len(seen) == 1] * len(M)))[1]
    o = D.record(x, lambda z: P if z[0] > 0 else P, c); ok('turn: the nets read the samples as stored, with the marks of the opposite sign', o['direction'] == 'turned' and seen == [(1, P)], (o['direction'], seen[:2]))
    seen.clear(); Q = [c0 + 1 for c0 in P]; o = D.record(x, lambda z: P if z[0] > 0 else Q, c); ok('turn: the marks come from the opposite sign', o['beats'] == Q and o['direction'] == 'turned')
    seen.clear(); Q = [c0 + 10 for c0 in P]; o = D.record(x, lambda z: P if z[0] > 0 else Q, c); first, again, turned = (D.direction(*v)[1] for v in ((x, P), (x, Q), (flip(x), Q)))
    ok('turn: the figure is that of the first read, 3 or more', o['direction'] == 'turned' and o['beats'] == Q and o['downOverUp'] == first >= 3 and first not in (again, turned), (o['downOverUp'], first, again, turned))
    seen.clear(); o = D.record(x, lambda z: P if z[0] > 0 else [c0 + 60 for c0 in P], c); g = D.direction(flip(x), bad)[0]
    ok('turn: a second state that is not up gives not clear, and two lists', g != 'up' and o['direction'] == 'not clear' and seen == [(1, P), (1, bad)] and o['refusedByDirection'] == 20 and o['beatsOnlyOnOpposite'] == 20 and all(o['refused']), (g, o['direction'], len(seen)))
    seen.clear(); o = D.record(x, lambda z: P if z[0] > 0 else [], c); ok('turn: no beat after the turn gives not clear', o['direction'] == 'not clear' and all(o['refused']))
    L = {k: D.line(k) for k in ('turned', 'not clear', 'changes', 'no beats', 'up')}; T = open(os.path.join(ROOT, 'pre-statements', 'plan-28', 'PLAN28.md')).read()
    ok('lines: the words of section 5 of the plan', all(f'| `{k}` | {v} |' in T for k, v in L.items() if v) and L['up'] is None and all(L[k] for k in list(L)[:4])); ok('lines: the second choice does not promise an agreement', all(f'| `{k}` | {D.line(k, True)} |' in T and 'as stored' in D.line(k, True) for k in ('not clear', 'changes')) and D.line('turned', True) == L['turned'])


def cli():
    d = os.path.join(W, 'c'); e = os.path.join(W, 'empty'); os.makedirs(d); os.makedirs(e); ecg(2)[0].tofile(d + '/a.i16'); np.zeros(0, np.int16).tofile(d + '/z.i16'); open(d + '/odd.i16', 'wb').write(b'abc'); R = ROOT; o = os.path.join(W, 'co')
    B = ['--program', R, '--signals', d]; F = B + ['--out', o, '--expect', '1']; r = RUN(*B, '--names'); ok('cli: --names gives the folder and the count', r.returncode == 0 and d in r.stdout and 'count 3' in r.stdout, r)
    for name, a, w in (('an unknown flag', F + ['--what', 'a'], 'unknown flag'), ('no program', ['--signals', d, '--names'], '--program is absent'), ('no signals', ['--program', R, '--names'], '--signals is absent'), ('no out', B + ['--expect', '1', 'a'], '--out is absent'), ('no expect', B + ['--out', o, 'a'], '--expect is absent'),
                       ('a flag two times', F + ['--expect', '1', 'a'], 'two times'), ('a flag with no value', B + ['--out', '--expect', '1', 'a'], 'needs a value'), ('a count that is not there', B + ['--out', o, '--expect', '2', 'a'], '1 tags, and not 2'), ('a count of 0', B + ['--out', o, '--expect', '0'], 'a count of 1'),
                       ('a tag two times', B + ['--out', o, '--expect', '2', 'a', 'a'], 'a tag stands'), ('a path as a tag', F + ['../c/a'], 'not a path'), ('a tag that is not there', F + ['q'], 'no signal for q'), ('--names with a tag', B + ['--names', 'a'], 'two folders only'), ('an empty folder', ['--program', R, '--signals', e, '--names'], 'no signal in the folder'),
                       ('a folder that is not there', ['--program', R, '--signals', d + 'x', '--names'], 'no folder'), ('half a sample', F + ['odd'], '16-bit'), ('an empty signal', F + ['z'], 'an empty signal'), ('another program', ['--program', d, '--signals', d, '--out', o, '--expect', '1', 'a'], 'no frozen/plan-15')):
        r = RUN(*a); ok(f'cli: {name} stops with 2', r.returncode == 2 and 'STOP: ' in r.stderr and w in r.stderr, (r.returncode, r.stderr[-200:]))
    ok('cli: no stop leaves an output or a work folder', not os.path.exists(o) or os.listdir(o) == [], os.path.exists(o) and os.listdir(o))
    p = os.path.join(W, 'p'); q = p + '/frozen/plan-15'; os.makedirs(p + '/frozen'); os.symlink(os.path.abspath(R) + '/frozen/plan-15', p + '/x'); subprocess.run(['cp', '-rL', os.path.abspath(R) + '/frozen/plan-15', q], check=True)

    def stop(w):
        try: D.frozen(p); return False
        except D.Stop as z: return w in str(z)
    ok('frozen: a true copy passes', D.frozen(p) == q); open(q + '/caller.py', 'a').write('\n'); ok('frozen: a changed file stops', stop('changed: ./caller.py')); os.remove(q + '/caller.py'); ok('frozen: an absent file stops', stop('absent: ./caller.py')); open(q + '/SHA256SUMS', 'a').write('\n'); ok('frozen: another list stops', stop('not that of plan 15'))


G = dict(a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, a6=a6, a7=a7, a8=a8, a9=a9, a10=a10, a11=a11, a12=a12, guard=guard, cli=cli)
if ONLY and not set(ONLY.split(',')) <= set(G): print('STOP: no such group', ONLY, file=sys.stderr); sys.exit(2)
for k, f in G.items():
    if ONLY and k not in ONLY.split(','): continue
    try: f()
    except Exception as e: ok(f'{k} ended with an error', False, repr(e))
print(f'{n} tests, {red} red'); sys.exit(1 if red or not n else 0)
