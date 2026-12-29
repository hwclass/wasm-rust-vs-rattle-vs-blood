import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {gzipSync,brotliCompressSync,constants} from 'node:zlib';
import {ids} from './core.mjs';

export const hash=b=>createHash('sha256').update(b).digest('hex');
export function load(rebuild=false) {
  const manifest=readFileSync('modules/SHA256SUMS','utf8').trim().split(/\r?\n/);
  return ids.map(id=>{
    const path='modules/'+id+'.wasm';
    const bytes=readFileSync((rebuild?'build/':'')+path);
    const sha256=hash(bytes);
    const matches=manifest.includes(sha256+'  '+path);
    if(!matches && !rebuild) throw new Error(path+' differs from the published SHA-256 manifest');
    const gzip=gzipSync(bytes,{level:9}).length;
    const brotli=brotliCompressSync(bytes,{params:{[constants.BROTLI_PARAM_QUALITY]:11}}).length;
    const mod=new WebAssembly.Module(bytes);
    const imports=WebAssembly.Module.imports(mod).map(i=>i.module+'.'+i.name);
    const exports=WebAssembly.Module.exports(mod).map(i=>i.name);
    return {id,bytes,mod,meta:{id,sha256,matches,raw:bytes.length,gzip,brotli,imports,exports}};
  });
}
