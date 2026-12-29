// Identical line protocol to native.c. V8 engine setup is included in process launch.
import {readFileSync} from 'node:fs';
import {createInterface} from 'node:readline';
import {instantiate,jobs,reference,check,paths} from '../tools/core.mjs';
const [, , file, mode]=process.argv;
const bytes=readFileSync(file);
const start=performance.now();
const mod=new WebAssembly.Module(bytes);
const compiled=performance.now();
const e=instantiate(mod);
const loaded=performance.now();
const first=e.frame(96);
const done=performance.now();
if(first!==1099422) throw Error('bad initial frame');
process.stdout.write([first,'na',compiled-start,loaded-compiled,done-loaded].join(' ')+'\n');
if(mode==='check'){
  for(const cap of [8,96]) check(e,reference(cap),file);
  console.log('OK');
} else if(mode==='warm'){
  const work={8:jobs(e,8),96:jobs(e,96)};
  const labels=[...paths].reverse();
  const lines=createInterface({input:process.stdin,terminal:false});
  for await(const line of lines){
    const [path,limit,batch]=line.split(' ').map(Number);
    const fn=work[limit][labels[path]];
    let sum=0;
    const t=performance.now();
    for(let i=0;i<batch;i++) sum+=fn();
    const ms=(performance.now()-t)/batch;
    process.stdout.write(sum+' '+ms+'\n');
  }
}
