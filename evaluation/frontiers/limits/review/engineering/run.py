"""Build and measure a single-threaded C++ check. Call from engineering/."""
from pathlib import Path
import subprocess,sys,tempfile,os,resource,time
def run(argv,**kwargs):
    start = time.perf_counter()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    result = subprocess.run(argv,check=False,**kwargs)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    print(f'{source.stem if len(argv)==1 else argv[0]} wall={time.perf_counter()-start:.4f} user={after.ru_utime-before.ru_utime:.4f} sys={after.ru_stime-before.ru_stime:.4f}', flush=True)
    if result.returncode:
        raise SystemExit(f'Process returned {result.returncode}')
source = Path('output') / sys.argv[1]
assert source.name in ['direct.cpp','filter.cpp','radius.cpp']
resource.setrlimit(resource.RLIMIT_CPU,(20,21))
with tempfile.NamedTemporaryFile(dir='output',prefix=source.stem+'-') as temp:
    exe = temp.name
    run(['c++','-std=c++17','-O3','-Wall','-Wextra','-fno-modules',str(source),'-o',exe],
        env=dict(os.environ,TMPDIR=os.path.abspath('output')))
    with open('ports.txt','rb') as data:
        run([exe],stdin=data)
