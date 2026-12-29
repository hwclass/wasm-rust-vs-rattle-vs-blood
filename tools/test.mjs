import assert from 'node:assert/strict';
import {check,reference,instantiate,jobs,measure,stats} from './core.mjs';
import {load} from './load.mjs';
const refs=[0,1,2,8,32,64,96].map(reference);
assert.equal(refs.at(-1).total,1099422);
assert.equal(stats([3,2,1]).median,2);
assert.throws(()=>measure(()=>0,1,1),/mismatch/);
for(const {id,mod,meta} of load(process.argv.includes('--rebuilt'))) {
  const e=instantiate(mod);
  for(const ref of refs) {
    check(e,ref,id);
    for(const fn of Object.values(jobs(e,ref.limit))) measure(fn,ref.total,1);
  }
  assert.throws(()=>check({...e,pixel:()=>-1},refs[0],id),/failed at pixel/);
  console.log(id,meta.matches?'hash OK':'hash differs',meta.raw,meta.gzip,meta.brotli,meta.imports);
}
console.log('All pixels, row sums and frame sums agree at caps '+refs.map(r=>r.limit).join(', '));
