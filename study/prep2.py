# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
import sys,numpy as np
from prep import read,to130,mix,w16,N
def part(kind,p):
  x,fs,_=read(N+'nstdb',kind,0);q=int(7.5*60*fs);x=x[p*q:(p+1)*q];return to130(x-x.mean(),fs)
r,kind,p,snr,out=sys.argv[1:];y=np.fromfile(f'dev/n{r}.i16',np.int16).astype(np.float32)
w16(out,mix(y,part(kind,int(p)),float(snr)))
