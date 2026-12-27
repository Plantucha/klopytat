# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Klopytat plan 13 (PLAN13.md, stamped be21dda): geo.py of the probe, for all tags, with the normal beats and the local RR saved, and arm T.
# usage: geo13.py base | rec     base: a template for each 5 min, as the probe; rec: one normal template for the record (arm T)
# Arm T changes the two templates only. Fires, gains and counts stay in the 5 min blocks.
import os; os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'); import sys,json,numpy as np
from multiprocessing import Pool
os.environ['OMP_NUM_THREADS']='1'
os.chdir(os.environ['KLOPYTAT_WORK']); sys.path.insert(0,'.')
from scipy.signal import butter,sosfiltfilt,fftconvolve
from net6signal import signal
FS=130; MODE=sys.argv[1]; OUT='p13/geo_'+MODE; os.makedirs(OUT,exist_ok=True)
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
def run(it):
    out=f"{OUT}/{it['tag']}.npy"
    if os.path.exists(out): return it['tag'],'kept'
    J=json.load(open(it['ft'])); P=np.array(J['P'],int); N=J['N']; x=signal(it['src'],N)
    h=sosfiltfilt(HP,x); l=sosfiltfilt(LP,x); n=len(P); F=np.full((n,20),np.nan,np.float32); NB=[]; RT=RW=None
    if MODE=='rec': RT,RW=rectemp(h,l,P,N)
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
    np.save(out[:-4]+'.nb.npy',np.unique(np.concatenate(NB)) if NB else np.zeros(0,int)); np.save(out,F); return it['tag'],n
if __name__=='__main__':
    man=[]
    for x in json.load(open('n6/b/manifest.json')): man.append({'tag':x['tag'],'src':x['src'],'ft':f"p2/ft/{x['tag']}.json"})
    for x in json.load(open('p12/n6/b/manifest.json')): man.append({'tag':x['tag'],'src':dict(x['src'],rec='../p12/mit/'+x['src']['rec']),'ft':f"p12/p2/ft/{x['tag']}.json"})
    if len(sys.argv)>2: man=[x for x in man if x['tag'] in sys.argv[2:]]
    with Pool(6) as p:
        for r in p.imap_unordered(run,man): pass
    print('DONE',len(man),flush=True)
