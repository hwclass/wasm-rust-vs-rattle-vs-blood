"""Build a shareable, self-contained graphic from a matrix report."""
import json,sys
from pathlib import Path
from xml.sax.saxutils import escape
root=Path(sys.argv[1])
cfg=json.loads((root/'config.json').read_text())
rows=json.loads((root/'summary.json').read_text())
runtimes=['wasmtime','wasmer','node']
assert cfg['engines']==runtimes
ink='#f6f8fa'
muted='#bacbdc'
colors=['#74debf','#ffc676','#89b9ff']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="960" viewBox="0 0 1200 960" role="img" aria-label="Launch and sustained performance for three wrapping Wasm builds"><rect width="1200" height="960" fill="#0e2235"/>']
def text(x,y,s,size=22,c=ink,b=500,a='start'):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{b}" fill="{c}" text-anchor="{a}">{escape(s)}</text>')
def rule(y):
    svg.append(f'<path d="M46 {y}H1154" stroke="#415871"/>')
text(46,54,'WASM CROSSINGS    /    02',19,colors[0],700)
text(1154,54,'RUST    /    RATTLE*    /    BLOOD',18,muted,600,'end')
text(44,134,'What does the first call cost?',52,ink,700)
text(46,181,'Same Wasm files, three hosts. Medians in milliseconds. Lower is better.',26,muted)
text(46,247,'HOST',17,muted,700)
text(266,247,'LAUNCH TO FIRST RESULT',18,ink,700)
text(764,247,'SUSTAINED EXECUTION',18,ink,700)
text(266,277,'Fresh process   ·   0 to 80 ms',18,muted)
text(764,277,'Reused instance   ·   0 to 5 ms',18,muted)
for i,lang in enumerate(['Rust','Rattle','Blood']):
    y0=300+162*i
    rule(y0)
    text(46,y0+29,lang.upper()+('*' if i==1 else ''),18,muted,700)
    for j,rt in enumerate(runtimes):
        y=y0+64+39*j
        text(46,y,['Wasmtime','Wasmer','Node.js'][j],22,ink,600)
        d=next(r for r in rows if r['module']==lang.lower()+'-wrapping' and r['runtime']==rt and r['limit']==96 and r['path']=='frame')
        for key,x,width,scale in [('cold_wall_ms',266,326,80),('warm_ms',764,292,5)]:
            v=d[key]
            if v>scale:raise ValueError('Update the fixed scale before plotting a new host')
            for w,c in ((width,'#233e54'),(width*v/scale,colors[j])):
                svg.append(f'<rect x="{x}" y="{y-16}" width="{w:.2f}" height="16" rx="3" fill="{c}"/>')
            text(x+width+94,y,f'{v:.2f}',22,ink,700,'end')
rule(798)
text(46,840,'256 × 160 Mandelbrot   ·   Cap 96   ·   Wrapping arithmetic   ·   One call per image',21)
text(46,879,'Linux x64   ·   Wasmtime 52.0.1 and Wasmer 7.6.0 via C   ·   Node 24.24.0 via JavaScript',19,muted)
text(46,916,'* Unofficial Rattle backend without proofs. Blood is pre-alpha. Run 1 on a shared AMD EPYC host.',18,muted)
(root/'overview.svg').write_text(''.join(svg)+'</svg>\n')
