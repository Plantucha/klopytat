# Klopytat plan 15, frozen: the figures and the verdict of one blind set (PLAN15.md, sections 6 and 7). It opens the labels.
# usage: score.py incart|svdb CALL_DIR LABEL_DIR OUT.json     pooled figures only
import glob, json, os, sys
import numpy as np
FS, TOL, GAP = 130, 19.5, 1300
CODE = {1: 'N', 2: 'N', 3: 'N', 25: 'N', 34: 'N', 11: 'N', 35: 'N', 8: 'S', 4: 'S', 7: 'S', 9: 'S', 5: 'V', 41: 'V', 6: 'F', 10: 'E', 12: 'P', 38: 'P', 13: 'Q', 30: 'Q', 31: 'Q'}
FIRST = [1, 3, 6, 8, 9, 12, 15, 16, 18, 20, 23, 25, 27, 29, 33, 35, 38, 40, 42, 44, 47, 49, 51, 54, 57, 59, 62, 65, 68, 70, 72, 74]  # plan 1, section 8: the first INCART record of each person
PERSON = {k: sum(k >= a for a in FIRST) for k in range(1, 76)}


def ann(path, fs):  # the beat labels of a WFDB file: [position at 130 Hz, type]
    w = np.fromfile(path, '<u2'); i = t = 0; A = []
    while i < len(w):
        c = int(w[i]) >> 10; d = int(w[i]) & 1023; i += 1
        if c == 0 and d == 0: break
        if c == 59:
            v = (int(w[i]) << 16) | int(w[i + 1]); t += v - (1 << 32) if v >> 31 else v; i += 2; continue
        if c == 63: i += (d + 1) // 2; continue
        if c in (60, 61, 62): continue
        t += d
        if c in CODE: A.append([round(t / fs * FS, 2), CODE[c]])
    return A


def spans(A):
    if not A: return []
    o = []; s = p = A[0][0]
    for a, _ in A:
        if a - p > GAP: o.append([s, p]); s = a
        p = a
    return o + [[s, p]]


def label(P, A, N):  # the type of each beat: N V S F, 1 dead time, 0 none; the PVC count; the labelled hours
    n = len(P); T = np.zeros(n, np.uint8); tot = sum(c == 'V' for _, c in A); j = 0
    if n:
        for a, c in A:
            if c not in 'NVSF': continue
            while j < n - 1 and abs(P[j + 1] - a) <= abs(P[j] - a): j += 1
            if abs(P[j] - a) <= TOL and not T[j]: T[j] = ord(c)
    S = spans(A); live = np.zeros(n, bool)
    for s, e in S: live |= (P >= s - TOL) & (P <= e + TOL)
    if (T[~live] > 0).any(): sys.exit('STOP: a label in dead time')
    L = T.copy(); L[~live] = 1; other = np.array([a for a, _ in A])
    for k in np.nonzero(L == 0)[0]:  # 2: a label that another beat took, or a label of another type
        if len(other) and np.abs(other - P[k]).min() <= TOL: L[k] = 2
    return L, tot, sum(max(0, min(e, N) - s) for s, e in S) / FS / 3600


def counts(L, tot, h, call, ref):  # found, false, false on S beats, strict false, refused PVCs, detected PVCs, PVCs, hours
    c = call & ~ref; v = L == 86; ns = (L == 78) | (L == 83)
    return np.array([(c & v).sum(), (c & ns).sum(), (c & (L == 83)).sum(), (c & (ns | (L == 0))).sum(), (ref & v).sum(), v.sum(), tot, h, (ref & (ns | v)).sum(), (ns | v).sum()], float)


def figures(C):
    f, p, s, q, r, d, t, h, x, m = C; dv = lambda a, b: float(a / b) if b else None
    return {'found': dv(f, t), 'precision': dv(f, f + p), 'refusedPVC': dv(r, d), 'falsePerHour': dv(p, h), 'falseOnSupraShare': dv(s, p), 'precisionStrict': dv(f, f + q), 'refusedBeats': dv(x, m), 'pvc': int(t), 'pvcDetected': int(d), 'hours': float(h)}


def verdict(F):
    v = {'found': F['found'] is not None and F['found'] >= .80, 'precision': F['precision'] is not None and F['precision'] >= .80, 'refusedPVC': F['refusedPVC'] is not None and F['refusedPVC'] <= .05}
    return v, all(v.values())


def interval(C, g):  # 1,000 draws of persons, seed 1
    u = np.unique(g); X = np.stack([C[g == k].sum(0) for k in u]); rng = np.random.RandomState(1); o = {'found': [], 'precision': []}
    for _ in range(1000):
        z = figures(X[rng.randint(0, len(u), len(u))].sum(0))
        for k in o: o[k].append(np.nan if z[k] is None else z[k])
    return {k: [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))] for k, v in o.items()}


if __name__ == '__main__':
    st, cd, ld, out = sys.argv[1:5]; fs = {'incart': 257, 'svdb': 128}[st]; T = sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{cd}/*.npz')); o = {'set': st, 'records': len(T), 'runs': {}}
    if os.path.exists(out): sys.exit('STOP: this set had its read')
    if len(T) != {'incart': 75, 'svdb': 78}[st]: sys.exit('STOP: the calls do not cover the set')
    g = np.array([PERSON[int(t[1:])] if st == 'incart' else i for i, t in enumerate(T)]); Z = {t: np.load(f'{cd}/{t}.npz') for t in T}; LB = {t: label(Z[t]['P'], ann(f'{ld}/{t}.atr', fs), int(Z[t]['N'])) for t in T}
    o['noBeat'] = sum(len(Z[t]['P']) == 0 for t in T); o['noLabel'] = sum(LB[t][2] == 0 for t in T)
    for r in (3, 4, 5):
        C = np.stack([counts(*LB[t], Z[t][f'{r}/call'], Z[t][f'{r}/refused']) for t in T]); F = figures(C.sum(0)); F['interval'] = interval(C, g); F['limits'], F['pass'] = verdict(F); o['runs'][r] = F
    o['verdict'] = 'PASS' if all(o['runs'][r]['pass'] for r in o['runs']) else 'FAIL'; json.dump(o, open(out, 'w'), indent=1); print(json.dumps(o, indent=1))
