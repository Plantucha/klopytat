// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
import {FS,features} from './lib.mjs';
const med=a=>{const s=Float64Array.from(a).sort(),m=s.length>>1;return s.length%2?s[m]:(s[m-1]+s[m])/2};
export function feats2(a){const F=features(a),x=a.int16,N=x.length,n=F.n,P=F.P,rr=F.rr,sqi=F.sqi,w=F.w;
 const medRR=med(Array.from(rr).filter(v=>v>=300&&v<=2000)),r1=Math.round(.1*FS),g=Math.round(.12*FS);
 const st=[];for(let k=2;k<n-2;k++)if(sqi[k]>=.6&&rr[k]>=.88*medRR&&rr[k]<=1.12*medRR&&w[k]===w[k]){let m=0;for(let j=Math.max(1,P[k]-r1);j<=Math.min(N-1,P[k]+r1);j++){const d=Math.abs(x[j]-x[j-1]);if(d>m)m=d}st.push(m)}
 const ref=st.length?med(st):NaN,near=new Uint8Array(N);for(let k=0;k<n;k++)near.fill(1,Math.max(0,P[k]-g),Math.min(N,P[k]+g+1));
 // repeated shape
 const L=Math.round(.1*FS),R=Math.round(.16*FS),T=L+R+1,Z=new Float32Array(n*T),ok=new Uint8Array(n);
 for(let k=0;k<n;k++){const i=P[k]-L;if(i<0||i+T>N)continue;let s=0;for(let j=0;j<T;j++)s+=x[i+j];s/=T;let q=0;for(let j=0;j<T;j++){const v=x[i+j]-s;Z[k*T+j]=v;q+=v*v}if(q>0){q=Math.sqrt(q);for(let j=0;j<T;j++)Z[k*T+j]/=q;ok[k]=1}}
 const rep=new Uint8Array(n),H=150*FS;const cor=(a,b)=>{let s=0;for(let j=0;j<T;j++)s+=Z[a*T+j]*Z[b*T+j];return s};
 for(let k=0;k<n;k++){if(!ok[k])continue;if(F.sh[k]>=.8){rep[k]=1;continue}
  for(let d=1;!rep[k];d++){const a=k-d,b=k+d,ia=a>=0&&P[k]-P[a]<=H,ib=b<n&&P[b]-P[k]<=H;if(!ia&&!ib)break;if(ia&&ok[a]&&cor(k,a)>=.8)rep[k]=1;else if(ib&&ok[b]&&cor(k,b)>=.8)rep[k]=1}}
 const S=5*FS,nw=Math.max(1,Math.floor(N/S)-1),D=new Float64Array(nw).fill(NaN),E=new Float64Array(nw).fill(NaN);let lo=0;
 for(let i=0;i<nw;i++){const a=i*S,b=i===nw-1?N:a+2*S;while(lo<n&&P[lo]<a)lo++;let c=0,h=0;for(let k=lo;k<n&&P[k]<b;k++){c++;h+=rep[k]}if(!c)continue;E[i]=h/c;
  const q=[];for(let j=Math.max(1,a);j<b;j++)if(!near[j]&&!near[j-1])q.push(Math.abs(x[j]-x[j-1]));if(q.length>=FS&&ref>0){q.sort((u,v)=>u-v);D[i]=q[Math.floor(.9*(q.length-1))]/ref}}
 F.D=D;F.E=E;F.nw=nw;F.N=N;F.hours=N/FS/3600;return F}
// cells of 5 s: 1 = readable
export function cells(F,c){const nw=F.nw,S=5*FS,nc=nw+1,o=new Uint8Array(nc).fill(1);for(let i=0;i<nw;i++){const bad=!(F.E[i]===F.E[i])||(c.d!=null&&!(F.D[i]<=c.d))||(c.e!=null&&!(F.E[i]>=c.e));if(bad){o[i]=0;o[i+1]=0}}return o}
export const cellOf=(F,s)=>Math.min(F.nw,Math.max(0,Math.floor(s/(5*FS))));
export function readHours(F,o){const S=5*FS;let t=0;for(let i=0;i<o.length;i++)if(o[i])t+=(i===o.length-1?F.N-i*S:S);return t/FS/3600}
