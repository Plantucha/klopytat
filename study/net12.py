# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 12 section 4 (PLAN12.md, stamped 964b31c): three net sets by three runs, design of net7.py, 16 nets each.
#  P8 the plan 8 rows, w = 1;  F2 the same rows, w = 2;  F2M as F2 plus the real PVCs and every 20th normal beat of the fit-half mixed records.
# Each net of run r starts from torch.manual_seed(r). usage: net12.py train SET RUN | net12.py old
# Output p12/net/<SET><RUN>/<tag>.f32: 16 rows of the v head (pairs 0..9, outer 0..4, all) for the 107 tags of n6/b and the 264 mixed tags.
# `old`: the frozen plan 8 nets (n6/net8 layout, 32 rows) and the frozen F2 w2 nets, on the mixed tags only: p12/n6/net8, p12/n6/net11f2/w2.
# GPU terms ([number removed]): under gpu-run.sh with TEPNA_GPU_MEM_GB=8; the kernel log is read after each epoch; the first amdgpu timeout or reset stops the job.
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


MODE = sys.argv[1]; SET = sys.argv[2] if MODE == 'train' else None; RUN = int(sys.argv[3]) if MODE == 'train' else None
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


if MODE == 'old':
    p8 = [f'n6/netw7in/{a}-{b}.pt' for a, b in PAIRS] + [f'n6/netw7/{f}.pt' for f in (0, 1, 2, 3, 4, -1)]; f2 = [f'n6/netw11f2/w2/{nm}.pt' for nm, _ in NAMES]
    for W, src, O in ((p8, 'n6/net8', 'p12/n6/net8'), (f2, 'n6/net11f2/w2', 'p12/n6/net11f2/w2')):
        nets = [loadnet(w) for w in W]; os.makedirs('p12/chk', exist_ok=True)
        t = man[0]['tag']; f = f'p12/chk/{t}.f32'  # one known tag first: the loaded nets must give the old output
        if os.path.exists(f): os.remove(f)
        score(nets, 'p12/chk', [('n6/b/', man[0])], True); a, b = np.fromfile(f, np.float32), np.fromfile(f'{src}/{t}.f32', np.float32); os.remove(f)
        d = float(np.nanmax(np.abs(a - b))); print(O, 'difference to the old output on a known tag', f'{d:.1e}', flush=True)
        if not d < 1e-3: sys.exit(4)
        score(nets, O, [('p12/n6/b/', z) for z in MIX], True)
else:
    wv = {'P8': 1, 'F2': 2, 'F2M': 2}[SET]
    U = [('n6/b/', z) for z in man] + ([('p12/n6/b/', z) for z in MIX] if SET == 'F2M' else [])
    X, G, FO = rows(U); print('rows', len(X), {int(k): int((G == k).sum()) for k in (1, 2, 3, 4)}, f'{time.time()-T0:.0f}s', flush=True); kernel_check()
    D = f'p12/netw/{SET}{RUN}'; os.makedirs(D, exist_ok=True); nets = []
    for name, out_ in NAMES:
        wf = f'{D}/{name}.pt'; m = ~np.isin(FO, out_)
        if not os.path.exists(wf):
            print(SET, RUN, 'net', name, 'rows', int(m.sum()), flush=True); net = train(m, wv); torch.save(net.state_dict(), wf + '.tmp'); os.replace(wf + '.tmp', wf)
        nets.append(loadnet(wf))
    score(nets, f'p12/net/{SET}{RUN}', ALL, False)
print('done', f'{time.time()-T0:.0f}s', flush=True)
