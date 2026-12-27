# Klopytat plan 15, frozen caller (PLAN15.md, section 4): from the 130 Hz signal and the beats to the PVC calls.
# usage: caller.py DIR TAG ...     reads DIR/<tag>.i16 (int16 microvolt, 130 Hz) and DIR/<tag>.json (beats.mjs), writes DIR/<tag>.npz
# For each run r the output holds:  <r>/score (above 0 is a PVC call), <r>/call, <r>/refused, <r>/fold (the five fold callers, before their thresholds)
# The geometry code is geo13.py in the mode `rec`, the nets are net13.py, and the merge is merge15.py. It runs on the CPU.
import os; os.environ.setdefault('OMP_NUM_THREADS','6'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,json,numpy as np,torch,torch.nn as nn
from scipy.signal import butter,sosfiltfilt,fftconvolve,resample_poly
HERE=os.path.dirname(os.path.abspath(__file__)); RUNS=(3,4,5)
FS=130
HP=butter(3,[8,40],'band',fs=FS,output='sos'); LP=butter(2,[0.7,20],'band',fs=FS,output='sos')
A,B=10,14      # QRS window for the sharp band: -77..+108 ms
C1,C2=16,46    # wide window: -123..+354 ms
CH=300*FS
def ncc(h,t):  # cosine and gain of template t at each start position
    n=len(t); t0=t-t.mean(); e=np.sqrt((t0**2).sum())+1e-9
    c=fftconvolve(h,t0[::-1],'valid'); cs=np.cumsum(np.r_[0,h]); c2=np.cumsum(np.r_[0,h*h])
    v=c2[n:]-c2[:-n]-(cs[n:]-cs[:-n])**2/n
    return c/(np.sqrt(np.maximum(v,1e-6))*e), c/e**2
def fires(m,g,thr=.7):
    o=[];i=np.where((m>thr)&(g>.4)&(g<2.5))[0]
    for j in i[np.argsort(-m[i])]:
        if not o or np.min(np.abs(np.array(o)-j))>32: o.append(j)
        if len(o)>1500: break
    return np.array(sorted(o),int)
def seg(x,p,a,b):
    p=np.clip(p,a,len(x)-b-1); return x[p[:,None]+np.arange(-a,b)]
def unit(y): return y/(np.linalg.norm(y,axis=1,keepdims=True)+1e-9)
def rectemp(h,l,P,N):  # the 3 rounds of the probe with one template: fires block by block, medians over the record
    pp=P[(P>=60)&(P<N-60)]; t=np.median(seg(h,pp,A,B),0)
    def allf(t):
        o=[]
        for s in range(0,N,CH):
            a,b=max(0,s-8*FS),min(N,s+CH+8*FS)
            if b-a<200: continue
            m,g=ncc(h[a:b],t); f=fires(m,g)+A+a; o.append(f[(f>=s)&(f<s+CH)])
        return np.concatenate(o).astype(int)
    for _ in range(3):
        f=allf(t)
        if len(f)<10: break
        t=np.median(seg(h,f,A,B),0)
    f=allf(t); return t,np.median(seg(l,f if len(f)>=10 else pp,C1,C2),0)
def geometry(x,P,N):  # 20 measures of each beat, and the positions of the normal beats
    h=sosfiltfilt(HP,x); l=sosfiltfilt(LP,x); n=len(P); F=np.full((n,20),np.nan,np.float32); NB=[]; RT=RW=None
    RT,RW=rectemp(h,l,P,N)
    for s in range(0,N,CH):
        a,b=max(0,s-8*FS),min(N,s+CH+8*FS); ip=np.where((P>=a+60)&(P<b-60))[0]; own=np.where((P>=s)&(P<s+CH)&(P>=a+60)&(P<b-60))[0]
        if len(ip)<20 or not len(own): continue
        hh,ll=h[a:b],l[a:b]; pp=P[ip]-a
        t=np.median(seg(hh,pp,A,B),0) if RT is None else RT
        for _ in range(3 if RT is None else 0):
            m,g=ncc(hh,t); f=fires(m,g)
            if len(f)<10: break
            t=np.median(seg(hh,f+A,A,B),0)
        m,g=ncc(hh,t); f=fires(m,g)+A
        if len(f)<10: continue
        m=np.r_[np.zeros(A),m,np.zeros(len(hh)-A-len(m))]; g=np.r_[np.zeros(A),g,np.zeros(len(hh)-A-len(g))]
        d=np.diff(f); NB.append(f[(f+a>=s)&(f+a<s+CH)]+a)
        W=np.median(seg(ll,f,C1,C2),0) if RW is None else RW; W=W-W.mean(); nW=np.linalg.norm(W)+1e-9
        Yf=seg(ll,f,C1,C2); Yf=Yf-Yf.mean(1,keepdims=True); rf=np.linalg.norm(Yf-W,axis=1)/nW
        q=P[own]-a; Y=seg(ll,q,C1,C2); Y=Y-Y.mean(1,keepdims=True); U=unit(Y)
        odd=(U@W/nW)<.9
        Go=U@U[odd].T if odd.any() else np.zeros((len(q),0)); io=q[odd]
        lag=5
        def levy(y): u,v=y[:,:-lag],y[:,lag:]; return .5*(u[:,:-1]*np.diff(v,axis=1)-v[:,:-1]*np.diff(u,axis=1)).sum(1)/((y**2).sum(1)+1e-9)
        lw=levy(W[None])[0]; LY=levy(Y)
        for z,k in enumerate(own):
            c=q[z]; w0=max(0,c-6); jm=w0+int(np.argmax(m[w0:c+7])); m0,g0=m[jm],g[jm]
            i=np.searchsorted(f,c); near=d[max(0,i-10):i+10]; near=near[(near>39)&(near<260)]
            rr=np.median(near) if len(near)>=4 else np.nan
            pf=f[f<c-8]; nf=f[f>c+8]
            pg=(c-pf[-1])/rr if len(pf) else np.nan; ng=(nf[0]-c)/rr if len(nf) else np.nan
            cnt=((f>c-4*rr)&(f<c+4*rr)).sum()/8 if rr==rr else np.nan
            # the empty seat: best normal QRS at the expected sinus time after the last normal beat
            seat=np.nan
            if rr==rr and len(pf):
                e=pf[-1]+rr; r1,r2=int(max(e-.15*rr,c+9)),int(e+.15*rr)+1
                if r2>r1 and r2<len(m): seat=m[r1:r2].max()
                elif r2<=r1: seat=m0
            y=Y[z]; cw=float(U[z]@W/nW); am=np.linalg.norm(y)/nW
            be=float(y@W)/nW**2; res=np.linalg.norm(y-be*W)/nW
            s=Go[z][np.abs(io-c)>9] if Go.shape[1] else np.zeros(0); s=np.sort(s)[::-1]
            qrs=y[8:26].sum(); tw=y[36:].sum(); dis=-qrs*tw/((np.abs(y).sum()/2)**2+1e-9)
            lr=np.median(rf[max(0,i-5):i+5]) if len(rf) else np.nan
            en=np.linalg.norm(hh[c-A:c+B]) / (np.linalg.norm(t)+1e-9)
            F[k]=[m0,g0,pg,ng,pg+ng,cnt,seat,cw,am,res,s[0] if len(s) else 0,s[1] if len(s)>1 else 0,s[4] if len(s)>4 else 0,dis,lr,en,LY[z],LY[z]-lw,rr/FS if rr==rr else np.nan,odd[z]]
    return F,(np.unique(np.concatenate(NB)) if NB else np.zeros(0,int))

NM='m0 g0 pg ng gap cnt seat cosW amp res r1 r2 r5 disc lr hfE levy dlevy rr odd'.split(); GN=[n for n in NM if n not in ('odd','rr')]; LOG={'g0','amp','res','lr','hfE'}
def table(F):  # the 18 geometry inputs of the merge
    o=[]
    for n in GN:
        v=F[:,NM.index(n)].astype(np.float32)
        if n in LOG: v=np.log(np.maximum(v,1e-3))
        if n in ('pg','ng','gap'): v=np.clip(v,0,4)
        o.append(v)
    return np.stack(o,1)

NS,SEG,NFFT,HOP,NMEL=200,1600,256,128,48
def mel_fb():
    hz2m=lambda f:2595*np.log10(1+f/700); m2hz=lambda m:700*(10**(m/2595)-1)
    edges=m2hz(np.linspace(hz2m(0.5),hz2m(40.0),NMEL+2)); fr=np.fft.rfftfreq(NFFT,1/NS); fb=np.zeros((NMEL,len(fr)),np.float32)
    for i in range(NMEL):
        lo,c,hi=edges[i:i+3]; fb[i]=np.clip(np.minimum((fr-lo)/(c-lo),(hi-fr)/(hi-c)),0,None)
    return torch.from_numpy(fb)
FB,WIN=mel_fb(),torch.hann_window(NFFT)
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.bn=nn.BatchNorm1d(NMEL); s.gru=nn.GRU(NMEL,64,num_layers=2,batch_first=True,bidirectional=True); s.h=nn.Sequential(nn.Linear(128,64),nn.ReLU(),nn.Linear(64,2))
    def forward(s,x):
        z,_=s.gru(s.bn(x).transpose(1,2)); return s.h(z[:,z.shape[1]//2])
PAIRS=[(a,b) for a in range(5) for b in range(a+1,5)]
def load(r):
    nets=[]
    for a,b in PAIRS:
        n=Net(); n.load_state_dict(torch.load(f'{HERE}/runs/{r}/nets/{a}-{b}.pt',map_location='cpu')); nets.append(n.eval())
    return nets,dict(np.load(f'{HERE}/runs/{r}/merges.npz'))
def spectra(x,P):
    yp=np.pad(resample_poly(x,20,13).astype(np.float32),(SEG//2,SEG//2),mode='edge'); p2=np.rint(np.asarray(P)*20/13).astype(np.int64); w=np.lib.stride_tricks.sliding_window_view(yp,SEG)
    for i in range(0,len(P),4096):
        s=torch.stft(torch.from_numpy(np.ascontiguousarray(w[p2[i:i+4096]])),NFFT,HOP,window=WIN,center=True,return_complex=True).abs()**2
        yield torch.log10(torch.einsum('mf,bft->bmt',FB,s)+1e-10)[:,:,1:-1]
def merge(M,f,X):  # one fold caller: clip the two logits, scale, clip at 6, null flags, a net of 32 and 32 units
    X=X.copy(); X[:,-2:]=np.clip(X[:,-2:],M[f'{f}/lo'],M[f'{f}/hi']); z=np.nan_to_num(np.concatenate([np.clip((X-M[f'{f}/mu'])/M[f'{f}/sd'],-6,6),np.isnan(X)],1).astype(np.float32))
    n=nn.Sequential(nn.Linear(z.shape[1],32),nn.GELU(),nn.Linear(32,32),nn.GELU(),nn.Linear(32,1)); n.load_state_dict({k[6:]:torch.from_numpy(v) for k,v in M.items() if k.startswith(f'{f}/net.')})
    return n(torch.from_numpy(z))[:,0].numpy()
def unexplained(P,B,rr,call,N):  # the share of the 10 s around each beat that no stretch explains (plan 12, section 6)
    n=len(P); a=np.maximum(P-5*FS,0).astype(float); b=np.minimum(P+5*FS,N).astype(float); out=np.ones(n)
    if len(B)<2: return out
    C=P[call]; held=np.searchsorted(C,B[1:]+10,'right')>np.searchsorted(C,B[:-1]-10,'left'); d=np.diff(B).astype(float)
    j=np.searchsorted(B,a,'right')-1; ex=np.zeros(n); ok=~np.isnan(rr); act=ok.copy(); k=j
    while act.any():
        v=act&(k>=0)&(k<len(d)); kk=k[v]; r=d[kk]/rr[v]; e=held[kk]|((r>=0.7)&(r<=1.3))
        ov=np.minimum(b[v],B[kk+1])-np.maximum(a[v],B[kk]); ex[v]+=np.where(e,np.maximum(ov,0),0); k=k+1
        act&=(k<len(d))&(B[np.minimum(np.maximum(k,0),len(B)-1)]<b)
    out[ok]=1-ex[ok]/np.maximum(b[ok]-a[ok],1); return np.clip(out,0,1)
@torch.no_grad()
def call(x,P,W):  # x: float32 signal at 130 Hz; P: beat positions; W: {run: load(run)}
    N=len(x); n=len(P); o={}; F,NBT=geometry(x,P,N); G=table(F); rr=F[:,NM.index('rr')].astype(np.float64)*130; L={r:np.full((2,10,n),np.nan,np.float32) for r in W}; i=0
    for sp in spectra(x,P):
        for r,(nets,_) in W.items():
            for k,net in enumerate(nets): q=net(sp).numpy(); L[r][0,k,i:i+len(q)]=q[:,0]; L[r][1,k,i:i+len(q)]=q[:,1]
        i+=len(sp)
    for r,(_,M) in W.items():
        S=[]
        for f in range(5):
            ks=[PAIRS.index((min(f,k),max(f,k))) for k in range(5) if k!=f]; S.append(merge(M,f,np.concatenate([G]+[np.mean(np.stack([L[r][h,k] for k in ks]),0)[:,None] for h in (1,0)],1)))
        S=np.stack(S); thr=np.array([M[f'{f}/thr'] for f in range(5)]); lim=float(np.mean([M[f'{f}/lim'] for f in range(5)])); s=(S.astype(np.float64)-thr[:,None]).mean(0); c=s>0
        o.update({f'{r}/fold':S,f'{r}/score':s,f'{r}/call':c,f'{r}/refused':unexplained(P,NBT,rr,c,N)>lim})
    o['B']=NBT; o['rr']=rr; return o
if __name__=='__main__':
    torch.set_num_threads(6); D=sys.argv[1]; W={r:load(r) for r in RUNS}
    for t in sys.argv[2:]:
        J=json.load(open(f'{D}/{t}.json')); x=np.fromfile(f'{D}/{t}.i16',np.int16).astype(np.float32); P=np.array(J['P'],int); assert len(x)==J['N']
        if len(P): o=call(x,P,W)
        else: o={f'{r}/{k}':np.zeros(0,bool) for r in RUNS for k in ('call','refused')}
        o['P']=P; o['N']=J['N']; np.savez(f'{D}/{t}.npz',**o)
