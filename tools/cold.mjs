// One module per fresh process. Keep fs, process startup and JS import costs outside timers.
import {readFileSync} from 'node:fs';
import {instantiate} from './core.mjs';
const bytes=readFileSync(process.argv[2]);
const start=performance.now();
const mod=new WebAssembly.Module(bytes);
const compiled=performance.now();
const e=instantiate(mod);
const ready=performance.now();
const total=e.frame(96);
const done=performance.now();
console.log(JSON.stringify({compile:compiled-start,instantiate:ready-compiled,firstFrame:done-ready,
  toFirstResult:done-start,total}));
