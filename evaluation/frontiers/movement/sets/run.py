"""Record CPU and wall clocks, refuse to replace a partial result."""
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))


def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_stime+r.ru_utime


def call(tag,argv,tree=None):
    out=Path(tag+".log")
    before=cpu()
    start=time.monotonic()
    with out.open("xb") as f:
        r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT)
    row=dict(name=tag,cmd=argv,cpu=round(cpu()-before,6),elapsed=round(time.monotonic()-start,6),exit=r.returncode)
    if tree is not None and Path(tree).is_file():
        b=Path(tree).read_bytes()
        row.update(size=len(b),digest=sha256(b).hexdigest())
    with Path("costs.jsonl").open("a") as f:
        print(json.dumps(row),file=f)
    print(json.dumps(row),flush=True)
    r.check_returncode()


def run(mode):
    import build
    if mode in ("gen","ver"):
        for method in range(3):
            base=mode+str(method)
            if method:
                text=(build.generate if mode=="gen" else build.verify)(method==2)
                Path(base+".cpp").write_text(text)
            call("build-"+base,["c++","-std=c++17","-O3","-DNDEBUG",base+".cpp","-o",base])
    else:
        name,B,seq=mode.split(":")
        for i,x in enumerate(seq):
            tree="b"+B+"-"+str(i)+"-"+x+".tree"
            call(name+B+"-"+str(i)+"-"+x,["./"+name+x,"input.txt",B,tree],tree)


if __name__=="__main__":
    for job in sys.argv[1:]:
        run(job)
