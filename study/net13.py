# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 13 (PLAN13.md, stamped be21dda): the nets that plan 13 adds. The code above the last block is net12.py, unchanged.
# usage: net13.py RUN    (P8 rows and loss, w = 1, torch seed RUN)
#  1. both heads of the plan 12 nets P8<RUN>:  p13/net/P8<RUN>/<tag>.f32, 32 rows (r pairs 10, v pairs 10, r outer 5 + all, v outer 5 + all)
#  2. arm C, ten nets that leave out three folds: p13/net3/P8<RUN>/<tag>.f32, 20 rows (r 10, v 10), on the tags without check noise
import json, os, subprocess, sys, time
import numpy as np, torch, torch.nn as nn
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from net6signal import signal
from hb6 import Beat

os.chdir(os.environ['KLOPYTAT_WORK'])
dev = torch.device('cuda')
if 'TEPNA_GPU_MEM_FRACTION' in os.environ:
    torch.cuda.set_per_process_memory_fraction(float(os.environ['TEPNA_GPU_MEM_FRACTION']))
FS, SEG, NFFT, HOP, NMEL, EPOCHS, BS = 200, 1600, 256, 128, 48, 6, 512
T0 = time.time()
man = json.load(open('n6/b/manifest.json'))


def kernel_check():
    out = subprocess.run(['journalctl', '-k', '--since', f'@{int(T0)}', '-o', 'short-iso'], capture_output=True, text=True).stdout
    bad = [l for l in out.splitlines() if 'amdgpu' in l and ('timeout' in l.lower() or 'reset' in l.lower())]
    if bad:
        print('STOP: amdgpu event in the kernel log:', bad[0][:200], flush=True); sys.exit(3)


def mel_fb():  # triangular filters on the HTK mel scale
    hz2m = lambda f: 2595 * np.log10(1 + f / 700); m2hz = lambda m: 700 * (10 ** (m / 2595) - 1)
    edges = m2hz(np.linspace(hz2m(0.5), hz2m(40.0), NMEL + 2)); fr = np.fft.rfftfreq(NFFT, 1 / FS); fb = np.zeros((NMEL, len(fr)), np.float32)
    for i in range(NMEL):
        lo, c, hi = edges[i:i + 3]
        fb[i] = np.clip(np.minimum((fr - lo) / (c - lo), (hi - fr) / (hi - c)), 0, None)
    return torch.from_numpy(fb).to(dev)


FB, WIN = mel_fb(), torch.hann_window(NFFT, device=dev)


def feats(seg):  # seg: (B, 1600) float32 tensor on the GPU -> (B, 48, 11)
    S = torch.stft(seg, NFFT, HOP, window=WIN, center=True, return_complex=True).abs() ** 2
    return torch.log10(torch.einsum('mf,bft->bmt', FB, S) + 1e-10)[:, :, 1:-1]


def prep(src, N, P):  # the signal at 200 Hz, edge-padded, and the beat positions on it
    y = resample_poly(signal(src, N), 20, 13).astype(np.float32)
    return np.pad(y, (SEG // 2, SEG // 2), mode='edge'), np.rint(np.asarray(P) * 20 / 13).astype(np.int64)


def feats_of(yp, p2, idx):
    out = []
    for i in range(0, len(idx), 8192):
        j = idx[i:i + 8192]; seg = np.lib.stride_tricks.sliding_window_view(yp, SEG)[p2[j]]
        out.append(feats(torch.from_numpy(np.ascontiguousarray(seg)).to(dev)).cpu())
    return torch.cat(out) if out else torch.zeros((0, NMEL, 11))


class Net(nn.Module):
    def __init__(s):
        super().__init__()
        s.bn = nn.BatchNorm1d(NMEL); s.gru = nn.GRU(NMEL, 64, num_layers=2, batch_first=True, bidirectional=True)
        s.h = nn.Sequential(nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 2))

    def forward(s, x):
        z, _ = s.gru(s.bn(x).transpose(1, 2))
        return s.h(z[:, z.shape[1] // 2])


SET, RUN = 'P8', int(sys.argv[1])
MIX = json.load(open('p12/n6/b/manifest.json')); ALL = [('n6/b/', z) for z in man] + [('p12/n6/b/', z) for z in MIX]


def beats(d, tag):
    b = json.load(open(f'{d}{tag}.json'))
    if d.startswith('p12'):
        b['src'] = dict(b['src'], rec='../p12/mit/' + b['src']['rec'])
    return b


def rows(units):
    X, G, FO = [], [], []
    for d, z in units:
        b = beats(d, z['tag']); g = np.array(b['g'], np.uint8); idx = np.nonzero(g)[0]
        if len(idx):
            yp, p2 = prep(b['src'], b['N'], b['P']); X.append(feats_of(yp, p2, idx)); G.append(g[idx]); FO.append(np.full(len(idx), b['fold']))
    return torch.cat(X), np.concatenate(G), np.concatenate(FO)


def train(mask, wv):
    torch.manual_seed(RUN)
    xs, gs = X[torch.from_numpy(mask)], G[mask]
    cnt = {k: max(1, int((gs == k).sum())) for k in (1, 2, 3, 4)}
    w = torch.tensor([len(gs) / 4 / cnt[int(k)] for k in gs], dtype=torch.float32)
    hw = torch.from_numpy(np.stack([np.ones(len(gs)), np.where(gs == 2, wv, 1.0)], 1).astype(np.float32))
    yt = torch.from_numpy(np.stack([gs == 1, gs == 2], 1).astype(np.float32))
    net = Net().to(dev); opt = torch.optim.Adam(net.parameters(), 1e-3)
    for ep in range(EPOCHS):
        net.train(); perm = torch.randperm(len(xs)); tot = 0.0
        for i in range(0, len(perm), BS):
            j = perm[i:i + BS]; xb, yb, wb, hb_ = xs[j].to(dev), yt[j].to(dev), w[j].to(dev), hw[j].to(dev)
            loss = ((nn.functional.binary_cross_entropy_with_logits(net(xb), yb, reduction='none') * hb_).sum(1) * wb).mean()
            opt.zero_grad(); loss.backward(); opt.step(); tot += float(loss) * len(j)
        print(f'  epoch {ep} loss {tot/len(perm):.4f} {time.time()-T0:.0f}s', flush=True); kernel_check()
    return net.eval()


PAIRS = [(a, b) for a in range(5) for b in range(a + 1, 5)]
NAMES = [(f'{a}-{b}', (a, b)) for a, b in PAIRS] + [(str(f), (f,)) for f in (0, 1, 2, 3, 4)] + [('-1', ())]


def score(nets, O, units, full):
    os.makedirs(O, exist_ok=True); hb = Beat(len(units), sum(os.path.exists(f"{O}/{z['tag']}.f32") for _, z in units))
    with torch.no_grad():
        for d, z in units:
            o = f"{O}/{z['tag']}.f32"
            if os.path.exists(o):
                continue
            b = beats(d, z['tag']); n = len(b['P']); idx = np.arange(n); yp, p2 = prep(b['src'], b['N'], b['P']); V = np.full((16, n), np.nan, np.float32); R = V.copy()
            for i in range(0, n, 16384):
                j = idx[i:i + 16384]; xb = feats_of(yp, p2, j).to(dev)
                for r, net in enumerate(nets):
                    q = net(xb).float().cpu().numpy(); R[r, j] = q[:, 0]; V[r, j] = q[:, 1]
            out = np.vstack([R[:10], V[:10], R[10:], V[10:]]) if full else V
            out.tofile(o + '.tmp'); os.replace(o + '.tmp', o); hb.unit(z['tag'], n); kernel_check()


def loadnet(p):
    net = Net().to(dev); net.load_state_dict(torch.load(p, map_location=dev)); return net.eval()


TRI = [(a, b, c) for a in range(5) for b in range(a + 1, 5) for c in range(b + 1, 5)]
score([loadnet(f'p12/netw/P8{RUN}/{nm}.pt') for nm, _ in NAMES], f'p13/net/P8{RUN}', ALL, True)
t = man[0]['tag']; n = man[0]['n']; a = np.fromfile(f'p13/net/P8{RUN}/{t}.f32', np.float32).reshape(32, n); b = np.fromfile(f'p12/net/P8{RUN}/{t}.f32', np.float32).reshape(16, n)
d = max(float(np.nanmax(np.abs(a[10:20] - b[:10]))), float(np.nanmax(np.abs(a[26:] - b[10:])))); print('v head, difference to plan 12', f'{d:.1e}', flush=True)
if not d < 1e-3: sys.exit(4)
X, G, FO = rows([('n6/b/', z) for z in man]); D = f'p13/netw3/P8{RUN}'; os.makedirs(D, exist_ok=True); nets = []
for q in TRI:
    wf = f'{D}/{q[0]}-{q[1]}-{q[2]}.pt'; m = ~np.isin(FO, q)
    if not os.path.exists(wf):
        print(RUN, 'net', q, 'rows', int(m.sum()), flush=True); net = train(m, 1); torch.save(net.state_dict(), wf + '.tmp'); os.replace(wf + '.tmp', wf)
    nets.append(loadnet(wf))
PART = lambda z: z['src'].get('part') if 'part' in z['src'] else (int(z['tag'].split('_')[1][-1]) if '_' in z['tag'] else 0)
FIT = [(d_, z) for d_, z in ALL if PART(z) != 1]; print('tags without check noise', len(FIT), flush=True)
O = f'p13/net3/P8{RUN}'; os.makedirs(O, exist_ok=True)
with torch.no_grad():
    for d_, z in FIT:
        o = f"{O}/{z['tag']}.f32"
        if os.path.exists(o):
            continue
        b = beats(d_, z['tag']); n = len(b['P']); yp, p2 = prep(b['src'], b['N'], b['P']); Q = np.full((20, n), np.nan, np.float32)
        for i in range(0, n, 16384):
            j = np.arange(i, min(n, i + 16384)); xb = feats_of(yp, p2, j).to(dev)
            for r, net in enumerate(nets):
                h = net(xb).float().cpu().numpy(); Q[r, j] = h[:, 0]; Q[10 + r, j] = h[:, 1]
        Q.tofile(o + '.tmp'); os.replace(o + '.tmp', o); kernel_check()
print('done', f'{time.time()-T0:.0f}s', flush=True)
