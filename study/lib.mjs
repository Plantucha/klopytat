// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import {createRequire} from 'node:module';
export const FS=130;
export function engine(REPO){const src=fs.readFileSync(REPO+'/tools/regen-ecgdex-goldens.mjs','utf8');const DB=createRequire(REPO+'/tools/x.js')('./build-core.js');
 const fn=src.slice(src.indexOf('function realm() {'),src.indexOf('\nconst { ECGDex } = realm();'));let c=null;
 const v={createContext:o=>(c=vm.createContext(o)),runInContext:vm.runInContext.bind(vm)};
 new Function('fs','path','vm','DexBuild','REPO','makeStageNight',fn+';return realm')(fs,path,v,DB,REPO,()=>null)();
 const M=c.ECGMorph,o=M.analyze;let cap=null;M.analyze=function(int16,bp,f,refIdx,rr,sqi){const r=o.apply(this,arguments);cap={int16,refIdx,rr,sqi,r};return r};
 return x=>{cap=null;c.ECGDSP.analyze({int16:x,fs:FS,t0Ms:1700000000000,tStartMs:1700000000000,durSec:x.length/FS,gaps:[]},()=>{});return cap}}
export const readI16=p=>{const b=fs.readFileSync(p);return new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};
const med=a=>{if(!a.length)return null;const s=Float64Array.from(a).sort(),m=s.length>>1;return s.length%2?s[m]:(s[m-1]+s[m])/2};
const lmed=(rr,k)=>{const g=[];for(let j=Math.max(1,k-8);j<=Math.min(rr.length-1,k+8);j++)if(j!==k&&rr[j]>=300&&rr[j]<=2000)g.push(rr[j]);return g.length?med(g):null};
const ms=t=>Math.round(t*FS/1000);
export function features(a){const x=a.int16,n=a.refIdx.length,rr=a.rr,sqi=a.sqi,N=x.length,P=new Int32Array(n);for(let k=0;k<n;k++)P[k]=Math.max(0,Math.min(N-1,Math.round(a.refIdx[k])));
 const nan=()=>new Float64Array(n).fill(NaN),w=nan(),wr=nan(),sh=nan(),e=nan(),pa=nan(),np=nan(),lm=nan();
 const B=ms(300),L=ms(120),R=ms(160),SL=ms(100);
 for(let k=0;k<n;k++){const i=P[k];if(i-B>=0&&i+B<N){const b=med(x.subarray(i-B,i+B+1));let s=0,m=0;for(let j=i-L;j<=i+R;j++){const d=Math.abs(x[j]-b);s+=d;if(d>m)m=d}if(m>0)w[k]=s/m/FS*1000}
  const l=lmed(rr,k);if(l!=null){lm[k]=l;if(k>0)e[k]=rr[k]/l;if(k>0&&k+1<n){pa[k]=(rr[k]+rr[k+1])/l;np[k]=rr[k+1]/l}}}
 const medRR=med(Array.from(rr).filter(v=>v>=300&&v<=2000));
 const on=[];for(let k=2;k<n-2;k++)if(sqi[k]>=.6&&medRR!=null&&rr[k]>=.88*medRR&&rr[k]<=1.12*medRR&&w[k]===w[k])on.push(k);
 const mw=med(on.map(k=>w[k]));if(mw)for(let k=0;k<n;k++)wr[k]=w[k]/mw;
 const T=SL+R+1,acc=new Float64Array(T);let c=0;for(const k of on){if(wr[k]>1.25)continue;const i=P[k]-SL;if(i<0||i+T>N)continue;for(let j=0;j<T;j++)acc[j]+=x[i+j]-x[i];if(++c>=400)break}
 if(c){const cor=(f,g)=>{let sa=0,sb=0;for(let j=0;j<T;j++){sa+=f(j);sb+=g(j)}let ab=0,aa=0,bb=0;for(let j=0;j<T;j++){const u=f(j)-sa/T,v=g(j)-sb/T;ab+=u*v;aa+=u*u;bb+=v*v}return aa>0&&bb>0?ab/Math.sqrt(aa*bb):NaN};
  for(let k=0;k<n;k++){const i=P[k]-SL;if(i<0||i+T>N)continue;sh[k]=cor(j=>x[i+j],j=>acc[j]/c)}}
 // the parts that the repair of [number removed] reads: old width, old shape, same strange neighbour
 const q=a.r.qrsW,oc=a.r.corr,mo=a.r.medW,H=Math.round(.07*FS),TL=2*H+1;
 const same=(k,m)=>{const u=oc[k],v=oc[m];if(u==null||v==null||u>=.6||v>=.6)return false;const s=P[k]-H,t=P[m]-H;let A=0,C=0;for(let j=0;j<TL;j++){A+=x[s+j];C+=x[t+j]}let ab=0,aa=0,bb=0;for(let j=0;j<TL;j++){const y=x[s+j]-A/TL,z=x[t+j]-C/TL;ab+=y*z;aa+=y*y;bb+=z*z}return aa>0&&bb>0&&ab/Math.sqrt(aa*bb)>=.8};
 const step=new Uint8Array(n),ostr=new Uint8Array(n);for(let k=1;k<n-1;k++){if(lm[k]!==lm[k])continue;ostr[k]=oc[k]!=null&&oc[k]<.6?1:0;
  if(rr[k]<.84*lm[k]&&rr[k]+rr[k+1]<1.3*lm[k]&&!(q[k]>mo*1.6)&&!same(k,k+1)&&!same(k,k-1))step[k]=1}
 return{n,P,rr:Float64Array.from(rr),sqi:Float64Array.from(sqi),lm,w,wr,sh,e,pa,np,step,ostr,old:a.r.types.join(''),medWidth:mw}}
export const clip=(v,a,b)=>v<a?a:v>b?b:v;
export function cIn(F,k){return[clip(F.wr[k],.3,4),F.sh[k],clip(F.e[k],0,3),clip(F.pa[k],0,4)]}
// returns a Uint8Array of character codes N V S U
const _N=78,_V=86,_S=83,_U=85;
export function typeBeats(F,c){const{n,rr,sqi,lm,wr,sh,e,pa,np}=F,q=c.q,t=new Uint8Array(n).fill(_U);
 for(let k=1;k<n-1;k++){if(sqi[k]<q||!(lm[k]>0)||wr[k]!==wr[k]||sh[k]!==sh[k])continue;t[k]=_N;
  if(c.kind==='C'){const v=[(clip(wr[k],.3,4)-c.mu[0])/c.sd[0],(sh[k]-c.mu[1])/c.sd[1],(clip(e[k],0,3)-c.mu[2])/c.sd[2],(clip(pa[k],0,4)-c.mu[3])/c.sd[3]];let zv=c.V[0],zs=c.S[0];for(let j=0;j<4;j++){zv+=c.V[j+1]*v[j];zs+=c.S[j+1]*v[j]}if(zv>0&&zv>=zs)t[k]=_V;else if(zs>0)t[k]=_S;continue}
  const wide=wr[k]>c.w,str=sh[k]<c.s,el=c.kind==='A'?.84:c.e;
  if(e[k]<el){const yes=c.kind==='A'?(wide||str):(wide+str+(pa[k]>=c.p))>=2;t[k]=yes?_V:_S}
  else if(wide&&str&&np[k]>1.18&&e[k]<.97)t[k]=_V}
 const a=t.slice(),x=new Uint8Array(n);
 for(let k=1;k<n-1;k++){const cand=a[k]===_V||(a[k]!==_U&&F.ostr[k]&&F.step[k]);if(!cand&&a[k]!==_S)continue;
  if(cand){if(F.step[k]){t[k]=_U;x[k]=1}else if(sqi[k-1]<q||sqi[k+1]<q)t[k]=_U}
  else if(x[k-1]){if(k<2||sqi[k-2]<q)t[k]=_U;else if(rr[k-1]+rr[k]>=.84*lm[k])t[k]=_N}
  else if(sqi[k-1]<q)t[k]=_U}
 return t}
