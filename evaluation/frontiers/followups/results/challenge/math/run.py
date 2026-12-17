"""Run only the named independent local calculations. All children serial."""
import hashlib, pathlib, resource, subprocess, sys, tempfile, time, os
from pathlib import Path
root=Path(__file__).resolve().parent
tasks=('boxes','labels','slack','raw16','nearby','patterns','polygons','census','small','scales')
start=time.monotonic()
def cpu():
    return sum(sum(resource.getrusage(w)[:2]) for w in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN))
def limit():
    resource.setrlimit(resource.RLIMIT_CPU,(max(1,int(1020-cpu())),max(2,int(1021-cpu()))))
def run(cmd,wd,output):
    subprocess.run(cmd,check=True,cwd=wd,stdout=output,preexec_fn=limit,env={**os.environ,"TMPDIR":str(wd),"OMP_NUM_THREADS":"1"})
for target in sys.argv[1:] or tasks:
    assert target in tasks
    t=time.monotonic()
    u=cpu()
    with tempfile.TemporaryDirectory() as td, (root/(target+'.txt')).open('w') as out:
        wd=Path(td)
        if (root/(target+'.cpp')).exists():
            run(['c++','-std=c++17','-O3',str(root/(target+'.cpp')),'-o',str(wd/'a')],wd,None)
            run([str(wd/'a')],wd,out)
        else:
            run([sys.executable,'-IBS',str(root/(target+'.py'))],wd,out)
        if (wd/'pairs').is_file():
            print("per-triple SHA256",hashlib.sha256((wd/'pairs').read_bytes()).hexdigest(),file=out)
    print(f'{target} cpu={cpu()-u:.3f}s elapsed={time.monotonic()-t:.3f}s',flush=True)
print(f'overall cpu={cpu():.3f}s elapsed={time.monotonic()-start:.3f}s')
