# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 12 section 3: the geometry measures (written from PLAN12.md; no code of the probe was read).
# p12/geo/<tag>.f32: 12 rows x n float32, NaN = null. p12/geo/<tag>.nb.npy: the normal beats (samples at 130 Hz).
#  0 gap  1 since (S)   2 cAt  3 cSeat (A)   4 ray3  5 rayN (R)   6 cos  7 lgain  8 lres  9 disc  10 loop (H)   11 local RR (samples)
# usage: geo12.py <worker> <workers>
import json, os, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.environ['KLOPYTAT_WORK'])
from net6signal import signal
from hb6 import Beat
FS = 130; ms = lambda t: int(round(t * FS / 1000))
SN = butter(2, [8, 40], btype='band', fs=FS, output='sos'); SW = butter(2, [0.5, 40], btype='band', fs=FS, output='sos')
W, NEAR, SEAT, MIN_D = ms(60), ms(80), ms(100), ms(200)
RA, RB = ms(150), ms(250); HA, HB = ms(200), ms(400); LAG = 5; CLIP = 4.0
Q = np.quantile


def cut(z, P, a, b):  # z[P-a .. P+b], edge padded
    pad = np.pad(z, (a, b), mode='edge')
    return np.lib.stride_tricks.sliding_window_view(pad, a + b + 1)[P]


def unit(s):
    s = s - s.mean(1, keepdims=True); n = np.linalg.norm(s, axis=1); ok = n > 1e-6
    return s / np.where(ok, n, 1)[:, None], n, ok


def normals(z, P):  # normal beats and the correlation trace
    s = cut(z, P, W, W); m = np.median(s, 0); u, _, ok = unit(s); mu = unit(m[None])[0][0]; good = ok & (u @ mu >= 0.85)
    if not good.any():
        return np.zeros(0, np.int64), np.full(len(z), np.nan)
    t = np.median(s[good], 0); t = t - t.mean(); tn = np.linalg.norm(t)
    if tn <= 1e-6:
        return np.zeros(0, np.int64), np.full(len(z), np.nan)
    p = np.pad(z, (W, W), mode='edge'); L = 2 * W + 1
    dot = np.convolve(p, t[::-1], mode='valid'); c1 = np.cumsum(np.insert(p, 0, 0.0)); c2 = np.cumsum(np.insert(p * p, 0, 0.0))
    var = np.maximum((c2[L:] - c2[:-L]) - (c1[L:] - c1[:-L]) ** 2 / L, 0); nrm = np.sqrt(var)
    r = np.where(nrm > 1e-3, dot / np.maximum(nrm, 1e-3) / tn, 0.0); g = dot / tn ** 2
    k, _ = find_peaks(r, height=0.7); k = k[(g[k] >= 0.5) & (g[k] <= 2.0)]
    keep = np.ones(len(k), bool)  # 200 ms apart, the higher correlation first
    for i in np.argsort(-r[k], kind='stable'):
        if not keep[i]:
            continue
        for d in (-1, 1):
            j = i + d
            while 0 <= j < len(k) and abs(k[j] - k[i]) < MIN_D:
                keep[j] = False if j != i else keep[j]; j += d
    return k[keep].astype(np.int64), r


def local_rr(B, P):  # median of the intervals of 0.3-2 s between normal beats, both within 15 s of the candidate
    out = np.full(len(P), np.nan)
    if len(B) < 2:
        return out
    d = np.diff(B).astype(float); good = (d >= 0.3 * FS) & (d <= 2 * FS)
    a = np.searchsorted(B, P - 15 * FS, 'left'); b = np.searchsorted(B, P + 15 * FS, 'right') - 1  # intervals a..b-1
    for i in range(len(P)):
        if b[i] > a[i]:
            v = d[a[i]:b[i]][good[a[i]:b[i]]]
            if len(v):
                out[i] = np.median(v)
    return out


def winmax(r, c, h):  # largest r within h samples of the centre c
    ok = (c >= 0) & (c < len(r)); o = np.full(len(c), np.nan); s = cut(r, c[ok], h, h); o[ok] = s.max(1); return o


def rays(z, P, odd):
    n = len(P); a3 = np.full(n, np.nan); cn = np.full(n, np.nan); I = np.flatnonzero(odd)
    if len(I) == 0:
        return a3, cn
    u, _, ok = unit(cut(z, P[I], RA, RB)); I, u = I[ok], u[ok].astype(np.float32); Pi = P[I]; H = 300 * FS
    for s in range(0, len(I), 512):
        e = min(len(I), s + 512); lo = np.searchsorted(Pi, Pi[s] - H); hi = np.searchsorted(Pi, Pi[e - 1] + H, 'right')
        C = u[s:e] @ u[lo:hi].T; C[np.abs(Pi[s:e, None] - Pi[None, lo:hi]) > H] = -9; C[np.arange(e - s), np.arange(s, e) - lo] = -9
        cn[I[s:e]] = np.log1p((C >= 0.9).sum(1))
        if C.shape[1] >= 3:
            T = -np.partition(-C, 2, axis=1)[:, :3]
        else:
            T = C
        m = T > -5; k = m.sum(1); a3[I[s:e]] = np.where(k > 0, np.where(m, T, 0).sum(1) / np.maximum(k, 1), np.nan)
    return a3, cn


def share(x):
    d = np.abs(x).sum(1); return np.where(d > 0, x.sum(1) / np.where(d > 0, d, 1), np.nan)


def measure(y, P):
    n = len(P); X = np.full((12, n), np.nan); y = y.astype(np.float64); zn = sosfiltfilt(SN, y); zw = sosfiltfilt(SW, y)
    B, r = normals(zn, P)
    if len(B) == 0:
        return X, B
    rr = local_rr(B, P); X[11] = rr
    lo = np.searchsorted(B, P - NEAR, 'left') - 1; hi = np.searchsorted(B, P + NEAR, 'right')  # last before, first after, outside 80 ms
    has = hi - lo > 1; pb = np.where(lo >= 0, B[np.maximum(lo, 0)], np.nan); nb = np.where(hi < len(B), B[np.minimum(hi, len(B) - 1)], np.nan)
    X[0] = np.minimum((nb - pb) / rr, CLIP); X[1] = np.minimum((P - pb) / rr, CLIP)
    X[2] = winmax(r, P, NEAR); s = pb + rr; ok = ~np.isnan(s); X[3, ok] = winmax(r, np.rint(s[ok]).astype(np.int64), SEAT)
    X[4], X[5] = rays(zw, P, ~has)
    t = np.median(cut(zw, B, HA, HB), 0); t = t - t.mean(); tn = np.linalg.norm(t)
    for a in range(0, n, 100000):
        s = cut(zw, P[a:a + 100000], HA, HB); q = slice(a, a + len(s)); u, nn, ok = unit(s)
        if tn > 1e-6:
            c = np.where(ok, u @ t / tn, np.nan); X[6, q] = c; X[7, q] = np.where(ok, np.log(np.maximum(nn, 1e-6) / tn), np.nan); X[8, q] = np.log(np.maximum(1 - c * c, 1e-4))
        b = s - np.median(s[:, HA - ms(200):HA - ms(80) + 1], 1)[:, None]
        X[9, q] = -share(b[:, HA - W:HA + W + 1]) * share(b[:, HA + ms(100):HA + ms(400) + 1])
        x0, x1 = s[:, :-LAG], s[:, LAG:]; ar = 0.5 * (x0[:, :-1] * x1[:, 1:] - x0[:, 1:] * x1[:, :-1]).sum(1); pp = s.max(1) - s.min(1)
        X[10, q] = np.where(pp > 0, ar / np.where(pp > 0, pp, 1) ** 2, np.nan)
    return X, B


if __name__ == '__main__':
    w, nw = int(sys.argv[1]), int(sys.argv[2]); os.makedirs('p12/geo', exist_ok=True)
    U = [('n6/b/', m, '') for m in json.load(open('n6/b/manifest.json'))] + [('p12/n6/b/', m, '../p12/mit/') for m in json.load(open('p12/n6/b/manifest.json'))]
    U = U[w::nw]; hb = Beat(len(U), sum(os.path.exists(f"p12/geo/{m['tag']}.f32") for _, m, _ in U))
    for d, m, pre in U:
        o = f"p12/geo/{m['tag']}.f32"
        if os.path.exists(o):
            continue
        b = json.load(open(f"{d}{m['tag']}.json")); src = dict(b['src'])
        if pre:
            src['rec'] = pre + src['rec']
        X, B = measure(signal(src, b['N']), np.array(b['P'], np.int64)); np.save(f"p12/geo/{m['tag']}.nb.npy", B)
        X.astype(np.float32).tofile(o + '.tmp'); os.replace(o + '.tmp', o); hb.unit(m['tag'], len(b['P']))
    print('DONE', w, flush=True)
