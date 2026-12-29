"""Time a process from outside, then use each host's monotonic clock for work inside."""
import datetime, hashlib, itertools, json, math, os, platform, random, subprocess, sys, time
from pathlib import Path

PHASE, DIRECTORY, *OPTIONS = sys.argv[1:]
OUT = Path(DIRECTORY)
TOTAL = {8:202595, 96:1099422}
PATHS = ['frame','row','pixel']
MODULES = [lang+'-'+profile for profile in ('checked','wrapping')
           for lang in ('rust','rattle','blood')]

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def runner(rt, module, mode):
    prefix = ['node','runners/node.mjs'] if rt=='node' else ['.engines/bin/'+rt]
    return prefix + [str(Path(config['source'])/(module+'.wasm')),mode]

def environment(engines):
    cpu = platform.processor()
    if Path('/proc/cpuinfo').exists():
        cpu = next((l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines()
                    if l.startswith('model name')),cpu)
    elif sys.platform=='darwin':
        cpu = subprocess.getoutput('sysctl -n machdep.cpu.brand_string')
    host = dict(cpu=cpu, system=platform.system(), release=platform.release(),
                arch=platform.machine(),python=platform.python_version(),
                logical_cpus=os.cpu_count(),runtimes={})
    for rt in engines:
        if rt=='node':
            node = json.loads(subprocess.check_output(['node','-p','JSON.stringify(process.versions)']))
            host['runtimes'][rt] = dict(version=node['node'],v8=node['v8'],script=digest('runners/node.mjs'))
        else:
            exe = '.engines/bin/'+rt
            require(Path(exe+'.version').is_file(),'Run ./setup.sh '+rt)
            version,sha = Path(exe+'.version').read_text().splitlines()
            host['runtimes'][rt] = dict(version=version,archive_sha256=sha,executable=digest(exe))
            host['cc'] = subprocess.check_output(['cc','--version'],text=True).splitlines()[0]
    return host

def validate():
    manifest = {Path(p).stem:h for h,p in (l.split() for l in Path('modules/SHA256SUMS').read_text().splitlines())}
    for name in MODULES:
        path = Path(config['source'])/(name+'.wasm')
        sha = digest(path)
        if config['source']=='modules':
            require(manifest[name]==sha,'Hash mismatch for '+name)
        config['modules'][name]=dict(sha256=sha,raw=path.stat().st_size,bundled=manifest[name]==sha)
    for rt in config['engines']:
        for name in MODULES:
            result = subprocess.check_output(runner(rt,name,'check'),text=True,timeout=90)
            require(result.splitlines()[-1]=='OK','Incorrect '+rt+' '+name)
        print(rt,'passed every pixel, row and frame at caps 8 and 96',flush=True)
    (OUT/'config.json').write_text(json.dumps(config,indent=2)+'\n')

def trial(rt, name, mode, block):
    cmd = runner(rt,name,mode)
    start = time.perf_counter_ns()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stdin=subprocess.PIPE,bufsize=-1) as proc:
        line = proc.stdout.readline()
        elapsed = (time.perf_counter_ns()-start)/1e6
        require(len(line.split())==5,'No initial result from '+rt+' '+name)
        total,init,compile_ms,inst,first = line.split()
        require(int(total)==TOTAL[96],'Initial result mismatch')
        meta = dict(runtime=rt,module=name,block=block)
        if mode=='cold':
            record = dict(meta,wall=elapsed,engine=None if init==b'na' else float(init),
                          compile=float(compile_ms),instantiate=float(inst),first=float(first))
            record['from_bytes']=record['compile']+record['instantiate']+record['first']
            emit(record)
        else:
            # All six cases in this block use the same instance. Exclude pipe I/O from host timings.
            cases = list(itertools.product(range(3),TOTAL))
            batch = config['batch']
            for i in range(-config['warmups'],config['rounds']):
                rng.shuffle(cases)
                for path,cap in cases:
                    proc.stdin.write(f'{path} {cap} {batch}\n'.encode())
                    proc.stdin.flush()
                    answer,ms = proc.stdout.readline().split()
                    require(int(answer)==TOTAL[cap]*batch,'Timed checksum mismatch')
                    require(math.isfinite(float(ms)) and float(ms)>0,'Invalid duration')
                    if i>=0:
                        emit(dict(meta,round=i,path=PATHS[path],limit=cap,ms=float(ms)))
        proc.stdin.close()
        require(proc.wait(timeout=30)==0,'Worker failed')

def emit(data):
    sink.write(json.dumps(data,separators=(',',':'))+'\n')

if PHASE=='check':
    source,mode,seed,*engines=OPTIONS
    quick=mode=='quick'
    config=dict(created=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=source,mode=mode,
                seed=int(seed),engines=engines,host=environment(engines),modules={},
                cold_runs=2 if quick else 21,blocks=1 if quick else 3,rounds=3 if quick else 11,
                warmups=1 if quick else 4,batch=1 if quick else 3,
                limits=list(TOTAL),paths=PATHS,units='milliseconds',cold_limit=96)
    validate()
else:
    config=json.loads((OUT/'config.json').read_text())
    require(PHASE in ('cold','warm'),'Invalid phase')
    for name,info in config['modules'].items():
        require(digest(Path(config['source'])/(name+'.wasm'))==info['sha256'],'Module changed')
    rng=random.Random(config['seed']+(PHASE=='warm'))
    order=list(itertools.product(config['engines'],MODULES))
    count=config['cold_runs' if PHASE=='cold' else 'blocks']
    with (OUT/(PHASE+'.jsonl')).open('x') as sink:
        for i in range(count):
            rng.shuffle(order)
            for rt,name in order:
                trial(rt,name,PHASE,i)
            sink.flush()
            print(PHASE, i+1,'/',count,flush=True)
