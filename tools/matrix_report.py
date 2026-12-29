"""Regenerate the tables, machine-readable summary and plots from raw observations."""
import csv, json, math, sys
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

root=Path(sys.argv[1])
cfg=json.loads((root/'config.json').read_text())
engines=cfg['engines']
modules=list(cfg['modules'])
labels={'wasmtime':'Wasmtime','wasmer':'Wasmer','node':'Node.js'}
colors={'wasmtime':'#70dfc3','wasmer':'#ffc879','node':'#91bcff'}
cold=defaultdict(list)
warm=defaultdict(list)
seen=set()
for phase in ['cold','warm']:
    for line in (root/(phase+'.jsonl')).read_text().splitlines():
        d=json.loads(line)
        k=(d['runtime'],d['module'])
        if k[0] not in engines or k[1] not in modules: raise ValueError('Unrecognized label')
        if phase=='cold':
            key=(phase,k,d['block'])
            cold[k].append(d)
        else:
            k+=(d['limit'],d['path'])
            key=(phase,k,d['block'],d['round'])
            warm[k].append(d['ms'])
        if key in seen: raise ValueError('Duplicate sample')
        seen.add(key)
def percentile(values,p):
    if not values or any(not math.isfinite(x) or x<0 for x in values):
        raise ValueError('Invalid sample')
    return sorted(values)[math.ceil(p*len(values))-1]
def med(xs): return percentile(xs,.5)
def tail(xs): return percentile(xs,.95)
def f(x): return 'n/a' if x is None else f'{x:.3f}'
def table(head,rows):
    return '\n| '+' | '.join(head)+' |\n|---|---|'+'---:|'*(len(head)-2)+'\n'+''.join(
        '| '+' | '.join([labels[row[0]],row[1]]+[f(v) for v in row[2:]])+' |\n' for row in rows)
startrows=[]
rows=[]
for rt in engines:
    for mod in modules:
        samples=cold[rt,mod]
        if len(samples)!=cfg['cold_runs']: raise ValueError('Incomplete cold measurements')
        data={k:med([s[k] for s in samples]) if samples[0][k]!=None else None
              for k in ['wall','engine','compile','instantiate','first','from_bytes']}
        data['wall_p95']=tail([s['wall'] for s in samples])
        startrows.append([rt,mod]+[data[k] for k in ('wall','wall_p95','engine','compile','instantiate','first','from_bytes')])
        for cap in cfg['limits']:
            for path in cfg['paths']:
                x=warm[rt,mod,cap,path]
                if len(x)!=cfg['rounds']*cfg['blocks']: raise ValueError('Incomplete warm measurements')
                rows.append(dict(runtime=rt,module=mod,limit=cap,path=path,warm_ms=med(x),
                    warm_p95_ms=tail(x),mpixels_s=40.96/med(x),**{'cold_'+k+'_ms':v for k,v in data.items()},
                    raw_bytes=cfg['modules'][mod]['raw'],sha256=cfg['modules'][mod]['sha256']))
if len(warm)!=len(rows):raise ValueError('Unexpected case')
with (root/'summary.csv').open('w',newline='') as file:
    writer=csv.DictWriter(file,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
(root/'summary.json').write_text(json.dumps(rows,indent=2)+'\n')
versions=' · '.join(labels[r]+' '+cfg['host']['runtimes'][r]['version'] for r in engines)
md=f"""# Runtime measurements

{versions}

{cfg['host']['cpu']} · {cfg['host']['system']} {cfg['host']['arch']} · {cfg['mode']} run · Seed {cfg['seed']}

[Configuration](config.json) · [Raw startup](cold.jsonl) · [Raw sustained](warm.jsonl) · [CSV](summary.csv) · [JSON](summary.json)

## Cold startup

One fresh child per observation. {cfg['cold_runs']} observations per pair. Milliseconds, median except where marked. Wall time ends when the parent receives the first result. Engine includes native store setup. V8 starts with Node. The from-bytes interval adds compile, instantiate and first call for each observation before taking the median. Launch, file I/O and native engine creation are outside that interval. Column medians need not add up.

![Cold startup](cold.svg)
"""
md+=table(['Host','Module','Wall','Wall p95','Engine','Compile','Init','First call','From bytes'],startrows)
md+=f"""
## Sustained execution

Each case includes {cfg['blocks']} processes × {cfg['rounds']} samples × {cfg['batch']} images. Warmup rounds per case per process total {cfg['warmups']}. Timings include host loops and aggregation. Every cell reports milliseconds per whole image. MP/s uses the single-call median.

![Warm timings](warm.svg)
"""
for cap in cfg['limits']:
    cells=[]
    for rt in engines:
        for mod in modules:
            values=[rt,mod]
            for path in cfg['paths']:
                xs=warm[rt,mod,cap,path]
                values.extend([med(xs),tail(xs)])
            cells.append(values+[40.96/values[2]])
    md+=f'\n### Iteration cap {cap}\n'
    md+=table(['Host','Module','Frame','p95','Row','p95','Pixel','p95','MP/s'],cells)
md+='\nRattle uses an unofficial LLVM backend without proof checking. Blood is pre-alpha. The native C and Node JavaScript call paths differ.\n'
(root/'measurements.md').write_text(md)
def chart(phase):
    launch=phase=='cold'
    title='Time to the first result' if launch else 'Time per image after warmup'
    subtitle=('Fresh process to first response' if launch else 'Reused instance, one call per image')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="758" viewBox="0 0 1200 758" role="img" aria-label="'+title+'">',
         '<rect width="1200" height="758" fill="#0e2235"/>']
    def text(x,y,s,size=21,c='#f7fbff',weight=500,align='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="DejaVu Sans, sans-serif" fill="{c}" font-size="{size}" font-weight="{weight}">{escape(str(s))}</text>')
    muted='#bbcfdf'
    text(46,49,'WASM CROSSINGS    /    02',18,'#70dfc3',700)
    text(1154,49,'MANDELBROT     /     256 × 160     /     CAP 96',17,muted,600,'end')
    text(44,116,title,49,'white',700)
    text(46,160,subtitle+'   ·   Median milliseconds   ·   Lower is better',24,muted)
    values={(r['runtime'],r['module']):r['cold_wall_ms' if launch else 'warm_ms']
            for r in rows if r['limit']==96 and r['path']=='frame'}
    peak=max(values.values())
    step=920/len(engines)
    for j,r in enumerate(engines):text(246+j*step,221,labels[r],25,colors[r],700)
    for g in range(2):
        y0=249+193*g
        svg.append(f'<path d="M46 {y0}H1154" stroke="#426074"/>')
        text(46,y0+31,['CHECKED','WRAPPING'][g],17,muted,700)
        for i,m in enumerate(modules[g*3:g*3+3]):
            y=y0+71+i*45
            text(46,y,m.split('-')[0].title()+('*' if i==1 else ''),23,'white',600)
            for j,r in enumerate(engines):
                x=246+j*step
                value=values[r,m]
                for width,color in [(step-132,'#243e56'),((step-132)*value/peak,colors[r])]:
                    svg.append(f'<rect x="{x}" y="{y-17}" width="{width:.2f}" height="17" rx="4" fill="{color}"/>')
                text(x+step-35,y,f'{value:.2f}' if launch else f'{value:.3f}',21,'white',600,'end')
    svg.append('<path d="M46 637H1154" stroke="#426074"/>')
    text(46,677,versions+'   ·   '+cfg['host']['arch']+'   ·   '+cfg['mode']+' run',20,muted)
    text(46,716,'* Unofficial Rattle backend, proofs off. Blood is pre-alpha. Native C hosts and Node use different APIs.',18,muted)
    (root/(phase+'.svg')).write_text(''.join(svg)+'</svg>\n')
chart('cold')
chart('warm')
print('Median ms at cap 96, one call per image')
print('Host        Module              Launch    From bytes   Sustained')
for r in rows:
    if r['limit']==96 and r['path']=='frame':
        print(f"{r['runtime']:11} {r['module']:17} {r['cold_wall_ms']:8.3f} {r['cold_from_bytes_ms']:12.3f} {r['warm_ms']:11.3f}")
print('Report saved in',root/'measurements.md')
