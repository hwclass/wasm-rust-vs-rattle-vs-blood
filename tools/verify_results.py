"""Audit the two published runs using only Python's standard library."""
import csv, hashlib, json, math, statistics
from collections import defaultdict
from pathlib import Path

def check(test, message):
    if not test: raise ValueError(message)

def read(path):
    return json.loads(path.read_text())

def samples(file):
    return list(map(json.loads,file.read_text().splitlines()))

def matches(values, median, p95):
    check(statistics.median(values)==median,'median mismatch')
    check(sorted(values)[math.ceil(.95*len(values))-1]==p95,'p95 mismatch')

runs=[]
for n in [1,2]:
    base=Path('results')/f'run-{n}'
    cfg=read(base/'config.json')
    check(cfg['seed']==[4137,9271][n-1],'seed mismatch')
    check(cfg['mode']=='full' and cfg['batch']==3 and cfg['warmups']==4,'protocol mismatch')
    for name,details in cfg['modules'].items():
        raw=Path('modules',name+'.wasm').read_bytes()
        check(hashlib.sha256(raw).hexdigest()==details['sha256'],'module hash')
    cold=defaultdict(dict)
    warm=defaultdict(dict)
    for x in samples(base/'cold.jsonl'):
        pair=x['runtime'],x['module']
        check(x['block'] not in cold[pair],'duplicate cold launch')
        check(x['from_bytes']==x['compile']+x['instantiate']+x['first'],'interval sum')
        cold[pair][x['block']]=x
    for x in samples(base/'warm.jsonl'):
        case=x['runtime'],x['module'],x['limit'],x['path']
        key=x['block'],x['round']
        check(key not in warm[case],'duplicate warm sample')
        warm[case][key]=x['ms']
    data=read(base/'summary.json')
    with (base/'summary.csv').open() as f: rows=list(csv.DictReader(f))
    check(len(data)==len(rows)==len(warm)==108 and len(cold)==18,'case count')
    seen=set()
    for d,row in zip(data,rows):
        case=d['runtime'],d['module'],d['limit'],d['path']
        check(case not in seen,'duplicate summary')
        seen.add(case)
        check(all(row[k]==('' if v is None else str(v)) for k,v in d.items()),'CSV mismatch')
        launches=cold[case[:2]]
        check(set(launches)==set(range(21)),'missing launch')
        check(set(warm[case])=={(b,r) for b in range(3) for r in range(11)},'missing warm sample')
        matches(list(warm[case].values()),d['warm_ms'],d['warm_p95_ms'])
        matches([x['wall'] for x in launches.values()],d['cold_wall_ms'],d['cold_wall_p95_ms'])
        for interval in ('compile','instantiate','first','from_bytes'):
            check(statistics.median(x[interval] for x in launches.values())==d['cold_'+interval+'_ms'],'component mismatch')
    runs.append(data)
    print('Verified',base,'with 378 launches and 3,564 warm samples')
readme=Path('README.md').read_text()
for d,e in zip(*runs):
    if d['path']=='frame' and d['limit']==96 and d['module'].endswith('wrapping'):
        lang=d['module'].split('-')[0].title()
        rt={'node':'Node.js','wasmtime':'Wasmtime','wasmer':'Wasmer'}[d['runtime']]
        values=[lang+('*' if lang=='Rattle' else ''),rt]
        values.extend(f'{d[k]:.2f} / {e[k]:.2f}' for k in ['cold_wall_ms','cold_from_bytes_ms','warm_ms'])
        check('| '+' | '.join(values)+' |' in readme,'README mismatch '+str(values))
check(len(read(Path('results/memory.json')))==90,'memory probe count')
print('Verified README comparison and memory probe count')
