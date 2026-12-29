"""Measure only the named subprocess and record its wall time outside the guest suite."""
import json,os,subprocess,sys,time
start=time.perf_counter_ns()
subprocess.run(sys.argv[2:],check=True)
ms=(time.perf_counter_ns()-start)/1e6
with open(os.environ['BUILD_LOG'],'a') as f:
    f.write(json.dumps({'step':sys.argv[1],'ms':ms})+'\n')
