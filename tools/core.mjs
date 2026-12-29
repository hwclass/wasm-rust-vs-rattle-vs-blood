// Shared by Node and the self-contained browser demo. No library or network dependency.
export const W = 256, H = 160;
export const modes = ['checked','wrapping'], languages = ['Rust','Rattle','Blood'];
export const ids = modes.flatMap(m => languages.map(l => l.toLowerCase()+'-'+m));
export const paths = ['pixel','row','frame'];
export const host = { rattle: { panic() { throw new Error('Rattle panic'); } } };

export function instantiate(mod) {
  const e = new WebAssembly.Instance(mod, host).exports;
  e.__wasm_call_ctors?.();
  return e;
}

// Independent reference: JS Number math, truncated toward zero after each fixed-point division.
export function reference(limit) {
  const image = new Uint8Array(W * H), rows = new Int32Array(H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let r = 0, i = 0, k = 0;
    for (; k < limit && r*r+i*i <= 4*4096**2; k++) {
      const next = Math.trunc((r*r-i*i)/4096) + 52*x - 9216;
      i = Math.trunc(r*i/2048) + 52*y - 4160;
      r = next;
    }
    image[y*W+x] = k;
    rows[y] += k;
  }
  return {limit, image, rows, total:rows.reduce((a,b)=>a+b,0)};
}

export function check(e, ref, id) {
  const {limit, image, rows, total} = ref;
  const fail = where => { throw new Error(id+' failed at '+where+' (limit '+limit+')'); };
  for (let y=0; y<H; y++) {
    for (let x=0; x<W; x++) if (e.pixel(x,y,limit)!==image[y*W+x]) fail('pixel '+x+','+y);
    if (e.row(y,limit)!==rows[y]) fail('row '+y);
  }
  if (e.frame(limit)!==total) fail('frame');
}

export function jobs(e, limit) {
  const {pixel, row, frame} = e;
  return {
    pixel() {
      let sum=0;
      for (let y=0;y<H;y++) for (let x=0;x<W;x++) sum+=pixel(x,y,limit);
      return sum;
    },
    row() {
      let sum=0;
      for (let y=0;y<H;y++) sum+=row(y,limit);
      return sum;
    },
    frame() { return frame(limit); }
  };
}

export function measure(fn, expected, batch) {
  let sum=0;
  const t=performance.now();
  for (let i=0;i<batch;i++) sum+=fn();
  const elapsed=performance.now()-t;
  if (sum!==expected*batch) throw new Error('Timed checksum mismatch');
  return elapsed/batch;
}

export function stats(samples) {
  const sorted=[...samples].sort((a,b)=>a-b);
  const q=p=>sorted[Math.ceil(p*sorted.length)-1];
  return {median:q(.5),p95:q(.95),samples};
}

// Seeded Fisher-Yates so the schedule can be replayed on another machine.
export function scheduler(seed) {
  return items=>{
    const a=[...items];
    for(let i=a.length-1;i>0;i--) {
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      const j=Math.floor(seed/4294967296*(i+1));
      [a[i],a[j]]=[a[j],a[i]];
    }
    return a;
  };
}
