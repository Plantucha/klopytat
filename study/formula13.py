# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 13 (PLAN13.md, stamped be21dda): the merge of the probe, one change at a time.
# formula13.py: a copy of merge13.py with section 12, the written score fitted to the output of the final arm. usage: formula13.py formula (fit noise only)
# usage of the rest: merge13.py repro   steps 1 and 2: this code with the leaky split must give the figures of the probe; then the corrected split
#        merge13.py arms    steps 3 and 4: the base and the arms, three runs each, fit noise only
#        merge13.py final   step 5 on the fit noise: the choice of section 8, with and without the mixed records
#        merge13.py check   the one read of the check noise, for the final arm only
# fit(), feats() and run() follow fit.py and merge.py of the probe line by line. The small choices are in PLAN13-DETAILS.md.
import itertools, json, os, sys, time
import numpy as np, torch, torch.nn as nn
torch.set_num_threads(6); os.chdir(os.environ['KLOPYTAT_WORK']); T0 = time.time()
K3 = ('em', 'ma', 'bw'); PA = list(itertools.combinations(range(5), 2)); TR = list(itertools.combinations(range(5), 3))
NM = 'm0 g0 pg ng gap cnt seat cosW amp res r1 r2 r5 disc lr hfE levy dlevy rr odd'.split(); GN = [n for n in NM if n not in ('odd', 'rr')]; LOG = {'g0', 'amp', 'res', 'lr', 'hfE'}
META = json.load(open('p12/lab/meta.json')); TG = {'n': 1.0, 'em0': 3., 'ma0': 3., 'bw0': 3.}
ORD = sorted(META.items(), key=lambda z: z[0] + '.')  # the record order of the probe
say = lambda *a: print(*a, f'{time.time()-T0:.0f}s', flush=True)
BASE = dict(split='mirror', merge='net', geo='base', rows='out', logit='scaled', mixed=False)
ARMS = {'L': dict(merge='linear'), 'T': dict(geo='rec'), 'I': dict(rows='in'), 'W': dict(logit='raw'), 'B': dict(logit='both'), 'C': dict(rows='triple')}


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
            c = np.nanmedian(a, 1, keepdims=True); iq = np.nanpercentile(a, 75, 1) - np.nanpercentile(a, 25, 1); s.net = {key: (a, ((a - c) / (iq[:, None] + .5)).astype(np.float32))}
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
    o = [r.geo(A['geo'])]; raw, sc = r.nets(key)
    for on, Z in ((A['logit'] != 'raw', sc), (A['logit'] != 'scaled', raw)):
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
    x = np.concatenate(xs); y = np.concatenate(ys); g = np.concatenate(gs); nr = {'scaled': 0, 'raw': 2, 'both': 2}[A['logit']]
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
    if A.get('formula'): return distil(sc, lambda a: f(cl(a))[:, :x.shape[1]], x, w, A['formula'])
    return sc


FORMS = []
def distil(sc, z, x, w, nt):
    """Forward steps, weighted least squares on the score of the net (clipped at 8). A term: an input, an input above or below a fixed value, or a product of two inputs."""
    rng = np.random.RandomState(0); i = rng.choice(len(x), min(60000, len(x)), p=w / w.sum()); Z = z(x[i]).astype(np.float64); y = np.clip(sc(x[i]), -8, 8).astype(np.float64); d = Z.shape[1]
    kn = np.percentile(Z, [10, 25, 50, 75, 90], axis=0); T = [('in', a) for a in range(d)] + [(o, a, float(kn[q, a])) for a in range(d) for q in range(5) for o in ('above', 'below')] + [('x', a, b) for a in range(d) for b in range(a, d)]
    def col(Z, t): return Z[:, t[1]] if t[0] == 'in' else Z[:, t[1]] * Z[:, t[2]] if t[0] == 'x' else np.maximum(Z[:, t[1]] - t[2], 0) if t[0] == 'above' else np.maximum(t[2] - Z[:, t[1]], 0)
    M = np.stack([col(Z, t) for t in T] + [np.ones(len(y))], 1); G = M.T @ M / len(y); b = M.T @ y / len(y); sel = [len(T)]
    for _ in range(nt):
        best = (np.inf, None)
        for k in range(len(T)):
            if k in sel: continue
            q = sel + [k]; c = np.linalg.solve(G[np.ix_(q, q)] + 1e-6 * np.eye(len(q)), b[q]); e = -2 * c @ b[q] + c @ G[np.ix_(q, q)] @ c
            if e < best[0]: best = (e, k)
        sel.append(best[1])
    c = np.linalg.solve(G[np.ix_(sel, sel)] + 1e-6 * np.eye(len(sel)), b[sel]); tt = [T[k] for k in sel[1:]]; FORMS.append({'terms': [[t[0], *[(GN + ['v', 'r'])[u] if n == 0 or t[0] == 'x' else u for n, u in enumerate(t[1:])]] for t in tt], 'r2': float(1 - np.mean((M[:, sel] @ c - y) ** 2) / y.var())})
    def out(a):
        Z = z(a).astype(np.float64); return (c[0] + sum(q * col(Z, t) for q, t in zip(c[1:], tt))).astype(np.float32)
    return out


def limits(S, A, drop=None):  # the four thresholds on scored records
    o = []
    for k, v in TG.items():
        z = [(r, s) for r, s in S if r.key == k and (r.m['parent'] or r.t) != drop]; q = []
        for r, s in z: q.append(s[r.neg & ~r.first[A['split']]] if k != 'n' else s[r.neg])
        h = sum(r.hours for r, _ in z) / (1 if k == 'n' else 2); q = np.sort(np.concatenate(q))[::-1]; o.append(q[int(v * h)])
    return o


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
        TH[f] = max(limits(S, A)); LO[f] = {p: max(limits(S, A, p)) for p in sorted({r.m['parent'] or r.t for r, _ in S if r.set == 'n'})}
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
    what = sys.argv[1]
    if what == 'repro':
        R = [Rec(t) for t, m in ORD if m['part'] != 1 and not (m['set'] == 'm' and m['kind'])]; say('records', len(R)); o = {}
        for sp in ('leaky', 'mirror'):
            A = {**BASE, 'split': sp}; o[sp] = figs(R, A, run(R, A, 'old', 0)); say(sp, json.dumps(rd(o[sp])))
        json.dump(o, open('p13/repro13.json', 'w'), indent=1)
    if what == 'arms':
        R = [Rec(t) for t, m in ORD if m['part'] != 1 and not (m['set'] == 'm' and m['kind'])]; o = {}
        for nm in sys.argv[2:] or ['base', *ARMS]:
            A = {**BASE, **ARMS.get(nm, {})}
            for s in range(3): o.setdefault(nm, []).append(figs(R, A, run(R, A, f'P8{s}', s))); say(nm, s, json.dumps(rd(o[nm][-1]))); json.dump(o, open('p13/arms13.json', 'w'), indent=1)
    if what in ('final', 'check', 'formula'):
        import merge12 as Q
        for f in ('p13/check13.json',):
            if what == 'check' and os.path.exists(f): sys.exit('the check noise had its read')

        class Told:  # the caller of merge12.figures: the call and "cannot tell" (plan 12 section 6), with the normal beats of plan 13
            def __init__(s, R, A, key, seed):
                s.res = run(R, A, key, seed, keepS=True); out, TH, LO = s.res; s.q = {}; s.lim = {}; byt = {r.t: r for r in R}
                def un(r, c):
                    z = s.q.get(r.t) or Q.Rec(r.t); r.geo(A['geo']); z.B, z.rr = r.B[A['geo']], r.rr[A['geo']]; s.q[r.t] = z; return z.unexplained(c)
                for f in range(5):
                    a, b = [], []
                    for r, sc in LO[f]['S']:
                        if r.key in ('n', 'm'):
                            u = un(r, sc > TH[f]); z = s.q[r.t]; (a if r.key == 'n' else b).append(u[z.live] if r.key == 'n' else u[z.pvc])
                    s.lim[f] = float(max(np.percentile(np.concatenate(a), 98), np.percentile(np.concatenate(b), 95))); del LO[f]['S']
                s.o = {t: (out[t] > TH[byt[t].fold],) for t in out}; s.o = {t: (c, un(byt[t], c) > s.lim[byt[t].fold]) for t, (c,) in s.o.items()}; s.R = [s.q[t] for t in out]

            def out(s, z, mode): return s.o[z.tag]

        ck = what == 'check'
        if what == 'formula':
            z = json.load(open('p13/final13.json')); R = [Rec(t) for t, m in ORD if m['part'] != 1]; res = {}; todo = {'formula, 12 terms': {**z['A'], 'formula': 12}}
        elif not ck:
            arms = json.load(open('p13/arms13.json')); b = arms['base']; R = [Rec(t) for t, m in ORD if m['part'] != 1]; mean = lambda v: float(np.mean([x['found'] for x in v])); J = []; why = {}
            for nm in 'LTIWB':
                g = [x['found'] - y['found'] for x, y in zip(arms[nm], b)]; ok = all(x['n'] <= 1.5 and max(x['em0'], x['ma0'], x['bw0']) <= 5 for x in arms[nm]); why[nm] = {'gain': g, 'meanGain': float(np.mean(g)), 'limitsKept': ok, 'joins': bool(np.mean(g) >= .01 and min(g) > 0 and ok)}
                if why[nm]['joins']: J.append(nm)
            if 'W' in J and 'B' in J: J.remove('W' if mean(arms['B']) >= mean(arms['W']) else 'B')
            say('joins', J, json.dumps(rd(why))); tries = {}
            mk = lambda js: {**BASE, **ARMS['C'], **{k: v for j in js for k, v in ARMS[j].items()}}
            for js in ([[]] if not J else [[J[0]]] if len(J) == 1 else [[j] for j in J] + [J]):
                nm = '+'.join(['C'] + js); A = mk(js); tries[nm] = {'A': A, 'runs': [figs(R, A, run([r for r in R if r.key != 'mx'], A, f'P8{s}', s)) for s in range(3)]}; say(nm, json.dumps(rd(tries[nm]['runs'])))
            ch = max(tries, key=lambda k: mean(tries[k]['runs'])); res = {'joins': why, 'tries': tries, 'chosen': ch, 'A': {**tries[ch]['A'], 'mixed': True}}; say('chosen', ch); todo = {'without mixed records': tries[ch]['A'], 'final arm': res['A']}
        else:
            z = json.load(open('p13/final13.json')); R = [Rec(t) for t, m in ORD]; res = {'A': z['A'], 'chosen': z['chosen']}; todo = {'final arm': z['A']}
        for nm, A in todo.items():
            for s in range(3):
                C = Told(R, A, f'P8{s}', s); f = Q.figures(C, C.R, 'held', part=1 if ck else 0); f['probeFigures'] = figs(R, A, C.res); f['limit'] = C.lim; res.setdefault(nm, []).append(f)
                say(nm, s, 'seven', rd(f['seven']), sum(map(bool, f['pass'])), 'found/told/foundTold', [rd([f[K]['found'], f[K]['toldShare'], f[K]['foundTold']]) for K in ('clean',) + K3], 'precision', rd([f[K]['arrPrecBefore'] for K in ('clean',) + K3]))
                res[nm][-1]['forms'] = FORMS[-25:]; json.dump(res, open(f'p13/{what}13.json', 'w'), indent=1)
    say('DONE')
