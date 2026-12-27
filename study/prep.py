# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# Signals -> 130 Hz int16 microvolt files. Usage: prep.py dev
import numpy as np,re,sys,os
from math import gcd
from scipy.signal import resample_poly
N=os.environ['KLOPYTAT_DATA']+'/'
def read(d,r,ch):
  L=[l for l in open(f'{d}/{r}.hea').read().splitlines() if l.strip() and l[0]!='#'];h=L[0].split();ns=int(h[1]);fs=float(h[2].split('/')[0]);s=L[1+ch].split()
  fmt=s[1];gs=s[2];m=re.match(r'[\d.]+',gs);g=float(m.group()) if m else 0;g=g or 200.
  b=re.search(r'\((-?\d+)\)',gs);z=float(b.group(1)) if b else (float(s[4]) if len(s)>4 else 0.)
  if fmt=='212':
    q=np.fromfile(f'{d}/{r}.dat',np.uint8);q=q[:len(q)//3*3].reshape(-1,3).astype(np.int16);x=np.empty(len(q)*2,np.int16)
    x[0::2]=q[:,0]|((q[:,1]&15)<<8);x[1::2]=q[:,2]|((q[:,1]>>4)<<8);x[x>2047]-=4096;x=x[:len(x)//ns*ns].reshape(-1,ns)[:,ch]
  elif fmt=='16':x=np.fromfile(f'{d}/{r}.dat','<i2');x=x[:len(x)//ns*ns].reshape(-1,ns)[:,ch]
  else:raise SystemExit('format '+fmt)
  return (x.astype(np.float32)-z)/g*1000,fs,s[-1]
def to130(x,fs):
  f=int(round(fs));k=gcd(130,f);return resample_poly(x,130//k,f//k).astype(np.float32)
def w16(p,y):np.clip(np.rint(y),-32768,32767).astype(np.int16).tofile(p)
def qrs_pp(y):                       # median peak-to-peak over 1 s blocks holds one beat or more
  n=len(y)//130*130;b=y[:n].reshape(-1,130);return float(np.median(b.max(1)-b.min(1)))
def npow(v):                         # nst definition: trimmed mean of the 1 s rms, squared
  n=len(v)//130*130;r=np.sort(v[:n].reshape(-1,130).std(1));k=int(.05*len(r));return float(r[k:len(r)-k].mean())**2
def loop(v,n):                       # mirror, so that no step appears at a join
  t=np.r_[v,v[::-1]];return np.tile(t,n//len(t)+1)[:n]
def noise(kind,half):
  x,fs,_=read(N+'nstdb',kind,0);y=to130(x-x.mean(),fs);h=len(y)//2;return y[:h] if half==0 else y[h:]
def mix(y,v,snr):
  S=qrs_pp(y)**2/8;a=(S/npow(v)/10**(snr/10))**.5;return y+a*loop(v,len(y))
NS=['16265','16272','16273','16420','16483','16539','16773','16786','16795','17052','17453','18177','18184','19088','19090','19093','19140','19830']
if __name__=='__main__' and sys.argv[1]=='dev':
  O=os.environ['KLOPYTAT_WORK']+'/dev/';em=noise('em',0)
  code={1:'N',2:'N',3:'N',4:'S',5:'V',6:'F',7:'S',8:'S',9:'S',10:'E',11:'N',12:'P',13:'Q',34:'N',38:'P',25:'N',30:'Q',31:'Q',41:'V'}
  import json
  def ann(p,fs):
    w=np.fromfile(p,'<u2');i=t=0;A=[]
    while i<len(w):
      c=int(w[i])>>10;d=int(w[i])&1023;i+=1
      if c==0 and d==0:break
      if c==59:
        v=(int(w[i])<<16)|int(w[i+1]);t+=v-(1<<32) if v>>31 else v;i+=2;continue
      if c==63:i+=(d+1)//2;continue
      if c in(60,61,62):continue
      t+=d
      if c in code:A.append([round(t/fs*130,2),code[c]])
    return A
  for r in NS[:9]:
    x,fs,_=read(N+'nsrdb',r,0);y=to130(x,fs);w16(O+f'n{r}.i16',y);w16(O+f'n{r}_em6.i16',mix(y,em,6));A=ann(N+f'nsrdb/{r}.atr',fs);json.dump(A,open(O+f'n{r}.ann','w'));print(r,round(len(y)/130/3600,1),'h pp',round(qrs_pp(y)),len(A),flush=True)
