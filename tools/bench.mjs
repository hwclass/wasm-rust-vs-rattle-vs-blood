import {mkdirSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import os from 'node:os';
import {load} from './load.mjs';
import {instantiate,reference,check,jobs,measure,scheduler,stats,W,H} from './core.mjs';

const args=process.argv.slice(2);
if(args.some(a=>!['--quick','--rebuilt'].includes(a))) throw Error('Expected --quick and/or --rebuilt');
const quick=args.includes('--quick'), rebuilt=args.includes('--rebuilt');
const config={seed:4137,rounds:quick?5:31,warmups:quick?2:6,coldRuns:quick?1:11,
  batch:quick?1:3,limits:[8,96],width:W,height:H,coldLimit:96,units:'ms per frame or operation'};
const host={cpu:os.cpus()[0].model,arch:os.arch(),os:os.platform(),kernel:os.release(),
  node:process.version,v8:process.versions.v8,zlib:process.versions.zlib,brotli:process.versions.brotli};
const shuffle=scheduler(config.seed);
const inputs=config.limits.map(reference);
const data=load(rebuilt), cases=[];
const results=data.map(({id,mod,meta})=>{
  const e=instantiate(mod);
  const initialPages=e.memory.buffer.byteLength/65536;
  const warm={};
  for(const ref of inputs) {
    check(e,ref,id);
    warm[ref.limit]={};
    for(const [path,fn] of Object.entries(jobs(e,ref.limit))) {
      const samples=[];
      cases.push({fn,expected:ref.total,samples});
      warm[ref.limit][path]={samples};
    }
  }
  return {...meta,initialPages,warm,cold:{}};
});
console.log('All six modules verified. Measuring startup in fresh Node processes…');
for(let i=0;i<config.coldRuns;i++) for(const r of shuffle(results)) {
  const file=(rebuilt?'build/':'')+'modules/'+r.id+'.wasm';
  const {total,...times}=JSON.parse(execFileSync(process.execPath,['tools/cold.mjs',file]));
  if(total!==inputs.at(-1).total) throw Error(r.id+' first frame mismatch');
  for(const [key,t] of Object.entries(times)) (r.cold[key]??=[]).push(t);
}
console.log('Running '+cases.length+' cases in shuffled rounds…');
for(let round=-config.warmups;round<config.rounds;round++) {
  for(const c of shuffle(cases)) {
    const time=measure(c.fn,c.expected,config.batch);
    if(round>=0) c.samples.push(time);
  }
}
const rows=[];
for(const r of results) {
  for(const k in r.cold) r.cold[k]=stats(r.cold[k]);
  for(const cap in r.warm) for(const path in r.warm[cap]) {
    const s=stats(r.warm[cap][path].samples);
    r.warm[cap][path]=s;
    rows.push({module:r.id,cap,path,median_ms:s.median,p95_ms:s.p95,
      mpixels_per_s:W*H/(1000*s.median),bytes:r.raw,gzip:r.gzip,brotli:r.brotli,
      initial_pages:r.initialPages,compile_ms:r.cold.compile.median,
      instantiate_ms:r.cold.instantiate.median,first_ms:r.cold.firstFrame.median,
      total_startup_ms:r.cold.toFirstResult.median,sha256:r.sha256});
  }
}
const report={created:new Date().toISOString(),host,config,rebuilt,
  totals:Object.fromEntries(inputs.map(r=>[r.limit,r.total])),results};
const dir='local/'+(rebuilt?'rebuilt':'bundled')+(quick?'-quick':'');
mkdirSync(dir,{recursive:true});
writeFileSync(dir+'/run.json',JSON.stringify(report,null,2)+'\n');
writeFileSync(dir+'/summary.csv',[Object.keys(rows[0]),...rows.map(Object.values)].map(r=>r.join(',')).join('\n')+'\n');
console.table(rows.filter(r=>r.cap==='96').map(r=>({
  module:r.module,path:r.path,ms:r.median_ms.toFixed(3),p95:r.p95_ms.toFixed(3),
  'MP/s':r.mpixels_per_s.toFixed(2),bytes:r.bytes,gzip:r.gzip,br:r.brotli
})));
console.log(dir+'/run.json and summary.csv');
