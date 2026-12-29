import {readFileSync,writeFileSync} from 'node:fs';
import {ids,languages,paths} from './core.mjs';
import {load} from './load.mjs';
import assert from 'node:assert/strict';
const dir=process.argv[2]||'local/bundled';
const run=JSON.parse(readFileSync(dir+'/run.json'));
const files=load(run.rebuilt);
for(const [i,r] of run.results.entries()) {
  assert.equal(ids[i],r.id);
  assert.equal(r.sha256,files[i].meta.sha256);
}
const f=n=>n.toFixed(3);
const label=i=>languages[i%3]+(i===1||i===4?'*':'');
const title='Rust, Rattle &amp; Blood';
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="740" viewBox="0 0 1200 740" role="img" aria-label="Wasm module sizes and warm median frame times"><rect width="1200" height="740" fill="#102438"/>';
function t(x,y,s,size=22,color='#f7faf9',weight=500,anchor='start'){
  svg+='<text x="'+x+'" y="'+y+'" font-family="DejaVu Sans, sans-serif" font-size="'+size+'" font-weight="'+weight+'" text-anchor="'+anchor+'" fill="'+color+'">'+s+'</text>';
}
const gray='#bdcfdd',green='#70dfc3',blue='#8dbaff';
t(50,52,'WASM CROSSINGS    /    01',18,green,700);
t(1148,52,'256 × 160     /     96 iterations max     /     1 call',18,gray,500,'end');
t(48,121,title,54,'#fff',700);
t(50,165,'Same Mandelbrot calculation, two integer overflow policies',25,gray);
t(50,227,'TOOLCHAIN',17,gray,700);
t(270,227,'GZIP SIZE    /    BYTES',17,gray,700);
t(750,227,'WARM MEDIAN    /    MS PER IMAGE',17,gray,700);
const times=run.results.map(r=>r.warm[96].frame.median);
const bytes=run.results.map(r=>r.gzip);
for(let g=0;g<2;g++){
  const color=g?blue:green;
  const top=250+g*191;
  svg+='<path d="M50 '+top+'H1150" stroke="#435669"/>';
  t(50,top+30,g?'WRAPPING':'CHECKED',17,color,700);
  for(let j=0;j<3;j++) {
    const i=g*3+j, y=top+69+j*43;
    t(50,y,label(i),23,'#fff',600);
    for(const [arr,x,w,num] of [[bytes,270,294,bytes[i].toLocaleString('en-US')],[times,750,296,f(times[i])]]) {
      svg+='<rect x="'+x+'" y="'+(y-16)+'" width="'+w+'" height="17" rx="4" fill="#253e52"/>';
      svg+='<rect x="'+x+'" y="'+(y-16)+'" width="'+(w*arr[i]/Math.max(...arr))+'" height="17" rx="4" fill="'+color+'"/>';
      t(x+w+98,y,num,22,'#fff',600,'end');
    }
  }
}
svg+='<path d="M50 633H1150" stroke="#435669"/>';
t(50,675,'Node '+run.host.node+'   ·   '+run.host.arch+'   ·   '+run.config.rounds+' rounds   ·   '+run.config.batch+' images per sample   ·   Lower is better',20,gray);
t(50,709,'* Rattle uses an unofficial LLVM backend without proof checking. Blood is pre-alpha.',19,gray);
writeFileSync(dir+'/comparison.svg',svg+'</svg>\n');
let md='# Detailed measurements\n\n'+run.host.cpu+' · '+run.host.os+' '+run.host.arch+' · Node '+run.host.node+' · V8 '+run.host.v8+'\n\n';
md+='All timings are milliseconds. Warm cells show median / p95 of batch averages. Throughput uses the median frame path.\n\n';
for(const limit of run.config.limits){
  md+='## '+limit+' iterations maximum\n\n| Module | Per pixel | Per row | Per frame | MP/s |\n|---|---:|---:|---:|---:|\n';
  for(const r of run.results) {
    const cells=paths.map(k=>{const s=r.warm[limit][k];return f(s.median)+' / '+f(s.p95)});
    md+='| '+[r.id,...cells,(40.96/r.warm[limit].frame.median).toFixed(2)].join(' | ')+' |\n';
  }
  md+='\n';
}
md+='## First use at 96 iterations\n\nMedians across '+run.config.coldRuns+' fresh Node processes per module. The total is measured separately for each observation. Component medians need not add up. V8 can defer compilation until first use.\n\n| Module | Compile | Instantiate + init | First frame | Total |\n|---|---:|---:|---:|---:|\n';
for(const r of run.results)md+='| '+[r.id,...['compile','instantiate','firstFrame','toFirstResult'].map(k=>f(r.cold[k].median))].join(' | ')+' |\n';
md+='\n## Distribution\n\n| Module | Raw B | gzip B | Brotli B | Initial KiB | Imports |\n|---|---:|---:|---:|---:|---|\n';
for(const r of run.results)md+='| '+[r.id,r.raw,r.gzip,r.brotli,r.initialPages*64,r.imports.join(', ')||'none'].join(' | ')+' |\n';
md+='\nRattle uses the unofficial midagedev backend without proofs. Blood is pre-alpha. Full data in [run.json](run.json) and [summary.csv](summary.csv).\n';
writeFileSync(dir+'/measurements.md',md);
console.log('Wrote comparison.svg and measurements.md in '+dir);
