# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 12 sections 5 to 11 (PLAN12.md, stamped 964b31c). The merged caller, "cannot tell", the idea tests and the figures.
# usage: merge12.py ideas          fit noise only: the tests of section 9 (net set P8)
#        merge12.py final [SET..]  the one read of the check noise: all callers, net sets and runs, and the old line
# `ideas` loads no check-noise tag. The small choices are in PLAN12-DETAILS.md.
import json, os, sys, time
import numpy as np
os.chdir(os.environ['KLOPYTAT_WORK'])
FS = 130; T0 = time.time(); K3 = ('em', 'ma', 'bw'); N_, V_, S_, F_, DEAD, OTHER = 78, 86, 83, 70, 1, 81
META = json.load(open('p12/lab/meta.json')); PAIRS = [(a, b) for a in range(5) for b in range(a + 1, 5)]
pix = lambda a, b: PAIRS.index((min(a, b), max(a, b)))
COL = {'S': [0, 1], 'A': [2, 3], 'R': [4, 5], 'H': [6, 7, 8, 9, 10], 'N': [11], 'U': [12]}
PRC, PRN = 1.0, 3.5  # the inner false calls per hour of section 5
say = lambda *a: print(*a, f'{time.time()-T0:.0f}s', flush=True)


class Rec:
    def __init__(s, tag):
        m = META[tag]; s.tag, s.m, s.fold, s.n, s.set, s.kind, s.part = tag, m, m['fold'], m['n'], m['set'], m['kind'], m['part']
        s.L = np.fromfile(f'p12/lab/{tag}.u8', np.uint8); g = np.fromfile(f'p12/geo/{tag}.f32', np.float32).reshape(12, s.n); s.G = g[:11].astype(np.float32); s.rr = g[11].astype(np.float64)
        d = 'n6/b/' if os.path.exists(f'n6/b/{tag}.json') else 'p12/n6/b/'
        s.P = np.array(json.load(open(f'{d}{tag}.json'))['P'], np.int64); s.B = np.load(f'p12/geo/{tag}.nb.npy'); assert len(s.L) == len(s.P) == s.n
        s.hours = m['hours']; s.live = (s.L != DEAD) & (s.L != F_); s.pvc = s.L == V_
        s.falseq = s.live & ~s.pvc                                     # quiet records: any call here is false, as in plans 5 to 11
        s.false1 = (s.L == N_) | (s.L == S_)                           # arrhythmia records: the reading of section 11
        s.false2 = s.false1 | (s.L == 0)                               # the strict reading: also a call with no annotation within 150 ms
        s.net = {}; s._st = None

    def loadnet(s, k):
        v = np.fromfile(f'p12/net/{k}/{s.tag}.f32', np.float32).reshape(16, s.n); q = np.nanpercentile(v, [25, 50, 75], axis=1)
        s.net[k] = (v, ((v - q[1][:, None]) / (q[2] - q[0] + 0.5)[:, None]).astype(np.float32))

    def X(s, cols, key, row):
        x = np.empty((s.n, len(cols)), np.float32)
        for j, c in enumerate(cols):
            x[:, j] = s.G[c] if c < 11 else s.net[key][0 if c == 12 else 1][row]
        return x

    def unexplained(s, call):  # section 6: the share of the 10 s around each beat that no stretch explains
        P, B, n = s.P, s.B, s.n; a = np.maximum(P - 5 * FS, 0).astype(float); b = np.minimum(P + 5 * FS, s.m['N']).astype(float); out = np.ones(n)
        if len(B) < 2:
            return out
        C = P[call]; held = np.searchsorted(C, B[1:] + 10, 'right') > np.searchsorted(C, B[:-1] - 10, 'left'); d = np.diff(B).astype(float)
        j = np.searchsorted(B, a, 'right') - 1; ex = np.zeros(n); ok = ~np.isnan(s.rr); act = ok.copy(); k = j
        while act.any():
            v = act & (k >= 0) & (k < len(d)); kk = k[v]; r = d[kk] / s.rr[v]; e = held[kk] | ((r >= 0.7) & (r <= 1.3))
            ov = np.minimum(b[v], B[kk + 1]) - np.maximum(a[v], B[kk]); ex[v] += np.where(e, np.maximum(ov, 0), 0); k = k + 1
            act &= (k < len(d)) & (B[np.minimum(np.maximum(k, 0), len(B) - 1)] < b)
        out[ok] = 1 - ex[ok] / np.maximum(b[ok] - a[ok], 1); return np.clip(out, 0, 1)


def fit(X, y, g):  # the logistic fit of plans 6 to 11: groups of equal weight, null flags, ridge 1e-3, Newton
    X = X.astype(np.float64); mu = np.nanmean(X, 0); sd = np.nanstd(X, 0); sd[~(sd > 0)] = 1; mu = np.where(np.isnan(mu), 0, mu)
    M = {'mu': mu, 'sd': sd}; D = design(M, X); w = np.zeros(len(y))
    for k in np.unique(g):
        w[g == k] = 1 / (g == k).sum()
    p = D.shape[1]; th = np.zeros(p); R = np.full(p, 1e-3); R[0] = 0; e0 = np.full(p, 0.0); e0[0] = 1e-9; live = np.abs(D).sum(0) > 0
    for _ in range(40):
        z = 1 / (1 + np.exp(-np.clip(D @ th, -500, 500))); G = D.T @ ((y - z) * w) - R * th; H = (D * (z * (1 - z) * w)[:, None]).T @ D + np.diag(R + e0)
        s = np.clip(np.linalg.solve(H, G), -2, 2); th += s
        if np.abs(s).max() < 1e-7:
            break
    M['th'] = th; return M


def design(M, X):
    Z = (X - M['mu']) / M['sd']; nul = np.isnan(Z); return np.hstack([np.ones((len(Z), 1)), np.where(nul, 0, Z), nul.astype(float)])


def score(M, X):
    return np.concatenate([design(M, X[a:a + 200000].astype(np.float64)) @ M['th'] for a in range(0, len(X), 200000)])


def qt(v, p):
    v = np.sort(v); return v[min(len(v) - 1, int(p * len(v)))]


class Caller:
    def __init__(s, R, groups, key, run):
        s.R, s.cols, s.key, s.run = R, [c for g in groups for c in COL[g]], key, run; s.memo = {}
        s.cl = [r for r in R if r.set == 'n' and r.kind is None]; s.nz = [r for r in R if r.set == 'n' and r.part == 0]
        s.mc = [r for r in R if r.set == 'm' and r.kind is None]; s.mz = [r for r in R if r.set == 'm' and r.part == 0]

    def fitx(s, out, row):  # one fit without the folds in `out`; the net row is the same for its training and its held-out records
        Xs, y, g = [], [], []
        for grp, rs in (('m', s.mc + s.mz), ('c', s.cl), ('z', s.nz)):
            for r in rs:
                if r.fold in out:
                    continue
                k = np.arange(r.n); X = r.X(s.cols, s.key, row)
                if grp == 'm':
                    a = r.pvc; b = r.false1 & (k % 10 == s.run); Xs += [X[a], X[b]]; y += [np.ones(a.sum()), np.zeros(b.sum())]; g += [np.zeros(a.sum()), np.ones(b.sum())]
                else:
                    b = r.falseq & (k % 20 == s.run); Xs.append(X[b]); y.append(np.zeros(b.sum())); g.append(np.full(b.sum(), 2 if grp == 'c' else 3))
        return fit(np.vstack(Xs), np.concatenate(y), np.concatenate(g))

    def thresh(s, sc, folds):  # sc(record) -> score; the lowest value that keeps the rates of section 5
        th = -np.inf
        for rs, rate in [(s.cl, PRC)] + [([r for r in s.nz if r.kind == K], PRN) for K in K3]:
            rs = [r for r in rs if r.fold in folds]; v = np.sort(np.concatenate([sc(r)[r.falseq] for r in rs]))[::-1]; m = int(rate * sum(r.hours for r in rs)); th = max(th, v[m] if m < len(v) else -np.inf)
        return th

    def tell(s, sc, th, folds):  # the "cannot tell" limit on held-out records
        c = np.concatenate([r.unexplained(sc(r) > th)[r.live] for r in s.cl if r.fold in folds]); p = np.concatenate([r.unexplained(sc(r) > th)[r.pvc] for r in s.mc if r.fold in folds])
        return max(qt(c, .98), qt(p, .95))

    def train(s, lim=True):
        s.M, s.th, s.lim = {}, {}, {}
        inner = {}  # fold pair -> model; the pair (f, i) serves outer fold f with held-out i and outer fold i with held-out f
        for a, b in PAIRS:
            inner[a, b] = s.fitx((a, b), pix(a, b))
        for f in range(5):
            mem = {}

            def sc(r, f=f, mem=mem):
                if r.tag not in mem:
                    p = (min(f, r.fold), max(f, r.fold)); mem[r.tag] = score(inner[p], r.X(s.cols, s.key, pix(*p)))
                return mem[r.tag]
            tr = [i for i in range(5) if i != f]; s.th[f] = s.thresh(sc, tr); s.lim[f] = s.tell(sc, s.th[f], tr) if lim else None; s.M[f] = s.fitx((f,), 10 + f)
        if lim:
            s.M['all'] = s.fitx((), 15); s.th['all'] = s.thresh(s.held, range(5)); s.lim['all'] = s.tell(s.held, s.th['all'], range(5))
        return s

    def held(s, r):
        if r.tag not in s.memo:
            s.memo[r.tag] = score(s.M[r.fold], r.X(s.cols, s.key, 10 + r.fold))
        return s.memo[r.tag]

    def out(s, r, mode):  # (call, refused)
        if mode == 'held':
            c = s.held(r) > s.th[r.fold]; L = s.lim[r.fold]
        else:
            c = score(s.M['all'], r.X(s.cols, s.key, 15)) > s.th['all']; L = s.lim['all']
        return c, (r.unexplained(c) > L if L is not None else np.zeros(r.n, bool))


class Old:
    def out(s, r, mode):
        a = np.fromfile(f'p12/old/{r.tag}.f32', np.float32).reshape(4, r.n); k = 0 if mode == 'held' else 1; return a[2 + k] > 0, a[k] > 0


def near(P, t):  # the nearest detector beat
    j = np.clip(np.searchsorted(P, t), 1, len(P) - 1); return np.where(np.abs(P[j] - t) < np.abs(P[j - 1] - t), j, j - 1)


def figures(C, R, mode, part=1):
    o = {}; z = dict(n=0, r=0, f0=0, f1=0, h=0.0)
    for K in (None,) + K3:
        q = dict(z); a = dict(pv=0, hit=0, f=0, ft=0, told=0, tt=0.0, h=0.0, u0=0, u1=0, s0=0, s1=0, pr=0)
        for r in R:
            if r.kind != K or (K and r.part != part):
                continue
            c, x = C.out(r, mode)
            if r.set == 'n':
                q['n'] += r.live.sum(); q['r'] += (x & r.live).sum(); q['f0'] += (c & r.falseq).sum(); q['f1'] += (c & r.falseq & ~x).sum(); q['h'] += r.hours
            else:
                a['pv'] += r.m['totV']; a['hit'] += r.pvc.sum(); a['pr'] += (r.pvc & x).sum(); a['f'] += (r.pvc & c).sum(); a['ft'] += (r.pvc & c & ~x).sum(); a['h'] += r.hours
                mp = np.array(r.m['missP'], np.int64); a['told'] += (r.pvc & ~x).sum() + ((~x[near(r.P, mp)]).sum() if len(mp) else 0)
                t = np.concatenate([np.arange(int(np.ceil(u / FS)) * FS, v, FS) for u, v in r.m['spans']]).astype(np.int64)
                a['tt'] += r.hours * (~x[near(r.P, t)]).mean()
                for u, w in (('u', r.false1), ('s', r.false2)):
                    a[u + '0'] += (c & w).sum(); a[u + '1'] += (c & w & ~x).sum()
        k = K or 'clean'; rd = 1 - q['r'] / q['n']; dv = lambda x, y: float(x / y) if y else None
        o[k] = {'quietRefused': float(q['r'] / q['n']), 'fphBefore': q['f0'] / q['h'], 'fphReadable': dv(q['f1'] / q['h'], rd if K else 1), 'pvc': int(a['pv']), 'pvcRefused': a['pr'] / a['hit'],
                'found': a['f'] / a['pv'], 'foundAfter': a['ft'] / a['pv'], 'toldPVC': int(a['told']), 'toldShare': a['told'] / a['pv'], 'foundTold': dv(a['ft'], a['told']), 'toldTime': a['tt'] / a['h'],
                **{f'arr{nm}{t}': v for nm, u in (('', 'u'), ('Strict', 's')) for t, v in (('FphBefore', a[u + '0'] / a['h']), ('FphTold', dv(a[u + '1'], a['tt'])), ('PrecBefore', dv(a['f'], a['f'] + a[u + '0'])), ('PrecTold', dv(a['ft'], a['ft'] + a[u + '1'])))}}
        o[k] = {a_: (float(b_) if isinstance(b_, np.floating) else b_) for a_, b_ in o[k].items()}
    c = o['clean']; o['seven'] = [c['quietRefused'], c['pvcRefused'], c['foundAfter'], c['fphReadable']] + [o[K]['fphReadable'] for K in K3]
    lim = [o['seven'][0] <= .02, o['seven'][1] <= .05, o['seven'][2] >= .8, o['seven'][3] <= 1.5] + [v is not None and v <= 5 for v in o['seven'][4:]]
    o['pass'] = [bool(v) for v in lim]; o['noise'] = {K: {'foundTold': 'not enough PVCs' if o[K]['toldPVC'] < 100 else bool(o[K]['foundTold'] >= .8), 'toldShare': None if K == 'em' else bool(o[K]['toldShare'] >= .5)} for K in K3}
    return o


rnd = lambda x: json.loads(json.dumps(x), parse_float=lambda v: round(float(v), 4))
if __name__ == '__main__':
    what = sys.argv[1]; ck = what == 'final'
    TAGS = [t for t, m in META.items() if ck or m['part'] != 1]; R = [Rec(t) for t in TAGS]; say('records', len(R), 'beats', sum(r.n for r in R))
    if what == 'ideas':
        res = {}; ARMS = {'merged': 'SARHN', **{f'only {g}': g for g in 'SARHN'}, **{f'without {g}': 'SARHN'.replace(g, '') for g in 'SARHN'}, 'U for N': 'SARHU'}
        for run in range(3):
            key = f'P8{run}'
            for r in R: r.net = {}; r.loadnet(key)
            for nm, gr in ARMS.items():
                C = Caller(R, gr, key, run).train(lim=False); f = {}; tot = [0, 0]
                for K in (None,) + K3:
                    a = [0, 0]
                    for r in C.mc + C.mz:
                        if r.kind == K: a[0] += int((C.held(r)[r.pvc] > C.th[r.fold]).sum()); a[1] += r.m['totV']
                    f[K or 'clean'] = a[0] / a[1]; tot[0] += a[0]; tot[1] += a[1]
                for K in (None,) + K3:
                    q = [r for r in C.cl + C.nz if r.kind == K]; f['fph ' + (K or 'clean')] = float(sum((C.held(r)[r.falseq] > C.th[r.fold]).sum() for r in q) / sum(r.hours for r in q))
                f['found'] = tot[0] / tot[1]; res.setdefault(nm, []).append(f); say(run, nm, json.dumps(rnd(f)))
        base = res['merged']; V = {}
        for nm, v in res.items():
            d = [b['found'] - x['found'] for b, x in zip(base, v)]; V[nm] = {'found': [x['found'] for x in v], 'loss': d, 'meanLoss': float(np.mean(d)), 'earns': bool(np.mean(d) >= .01 and min(d) > 0) if nm.startswith('without') or nm == 'U for N' else None}
            print(nm, json.dumps(rnd(V[nm])))
        json.dump({'runs': res, 'verdict': V}, open('p12/ideas12.json', 'w'), indent=1)
    else:
        res = {}; SETS = sys.argv[2:] or ['P8', 'F2', 'F2M']
        def rec(nm, C):
            for mode in ('held', 'all'):
                res.setdefault(nm, {}).setdefault(mode, []).append(figures(C, R, mode)); f = res[nm][mode][-1]
                say(nm, mode, 'seven', rnd(f['seven']), sum(f['pass']), 'found/told/foundTold', [rnd([f[K]['found'], f[K]['toldShare'], f[K]['foundTold']]) for K in K3])
        rec('old line F2B x R2', Old())
        for run in range(3):
            for r in R: r.net = {}
            C = Caller(R, 'SARH', None, run).train(); rec('geometry', C)
            for st in SETS:
                key = f'{st}{run}'
                for r in R: r.net = {}; r.loadnet(key)
                for nm, gr in ((f'merged {st}', 'SARHN'), (f'nets {st}', 'N')):
                    C = Caller(R, gr, key, run).train(); rec(nm, C)
                    if nm == 'merged P8': res.setdefault('fit', []).append({'cols': C.cols, **{k: C.M['all'][k].tolist() for k in ('mu', 'sd', 'th')}, 'thr': float(C.th['all']), 'lim': float(C.lim['all'])})
                    json.dump(res, open('p12/final12.json', 'w'), indent=1)
    say('DONE')
