# Klopytat plan 15, frozen: the signals of the blind sets to 130 Hz int16 microvolts (PLAN15.md, section 6). It reads headers and signals, and no label.
# usage: convert.py incart|svdb SIGNAL_DIR OUT_DIR
import glob, math, os, re, sys
import numpy as np
from scipy.signal import resample_poly
RULE = {'incart': dict(n=75, fs=257, lead='II'), 'svdb': dict(n=78, fs=128, lead=None)}


def read(path, lead):  # one channel in microvolts, and the rate
    L = [l for l in open(path + '.hea').read().splitlines() if l.strip() and l[0] != '#']; h = L[0].split(); ns = int(h[1]); fs = float(h[2].split('/')[0]); S = [l.split() for l in L[1:1 + ns]]
    if len({s[0] for s in S}) != 1: sys.exit('STOP: more than one signal file in a record')
    if lead is None: ch = 0
    else:
        c = [i for i, s in enumerate(S) if len(s) > 8 and ' '.join(s[8:]) == lead]
        if len(c) != 1: sys.exit('STOP: a record has no single lead ' + lead)
        ch = c[0]
    s = S[ch]; m = re.match(r'[\d.]+', s[2]); g = float(m.group()) if m else 0.; g = g or 200.; b = re.search(r'\((-?\d+)\)', s[2]); z = float(b.group(1)) if b else (float(s[4]) if len(s) > 4 else 0.); f = os.path.join(os.path.dirname(path), s[0])
    if s[1] == '212':
        q = np.fromfile(f, np.uint8); q = q[:len(q) // 3 * 3].reshape(-1, 3).astype(np.int16); x = np.empty(len(q) * 2, np.int16); x[0::2] = q[:, 0] | ((q[:, 1] & 15) << 8); x[1::2] = q[:, 2] | ((q[:, 1] >> 4) << 8); x[x > 2047] -= 4096
    elif s[1] == '16': x = np.fromfile(f, '<i2')
    else: sys.exit('STOP: signal format ' + s[1])
    x = x[:len(x) // ns * ns].reshape(-1, ns)[:, ch]; return (x.astype(np.float32) - z) / g * 1000, fs


if __name__ == '__main__':
    st, src, out = sys.argv[1:4]; k = RULE[st]; T = sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{src}/*.hea')); os.makedirs(out, exist_ok=True)
    if len(T) != k['n']: sys.exit(f"STOP: {len(T)} records, not {k['n']}")
    for t in T:
        x, fs = read(f'{src}/{t}', k['lead'])
        if fs != k['fs']: sys.exit(f"STOP: a header gives {fs} Hz, not {k['fs']}")
        d = math.gcd(130, k['fs']); y = resample_poly(x, 130 // d, k['fs'] // d); np.clip(np.rint(y), -32768, 32767).astype(np.int16).tofile(f'{out}/{t}.i16')
    print('converted', len(T))
