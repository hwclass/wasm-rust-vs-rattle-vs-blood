import {readFileSync as read,writeFileSync as write} from 'node:fs';
import {load} from './load.mjs';
const data=load().map(({meta,bytes})=>({...meta,b64:bytes.toString('base64')}));
const core=read('tools/core.mjs','utf8').replace(/^export /gm,'');
const html=read('tools/demo.template.html','utf8')
  .replace('/*CORE*/',()=>core).replace('/*DATA*/',()=>JSON.stringify(data));
write('wasm-crossings.html',html);
