// Copyright 2026 Michal Planicka
// SPDX-License-Identifier: Apache-2.0
import fs from 'node:fs';import {cIn,clip} from './lib.mjs';import {cells,cellOf} from './lib2.mjs';import {spans,inSpan,match,labelled} from './dead.mjs';
const PACED=['102','104','107','217'],_N=78,_V=86,_S=83,_U=85,V=86,S=83,N=78,U=85,Fu=70,K3=['em','ma','bw'],HR=3600;
const DEAD=1,near=(F,a)=>{let l=0,h=F.n;while(l<h){const m=(l+h)>>1;if(F.P[m]<a-20)l=m+1;else h=m}const o=[];while(l<F.n&&F.P[l]<=a+20)o.push(l++);return o};
// Klopytat plan 5 (stamped 5faf3ef). Copied from fit3.mjs; each change carries a 'plan 5' comment.
// second detector (agreement G in each 10 s window) and dead time (plan 3, sections 4 and 6)
const dtOf=t=>RT?`${RT}p3/dt/${t}.json`:fs.existsSync(`p3/dt/${t}.json`)?`p3/dt/${t}.json`:`n5/dt/${t}.json`;// plan 5: the levels 0, 12 and 18 dB have their second detector in n5/dt
const extra=(F,A)=>{const J=JSON.parse(fs.readFileSync(dtOf(F.tag),'utf8')),Q=Float64Array.from(J.Q),P=Array.from(F.P),S=5*130;F.ar=Float64Array.from(J.ar,v=>v===null?NaN:v);
 const to=new Int32Array(F.n);match(P,Q,to);F.con=Uint8Array.from(to,v=>v>=0?1:0);F.G=new Float64Array(F.nw).fill(NaN);let a=0,b=0;
 for(let i=0;i<F.nw;i++){const s=i*S,e=i===F.nw-1?F.N:s+2*S;while(a<F.n&&P[a]<s)a++;while(b<Q.length&&Q[b]<s)b++;let x=0,y=0,m=0;for(let k=a;k<F.n&&P[k]<e;k++){x++;m+=F.con[k]}for(let k=b;k<Q.length&&Q[k]<e;k++)y++;const u=x+y-m;if(u>0)F.G[i]=m/u}
 const sp=spans(A);for(let k=0;k<F.n;k++)if(!inSpan(sp,F.P[k])){if(F.T[k])throw Error('label in dead time');F.T[k]=DEAD}
 {const M=JSON.parse(fs.readFileSync(`${RT}n5/${F.tag}.json`,'utf8'));if(M.nw!==F.nw||M.N!==F.N)throw Error('plan 5 windows differ '+F.tag);F.fr=M.fr;F.ku=M.ku}// plan 5, section 3
 F.cl=new Float64Array(F.nw+1);for(let i=0;i<=F.nw;i++)F.cl[i]=labelled(sp,i*S,i===F.nw?Math.max(F.N,i*S):(i+1)*S)/130/3600;F.fileHours=F.hours;F.hours=F.cl.reduce((x,y)=>x+y,0)};
const readHours=(F,o)=>{let t=0;for(let i=0;i<o.length;i++)if(o[i])t+=F.cl[i];return t};
// plan 5, section 3: one value set of step 1 is {n:'F',q,L} | {n:'K',k} | {n:'FK',q,L,k}, each with g (G at 0.8) or without.
// A window fails if a measure is null, the floor ratio is above L, or the kurtosis is below k. A failed window refuses its two 5 s cells.
const QI={0.1:0,0.2:1,0.3:2},wfail=(F,c,i)=>{if(c.L!=null){const v=F.fr[QI[c.q]][i];if(v===null||v>c.L)return 'noise-floor'}if(c.k!=null){const v=F.ku[i];if(v===null||v<c.k)return 'kurtosis'}if(c.g!=null&&!(F.G[i]>=c.g))return 'two-detector';return null};
const win=(F,c)=>{const o=new Uint8Array(F.nw+1).fill(1);for(let i=0;i<F.nw;i++)if(wfail(F,c,i)){o[i]=0;o[i+1]=0}return o};
const beatOk=()=>true;// plan 5: rule K0 only, no rule acts on a single beat
let RT='';const load=(t,ann)=>{const J=JSON.parse(fs.readFileSync(`${RT}p2/ft/${t}.json`,'utf8'));for(const k of['rr','sqi','lm','wr','sh','e','pa','np'])J[k]=Float64Array.from(J[k],v=>v===null?NaN:v);
 const F={n:J.n,P:Int32Array.from(J.P),rr:J.rr,sqi:J.sqi,lm:J.lm,wr:J.wr,sh:J.sh,e:J.e,pa:J.pa,np:J.np,step:Uint8Array.from(J.step),ostr:Uint8Array.from(J.ostr),old:J.old,hours:J.hours,tag:t};
 const A=JSON.parse(fs.readFileSync(ann,'utf8'));F.T=new Uint8Array(F.n);F.miss={V:0,S:0,N:0};F.tot={V:0,S:0,N:0};const ok='NVSF';let j=0;
 for(const[a,c]of A){if(!ok.includes(c))continue;while(j<F.n-1&&Math.abs(F.P[j+1]-a)<=Math.abs(F.P[j]-a))j++;let z=j;const hit=Math.abs(F.P[z]-a)<=19.5&&!F.T[z];if(c!=='F')F.tot[c]++;if(hit)F.T[z]=c.charCodeAt(0);else if(c!=='F')F.miss[c]++}F.D=Float64Array.from(J.D,v=>v===null?NaN:v);F.E=Float64Array.from(J.E,v=>v===null?NaN:v);F.nw=J.nw;F.N=J.N;extra(F,A);F.pv=A.filter(x=>x[1]==='V').map(x=>x[0]);{const at=new Map();for(let k=0;k<F.n;k++)if(F.T[k]===V)at.set(k,1);F.pvk=F.pv.map(a=>{let b=-1,d=19.5;for(const k of near(F,a))if(F.T[k]===V&&Math.abs(F.P[k]-a)<=d){d=Math.abs(F.P[k]-a);b=k}return b})}F.cb=Int32Array.from(F.P,p=>cellOf(F,p));return F};

const cIn5=(F,k)=>cIn(F,k);// plan 5: rule C has the 4 inputs of plan 2, without the area of plan 3
function typeBeats(F,c){const{n,rr,rd,lm,wr,sh,e,pa,np}=F,t=new Uint8Array(n).fill(_U);
 for(let k=1;k<n-1;k++){if(!rd[k]||!(lm[k]>0)||wr[k]!==wr[k]||sh[k]!==sh[k])continue;t[k]=_N;
  if(c.kind==='C'){const v=cIn5(F,k).map((z,j)=>(z-c.mu[j])/c.sd[j]);if(v.some(z=>z!==z)){t[k]=_U;continue}let zv=c.V[0],zs=c.S[0];for(let j=0;j<4;j++){zv+=c.V[j+1]*v[j];zs+=c.S[j+1]*v[j]}if(zv>0&&zv>=zs)t[k]=_V;else if(zs>0)t[k]=_S;continue}
  const wide=wr[k]>c.w,str=sh[k]<c.s,el=c.kind==='A'?.84:c.e;
  if(e[k]<el){const yes=c.kind==='A'?(wide||str):(wide+str+(pa[k]>=c.p))>=2;t[k]=yes?_V:_S}
  else if(wide&&str&&np[k]>1.18&&e[k]<.97)t[k]=_V}
 const a=t.slice(),x=new Uint8Array(n);
 for(let k=1;k<n-1;k++){const cand=a[k]===_V||(a[k]!==_U&&F.ostr[k]&&F.step[k]);if(!cand&&a[k]!==_S)continue;
  if(cand){if(F.step[k]){t[k]=_U;x[k]=1}else if(!rd[k-1]||!rd[k+1])t[k]=_U}
  else if(x[k-1]){if(k<2||!rd[k-2])t[k]=_U;else if(rr[k-1]+rr[k]>=.84*lm[k])t[k]=_N}
  else if(!rd[k-1])t[k]=_U}
 return t}

const cnt=(F,t)=>{const o=[0,0,0,0,0,0,0,0];// VV, V marks(not fusion), N as U|V, SS, VS, S marks, Nmatched
 for(let k=0;k<F.n;k++){const y=typeof t==='string'?t.charCodeAt(k):t[k],T=F.T[k];if(T===Fu||T===DEAD)continue;if(y===V){o[1]++;if(T===V)o[0]++}if(y===S){o[5]++;if(T===S)o[3]++;if(T===V)o[4]++}if(T===N){o[6]++;if(y===U||y===V)o[2]++}}return o};

function fitC(M){const X=[],Y=[];for(const F of M)for(let k=1;k<F.n-1;k++){const T=F.T[k];if((T!==N&&T!==V&&T!==S)||!F.rd[k])continue;const v=cIn5(F,k);if(v.some(z=>z!==z))continue;X.push(v);Y.push(T===V?1:T===S?2:0)}
 const n=X.length,mu=[0,0,0,0],sd=[0,0,0,0];for(const v of X)for(let j=0;j<4;j++)mu[j]+=v[j]/n;for(const v of X)for(let j=0;j<4;j++)sd[j]+=(v[j]-mu[j])**2/n;for(let j=0;j<4;j++)sd[j]=Math.sqrt(sd[j]);
 const D=X.map(v=>[1,...v.map((z,j)=>(z-mu[j])/sd[j])]);let th=new Float64Array(10);
 for(let it=0;it<60;it++){const g=new Float64Array(10),H=Array.from({length:10},()=>new Float64Array(10));for(let i=0;i<n;i++){const d=D[i];let a=0,b=0;for(let j=0;j<5;j++){a+=th[j]*d[j];b+=th[5+j]*d[j]}const m=Math.max(0,a,b),z=Math.exp(-m)+Math.exp(a-m)+Math.exp(b-m),pv=Math.exp(a-m)/z,ps=Math.exp(b-m)/z;const gv=(Y[i]===1)-pv,gs=(Y[i]===2)-ps;
   for(let j=0;j<5;j++){g[j]+=gv*d[j]/n;g[5+j]+=gs*d[j]/n;for(let l=0;l<5;l++){const u=d[j]*d[l]/n;H[j][l]+=pv*(1-pv)*u;H[5+j][5+l]+=ps*(1-ps)*u;H[j][5+l]-=pv*ps*u;H[5+j][l]-=pv*ps*u}}}
  for(let j=0;j<10;j++)if(j%5){g[j]-=1e-3*th[j];H[j][j]+=1e-3}else H[j][j]+=1e-9;
  const A=H.map((r,i)=>[...r,g[i]]);for(let i=0;i<10;i++){let m=i;for(let r=i+1;r<10;r++)if(Math.abs(A[r][i])>Math.abs(A[m][i]))m=r;[A[i],A[m]]=[A[m],A[i]];for(let r=0;r<10;r++)if(r!==i){const f=A[r][i]/A[i][i];for(let c=i;c<=10;c++)A[r][c]-=f*A[i][c]}}
  let mx=0;for(let i=0;i<10;i++){const s=Math.max(-2,Math.min(2,A[i][10]/A[i][i]));th[i]+=s;mx=Math.max(mx,Math.abs(s))}if(mx<1e-8)break}
 return{kind:'C',mu,sd,V:[...th.slice(0,5)],S:[...th.slice(5)]}}

const mit=fs.readdirSync('p2/ft').filter(f=>/^m\d+\.json/.test(f)).map(f=>f.slice(0,4)).filter(t=>!PACED.includes(t.slice(1))).map(t=>load(t,`mit/${t.slice(1)}.ann`));
if(mit.length!==44)throw Error('mit '+mit.length);
const RN=['16265','16272','16273','16420','16483','16539','16773','16786','16795'];
const ns=RN.map(r=>{const A=`dev/n${r}.ann`,o={clean:load('n'+r,A)};for(const k of K3)for(const[p,d]of[[0,6],[0,24],[1,0],[1,6],[1,12],[1,18],[1,24]])o[k+p+'_'+d]=load(`n${r}_${k}${p}_${d}`,A);return o});// plan 5: all check levels, for the report of section 6
let p=-1,prev='';for(const F of mit){if(!(F.tag==='m202'&&prev==='m201'))p++;F.fold=p%5;prev=F.tag}ns.forEach((x,i)=>x.fold=i%5);
const fm=r=>Object.fromEntries(Object.entries(r).map(([k,v])=>[k,typeof v==='number'?+v.toFixed(4):v]));
// ---- plan 6 pre-study ([number removed]): every noise test of plans 1 to 5 and T2, their overlap and cost, and one fitted score.
const A6=JSON.parse(fs.readFileSync('n5/fit5.json','utf8')).A.final;
const LIST=[...mit,...ns.flatMap(x=>Object.values(x).filter(v=>v&&v.tag))];
for(const F of LIST){const J=JSON.parse(fs.readFileSync(`p5/w/${F.tag}.json`,'utf8'));const JP=Array.isArray(J.P)?J.P:Object.values(J.P);
 if(J.n!==F.n||JP.length!==F.n||JP.some((v,k)=>v!==F.P[k]))throw Error('beats differ '+F.tag);F.T2=Float64Array.from(J.T2,v=>v===null?NaN:v);
 F.rd=new Uint8Array(F.n).fill(1);F.t=typeBeats(F,A6)}
const nn=v=>v===null||v===undefined?NaN:v;
// a cell lies in windows c-1 and c; its value is the worse of the two (hi: a high value is worse)
const cellV=(F,arr,c,hi)=>{let w=NaN,any=false;for(const i of[c-1,c]){if(i<0||i>=F.nw)continue;const v=nn(arr[i]);if(v!==v){return NaN}any=true;w=w!==w?v:hi?Math.max(w,v):Math.min(w,v)}return any?w:NaN};
const MN=['sqi','D','E','G','con','fr1','fr2','fr3','ku','T2'];
function meas(F,k){const c=F.cb[k];return[F.sqi[k],cellV(F,F.D,c,true),cellV(F,F.E,c,false),cellV(F,F.G,c,false),F.con[k],cellV(F,F.fr[0],c,true),cellV(F,F.fr[1],c,true),cellV(F,F.fr[2],c,true),cellV(F,F.ku,c,false),F.T2[k]]}
// the tests at the settings each plan chose; a null measure fails a window test (as in the plans) and never fails T2
const TN=['Q1','D2','E3','G3','K1','K2','F5','K5','T2'];
const tests=m=>[!(m[0]>=.55),!(m[1]<=.3),!(m[2]>=.9),!(m[3]>=.7),!m[4],!m[4]&&!(m[0]>=.55),!(m[5]<=.18),!(m[8]>=6),m[9]<.75];
const isFalse=(F,k)=>{const T=F.T[k];return T!==Fu&&T!==DEAD&&F.t[k]===_V&&T!==V};
const isReal=(F,k)=>F.T[k]===V;
// ---- Klopytat plan 12 exporter. lab/<tag>.u8: the label code of each detector beat (78 N, 86 V, 83 S, 70 fusion, 1 dead time,
// 81 another annotation within 150 ms, 2 an annotation of a beat that another detector beat took, 0 no annotation within 150 ms).
// lab/meta.json: fold, hours, N, PVC total and the positions of the PVCs with no detector beat.
const MX=[];RT='p12/';for(const F of mit)for(const K of K3)for(const h of[0,1]){const G=load(`${F.tag}_${K}${h}_6`,`mit/${F.tag.slice(1)}.ann`);G.fold=F.fold;G.src={set:'m',rec:`${F.tag.slice(1)}_${K}${h}_6`,kind:K,part:h,parent:F.tag};MX.push(G)}RT='';
fs.mkdirSync('p12/lab',{recursive:true});fs.mkdirSync('p12/n6/b',{recursive:true});const meta={},man12=[];
const one=(F,set,kind,part,parent,ann)=>{const A=JSON.parse(fs.readFileSync(ann,'utf8')),L=Uint8Array.from(F.T);let j=0;
 for(let k=0;k<F.n;k++){if(L[k])continue;while(j<A.length&&A[j][0]<F.P[k]-19.5)j++;let a=0;for(let m=j;m<A.length&&A[m][0]<=F.P[k]+19.5;m++)a=Math.max(a,'NVSF'.includes(A[m][1])?1:2);L[k]=a===2?81:a===1?2:0}
 fs.writeFileSync(`p12/lab/${F.tag}.u8`,L);const mp=[];const sn=new Set();F.pvk.forEach((k,i)=>{if(k<0||sn.has(k))mp.push(F.pv[i]);else sn.add(k)});/* two PVCs on one detector beat: one hit, one missed */let nv=0;for(let k=0;k<F.n;k++)if(F.T[k]===V)nv++;
 const sp=spans(A);meta[F.tag]={set,kind,part,parent,fold:F.fold,n:F.n,N:F.N,hours:F.hours,totV:F.tot.V,hitV:nv,missP:mp,spans:sp}};
for(const F of mit)one(F,'m',null,null,F.tag,`mit/${F.tag.slice(1)}.ann`);
for(const x of ns){const a=`dev/${x.clean.tag}.ann`;x.clean.fold=x.fold;one(x.clean,'n',null,null,x.clean.tag,a);for(const K of K3)for(const h of[0,1]){const G=x[K+h+'_6'];G.fold=x.fold;one(G,'n',K,h,x.clean.tag,a)}}
for(const G of MX){one(G,'m',G.src.kind,G.src.part,G.src.parent,`mit/${G.src.parent.slice(1)}.ann`);const g=new Uint8Array(G.n);if(G.src.part===0)for(let k=0;k<G.n;k++){if(isReal(G,k))g[k]=2;else if(G.T[k]===N&&k%20===0)g[k]=4}
 if(!fs.existsSync(`p12/n6/b/${G.tag}.json`))fs.writeFileSync(`p12/n6/b/${G.tag}.json`,JSON.stringify({tag:G.tag,src:{set:'m',rec:G.src.rec},fold:G.fold,N:G.N,P:Array.from(G.P),g:Array.from(g)}));man12.push({tag:G.tag,src:{set:'m',rec:G.src.rec},fold:G.fold,n:G.n})}
if(!fs.existsSync('p12/n6/b/manifest.json'))fs.writeFileSync('p12/n6/b/manifest.json',JSON.stringify(man12));fs.writeFileSync('p12/lab/meta.json',JSON.stringify(meta));
let t=0,h=0,m=0;for(const z of Object.values(meta)){t+=z.totV;h+=z.hitV;m+=z.missP.length}console.log('tags',Object.keys(meta).length,'mixed',man12.length,'PVC total/hit/missed',t,h,m,t===h+m?'sum ok':'SUM DIFFERS');
