# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 14 (PLAN14.md): merge13.py with the raw logit as the base, a stricter threshold and a precision limit.
# usage: merge14.py arms    the five arms, three runs each, fit noise only, and the choice of section 6
#        merge14.py check   the one read of the check noise, for the final arm only
# fit(), feats() and run() follow fit.py and merge.py of the probe line by line. The small choices are in PLAN13-DETAILS.md.
import itertools, json, os, sys, time
import numpy as np, torch, torch.nn as nn
torch.set_num_threads(6); os.chdir(os.environ['KLOPYTAT_WORK']); T0 = time.time()
K3 = ('em', 'ma', 'bw'); PA = list(itertools.combinations(range(5), 2)); TR = list(itertools.combinations(range(5), 3))
NM = 'm0 g0 pg ng gap cnt seat cosW amp res r1 r2 r5 disc lr hfE levy dlevy rr odd'.split(); GN = [n for n in NM if n not in ('odd', 'rr')]; LOG = {'g0', 'amp', 'res', 'lr', 'hfE'}
META = json.load(open('p12/lab/meta.json')); PREC = 0.85; TG = {'n': 0.5, 'em0': 3., 'ma0': 3., 'bw0': 3.}
ORD = sorted(META.items(), key=lambda z: z[0] + '.')  # the record order of the probe
say = lambda *a: print(*a, f'{time.time()-T0:.0f}s', flush=True)
BASE = dict(split='mirror', merge='net', geo='base', rows='triple', logit='raw', mixed=False)
ARMS = {'base': {}, 'N': dict(geo=None), 'Q': dict(logit='lower'), 'M': dict(mixed=True), 'T': dict(geo='rec')}; SIMPLE = 'N T base Q M'.split()


class Rec:
    def __init__(s, t):
        m = META[t]; s.t, s.m, s.fold, s.set, s.n = t, m, m['fold'], m['set'], m['n']
        s.kind = f"{m['kind']}{m['part']}" if m['kind'] else None; s.key = s.kind if s.set == 'n' and s.kind else ('mx' if s.kind else s.set)
        L = s.L = np.fromfile(f'p12/lab/{t}.u8', np.uint8)
        if s.key == 'mx':
            s.T = np.where(np.isin(L, [78, 86, 83, 70]), L, 0); s.dead = L == 1; s.hours, s.totV = m['hours'], m['totV']; s.P = np.array(json.load(open(f'p12/n6/b/{t}.json'))['P'], np.int64)
        else:  # the labels of the probe
            z = np.load(f'p13/probe/geo/{t}.lab.npz'); s.T = np.array([ord(c) if c else 0 for c in z['T']], np.uint8); s.dead = z['dead']; s.hours = float(z['hours']); s.totV = int(z['totV']); s.P = z['P']
        s.neg = ~s.dead & (s.T != 86) & (s.T != 70); s.V = s.T == 86; q = s.P % 117000; s.first = {'mirror': np.minimum(q, 116999 - q) < 29250, 'leaky': s.P % 58500 < 29250}; s.g = {}; s.net = {}

    def geo(s, mode):
        if mode not in s.g:
            F = np.load(f'p13/geo_{mode}/{s.t}.npy'); o = []
            for n in GN:
                v = F[:, NM.index(n)].astype(np.float32)
                if n in LOG: v = np.log(np.maximum(v, 1e-3))
                if n in ('pg', 'ng', 'gap'): v = np.clip(v, 0, 4)
                o.append(v)
            s.g = {mode: np.stack(o, 1)}; s.rr = {mode: F[:, NM.index('rr')].astype(np.float64) * 130}; s.B = {mode: np.load(f'p13/geo_{mode}/{s.t}.nb.npy')}
        return s.g[mode]

    def nets(s, key):  # (raw, scaled), 52 rows: r pairs 0-9, v pairs 10-19, r outer 20-25, v outer 26-31, r triple 32-41, v triple 42-51
        if key not in s.net:
            p = ('p12/n6/net8/' if s.key == 'mx' else 'n6/net8/') if key == 'old' else f'p13/net/{key}/'; a = np.fromfile(f'{p}{s.t}.f32', np.float32).reshape(32, s.n); t3 = f'p13/net3/{key}/{s.t}.f32'
            if os.path.exists(t3): a = np.concatenate([a, np.fromfile(t3, np.float32).reshape(20, s.n)])
            c = np.nanmedian(a, 1, keepdims=True); iq = np.nanpercentile(a, 75, 1) - np.nanpercentile(a, 25, 1); q1 = np.nanpercentile(a, 25, axis=1)[:, None]; s.net = {key: (a, ((a - c) / (iq[:, None] + .5)).astype(np.float32), ((a - c) / (c - q1 + .5)).astype(np.float32))}
        return s.net[key]


def rowset(A, f, i, role, j):
    """The (r, v) net rows that a record reads. f: held-out fold, i: threshold fold or None, role: train | thr | test, j: fold of the record."""
    pr = lambda a, b: PA.index((min(a, b), max(a, b)))
    if A['rows'] == 'in':
        return [(20 + f, 26 + f)] if i is None else [(pr(f, i), 10 + pr(f, i))]
    if role == 'test':
        return [(pr(f, k), 10 + pr(f, k)) for k in range(5) if k != f]
    if role == 'thr' or i is None or A['rows'] == 'out':
        return [(pr(f, j), 10 + pr(f, j))]
    k = TR.index(tuple(sorted((f, i, j)))); return [(32 + k, 42 + k)]


def feats(r, A, key, q):
    o = [r.geo(A['geo'])] if A['geo'] else []; raw, sc, low = r.nets(key)
    for on, Z in ((A['logit'] in ('scaled', 'both'), sc), (A['logit'] in ('raw', 'both'), raw), (A['logit'] == 'lower', low)):
        if on:
            for h in (1, 0): o.append(np.mean(np.stack([Z[p[h]] for p in q]), 0)[:, None])
    return np.concatenate(o, 1)


def fit(A, tr, X, seed):
    xs, ys, gs = [], [], []; rng = np.random.RandomState(seed)
    for r, Z in zip(tr, X):
        ok = ~r.dead & (r.T != 70); noisy = r.kind is not None; v = ok & r.V; n = np.where(ok & ~r.V)[0]
        if r.set == 'n' and noisy: v = v & False
        if noisy: n = n[r.first[A['split']][n]]; v = v & r.first[A['split']]
        mk = r.T[n] == 0
        if r.key == 'mx': n = n[~mk]; keep = n
        else: keep = np.r_[n[mk], rng.permutation(n[~mk])[:6000 if r.set == 'n' else 99999]]
        if v.any(): xs.append(Z[v]); ys.append(np.ones(v.sum())); gs.append(np.full(v.sum(), 0))
        xs.append(Z[keep]); ys.append(np.zeros(len(keep))); gs.append(np.full(len(keep), 5) if r.key == 'mx' else np.where(r.T[keep] == 0, 2, 1) + (2 if noisy else 0))
    x = np.concatenate(xs); y = np.concatenate(ys); g = np.concatenate(gs); nr = {'scaled': 0, 'raw': 2, 'both': 2, 'lower': 2}[A['logit']]
    lo, hi = (np.nanpercentile(x[:, -nr:], [1, 99], axis=0) if nr else (0, 0))
    def cl(a):
        if not nr: return a
        a = a.copy(); a[:, -nr:] = np.clip(a[:, -nr:], lo, hi); return a
    x = cl(x); mu = np.nanmean(x, 0); sd = np.nanstd(x, 0) + 1e-6
    f = lambda a: np.nan_to_num(np.concatenate([np.clip((a - mu) / sd, -6, 6), np.isnan(a)], 1).astype(np.float32))
    w = np.zeros(len(y), np.float32)
    for q in np.unique(g): w[g == q] = 1 / (g == q).sum() * (4 if q == 0 else 1)
    w *= len(y) / w.sum()
    if A['merge'] == 'linear':  # logistic, ridge 1e-3, Newton
        D = np.concatenate([f(x), np.ones((len(y), 1))], 1).astype(np.float64); b = np.zeros(D.shape[1]); W = w / w.sum(); J = np.eye(len(b)) * 1e-3; J[-1, -1] = 0
        for _ in range(40):
            p = 1 / (1 + np.exp(-np.clip(D @ b, -30, 30))); G = D.T @ (W * (p - y)) + J @ b; H = (D * (W * p * (1 - p))[:, None]).T @ D + J + np.eye(len(b)) * 1e-9; d = np.linalg.solve(H, G); b -= d
            if np.abs(d).max() < 1e-7: break
        return lambda a: (np.concatenate([f(cl(a)), np.ones((len(a), 1))], 1) @ b).astype(np.float32)
    torch.manual_seed(seed); net = nn.Sequential(nn.Linear(2 * x.shape[1], 32), nn.GELU(), nn.Linear(32, 32), nn.GELU(), nn.Linear(32, 1)); op = torch.optim.AdamW(net.parameters(), 3e-3, weight_decay=1e-2)
    Xt = torch.from_numpy(f(x)); Y = torch.from_numpy(y.astype(np.float32)); W = torch.from_numpy(w)
    for ep in range(12):
        for g_ in op.param_groups: g_['lr'] = 3e-3 * (1 - ep / 12) + 1e-4
        pr = torch.randperm(len(Y))
        for i in range(0, len(Y), 4096):
            j = pr[i:i + 4096]; l = (nn.functional.binary_cross_entropy_with_logits(net(Xt[j])[:, 0], Y[j], reduction='none') * W[j]).mean(); op.zero_grad(); l.backward(); op.step()
    def sc(a):
        with torch.no_grad(): return net(torch.from_numpy(f(cl(a))))[:, 0].numpy()
    return sc


def limits(S, A, drop=None):  # the four thresholds on scored records
    o = []
    for k, v in TG.items():
        z = [(r, s) for r, s in S if r.key == k and (r.m['parent'] or r.t) != drop]; q = []
        for r, s in z: q.append(s[r.neg & ~r.first[A['split']]] if k != 'n' else s[r.neg])
        h = sum(r.hours for r, _ in z) / (1 if k == 'n' else 2); q = np.sort(np.concatenate(q))[::-1]; o.append(q[int(v * h)])
    z = [(r, s) for r, s in S if r.key == 'm']; a = np.concatenate([s[r.V] for r, s in z]); b = np.concatenate([s[np.isin(r.T, [78, 83]) & ~r.dead] for r, s in z])
    v = np.concatenate([a, b]); t = np.r_[np.ones(len(a)), np.zeros(len(b))]; k = np.argsort(-v, kind='stable'); p = np.cumsum(t[k]) / np.arange(1, len(v) + 1); w = np.nonzero(p >= PREC)[0]
    o.append(np.nextafter(v[k][w[-1]], np.float32(-np.inf)) if len(w) else v.max())  # a call is a score above the threshold
    return o


BIND = []


def run(R, A, key, seed, keepS=False):
    """Nested scores and thresholds. Returns per held-out record (score, threshold) and the leave-one-quiet-record-out thresholds."""
    out, TH, LO = {}, {}, {}
    use = [r for r in R if not (r.kind and r.kind[-1] == '1')]; trn = [r for r in use if A['mixed'] or r.key != 'mx']
    for f in range(5):
        S = []; 
        for i in range(5):
            if i == f: continue
            tr = [r for r in trn if r.fold not in (f, i)]; sc = fit(A, tr, [feats(r, A, key, rowset(A, f, i, 'train', r.fold)) for r in tr], seed)
            for r in use:
                if r.fold == i: S.append((r, sc(feats(r, A, key, rowset(A, f, i, 'thr', i)))))
        l5 = limits(S, A); TH[f] = max(l5); BIND.append(['clean', 'em', 'ma', 'bw', 'precision'][int(np.argmax(l5))]); LO[f] = {p: max(limits(S, A, p)) for p in sorted({r.m['parent'] or r.t for r, _ in S if r.set == 'n'})}
        tr = [r for r in trn if r.fold != f]; sc = fit(A, tr, [feats(r, A, key, rowset(A, f, None, 'train', r.fold)) for r in tr], seed)
        for r in R:
            if r.fold == f: out[r.t] = sc(feats(r, A, key, rowset(A, f, None, 'test', f)))
        if keepS: LO[f]['S'] = [(r, s) for r, s in S]
    return out, TH, LO


def figs(R, A, res):
    out, TH, LO = res; f = {}; by = lambda k: [r for r in R if r.key == k]; mm = by('m'); tv = sum(r.totV for r in mm); hit = lambda th: sum(int((out[r.t][r.V] > th[r.fold]).sum()) for r in mm)
    f['found'] = hit(TH) / tv
    for k in ('n', 'em0', 'ma0', 'bw0'):
        z = by(k); f[k] = float(sum((out[r.t][r.neg & (~r.first[A['split']] if k != 'n' else True)] > TH[r.fold]).sum() for r in z) / (sum(r.hours for r in z) / (1 if k == 'n' else 2)))
    H = sum(r.hours for r in mm); f['arrStrict'] = float(sum((out[r.t][r.neg] > TH[r.fold]).sum() for r in mm) / H); fp = sum(int((out[r.t][np.isin(r.T, [78, 83]) & ~r.dead] > TH[r.fold]).sum()) for r in mm)
    f['arrFph'] = fp / H; f['precision'] = hit(TH) / max(1, hit(TH) + fp)
    qs = sorted({p for f_ in LO for p in LO[f_]} - {'S'}); lo = [hit({g: LO[g].get(p, TH[g]) for g in range(5)}) / tv for p in qs]; f['leaveOneQuietOut'] = [min(lo), float(np.median(lo)), max(lo)]
    return f


rd = lambda x: json.loads(json.dumps(x), parse_float=lambda v: round(float(v), 4))
if __name__ == '__main__':
    import merge12 as Q
    what = sys.argv[1]; ck = what == 'check'
    if ck and os.path.exists('p14/check14.json'): sys.exit('the check noise had its read')

    class Told:  # the caller of merge12.figures: the call and "cannot tell" (plan 12 section 6), with the normal beats of plan 13
        def __init__(s, R, A, key, seed):
            s.res = run(R, A, key, seed, keepS=True); out, TH, LO = s.res; s.q = {}; s.lim = {}; byt = {r.t: r for r in R}
            def un(r, c):
                z = s.q.get(r.t) or Q.Rec(r.t); g_ = A['geo'] or 'base'; r.geo(g_); z.B, z.rr = r.B[g_], r.rr[g_]; s.q[r.t] = z; return z.unexplained(c)
            for f in range(5):
                a, b = [], []
                for r, sc in LO[f]['S']:
                    if r.key in ('n', 'm'):
                        u = un(r, sc > TH[f]); z = s.q[r.t]; (a if r.key == 'n' else b).append(u[z.live] if r.key == 'n' else u[z.pvc])
                s.lim[f] = float(max(np.percentile(np.concatenate(a), 98), np.percentile(np.concatenate(b), 95))); del LO[f]['S']
            s.o = {t: (out[t] > TH[byt[t].fold],) for t in out}; s.o = {t: (c, un(byt[t], c) > s.lim[byt[t].fold]) for t, (c,) in s.o.items()}; s.R = [s.q[t] for t in out]

        def out(s, z, mode): return s.o[z.tag]


    def score(R, A, s):
        BIND.clear(); C = Told(R, A, f'P8{s}', s); f = Q.figures(C, C.R, 'held', part=1 if ck else 0); f['probeFigures'] = figs(R, A, C.res); f['limit'] = C.lim; f['binds'] = list(BIND)
        f['eight'] = f['seven'] + [f['clean']['arrPrecTold']]; f['pass8'] = f['pass'] + [bool((f['clean']['arrPrecTold'] or 0) >= .80)]; return f

    def tell(nm, s, f):
        say(nm, s, 'eight', rd(f['eight']), sum(f['pass8']), 'found/told/foundTold/precision', [rd([f[K]['found'], f[K]['toldShare'], f[K]['foundTold'], f[K]['arrPrecTold']]) for K in ('clean',) + K3], 'binds', f['binds'])

    if not ck:
        R = [Rec(t) for t, m in ORD if m['part'] != 1]; res = {}; ok = {}
        for nm, ch in ARMS.items():
            for s in range(3):
                res.setdefault(nm, []).append(score(R, {**BASE, **ch}, s)); tell(nm, s, res[nm][-1]); json.dump(res, open('p14/arms14.json', 'w'), indent=1)
        mean = lambda nm: float(np.mean([f['seven'][2] for f in res[nm]])); ok = [nm for nm in ARMS if all(all(f['pass8']) for f in res[nm])]; ok.sort(key=lambda nm: -mean(nm)); final = None
        if ok: final = ok[0]
        if len(ok) > 1 and mean(ok[0]) - mean(ok[1]) < .01: final = min(ok[:2], key=SIMPLE.index)
        g = [a['seven'][2] - b['seven'][2] for a, b in zip(res['base'], res['N'])]; g0 = [a['clean']['found'] - b['clean']['found'] for a, b in zip(res['base'], res['N'])]
        z = {'pass': ok, 'final': final, 'A': {**BASE, **ARMS[final]} if final else None, 'geometryGainAfterRefusal': g, 'geometryGainBefore': g0}; json.dump(z, open('p14/choice14.json', 'w'), indent=1); say('choice', json.dumps(rd(z)))
    else:
        z = json.load(open('p14/choice14.json')); A = z['A'] or sys.exit('no final arm'); R = [Rec(t) for t, m in ORD]; res = {'arm': z['final'], 'runs': []}
        for s in range(3): res['runs'].append(score(R, A, s)); tell(z['final'], s, res['runs'][-1]); json.dump(res, open('p14/check14.json', 'w'), indent=1)
    say('DONE')
