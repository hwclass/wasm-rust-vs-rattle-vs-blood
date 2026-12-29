"""Separate Linux memory probes to avoid sampling during timed runs."""
import hashlib,json,platform,random,statistics,subprocess,sys
from pathlib import Path
if platform.system()!='Linux':sys.exit('This probe needs Linux /proc.')
root=Path(sys.argv[1])
root.mkdir(exist_ok=True,parents=True)
plan=[]
for line in Path('modules/SHA256SUMS').read_text().splitlines():
    sha,path=line.split()
    if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=sha:sys.exit('Hash mismatch')
    for rt in ['wasmtime','wasmer','node']:plan.append((rt,path))
rng=random.Random(4137)
records=[]
for trial in range(5):
    rng.shuffle(plan)
    for rt,path in plan:
        cmd=['node','runners/node.mjs'] if rt=='node' else ['.engines/bin/'+rt]
        with subprocess.Popen(cmd+[path,'warm'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
            if p.stdout.readline().split()[0]!=b'1099422':sys.exit('First frame failed')
            p.stdin.write(b'0 96 30\n')
            p.stdin.flush()
            if int(p.stdout.readline().split()[0])!=30*1099422:sys.exit('Checksum failed')
            fields={s.split(':')[0]:int(s.split()[1]) for s in Path(f'/proc/{p.pid}/status').read_text().splitlines()
                    if s.startswith(('VmHWM:','VmRSS:'))}
            records.append(dict(host=rt,module=Path(path).stem,trial=trial,**fields))
            p.stdin.close()
            if p.wait()!=0:sys.exit('Child failed')
(root/'memory.json').write_text(json.dumps(records,indent=2)+'\n')
out=['# Process memory on Linux','','Median of five fresh processes. Each probe reads /proc/PID/status after 31 frames at cap 96. RSS includes the host, shared libraries, JIT code and guest memory. HWM is the peak recorded up to this point. These counters can be approximate. The measurement runs separately from the timed suite.','','| Runtime | Module | RSS MiB | Peak MiB |','|---|---|---:|---:|']
for rt,path in sorted(plan):
    mod=Path(path).stem
    subset=[r for r in records if r['host']==rt and r['module']==mod]
    rss,hwm=[statistics.median(r[k] for r in subset)/1024 for k in ['VmRSS','VmHWM']]
    out.append(f'| {rt} | {mod} | {rss:.2f} | {hwm:.2f} |')
(root/'memory.md').write_text('\n'.join(out)+'\n')
print('Saved',root/'memory.md')
