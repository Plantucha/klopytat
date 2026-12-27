// Klopytat plan 15, frozen. The beat detector of ECGDex on 130 Hz int16 microvolt files.
// usage: beats.mjs FILE.i16=OUT.json ...    OUT holds N and the beat positions P. A record with no beat gets an empty P.
import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import {createRequire} from 'node:module';import {fileURLToPath} from 'node:url';
const FS=130,REPO=path.join(path.dirname(fileURLToPath(import.meta.url)),'engine');
function engine(REPO){const src=fs.readFileSync(REPO+'/tools/regen-ecgdex-goldens.mjs','utf8');const DB=createRequire(REPO+'/tools/x.js')('./build-core.js');
 const fn=src.slice(src.indexOf('function realm() {'),src.indexOf('\nconst { ECGDex } = realm();'));let c=null;
 const v={createContext:o=>(c=vm.createContext(o)),runInContext:vm.runInContext.bind(vm)};
 new Function('fs','path','vm','DexBuild','REPO','makeStageNight',fn+';return realm')(fs,path,v,DB,REPO,()=>null)();
 const M=c.ECGMorph,o=M.analyze;let cap=null;M.analyze=function(int16,bp,f,refIdx,rr,sqi){const r=o.apply(this,arguments);cap={refIdx};return r};
 return x=>{cap=null;try{c.ECGDSP.analyze({int16:x,fs:FS,t0Ms:1700000000000,tStartMs:1700000000000,durSec:x.length/FS,gaps:[]},()=>{})}catch(e){if(!/^Too few R-peaks detected/.test(e.message))throw e;cap=null} // a record with no beat stays in the count, with an empty list
  return cap}}
const run=engine(REPO);
for(const a of process.argv.slice(2)){const[p,o]=a.split('=');const b=fs.readFileSync(p),x=new Int16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),c=run(x),N=x.length;
 fs.writeFileSync(o,JSON.stringify({N,P:c?Array.from(c.refIdx,v=>Math.max(0,Math.min(N-1,Math.round(v)))):[]}))}
