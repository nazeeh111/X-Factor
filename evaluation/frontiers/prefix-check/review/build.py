"""Build the local C++ tests and keep only sources and measurements."""
import json, hashlib, os, pathlib, resource, subprocess, tempfile, time
out = pathlib.Path(__file__).resolve().parent
project = out.parents[3]
ins = project / 'evaluation/frontiers/prefix/review/code'
for item in json.loads((out/'manifest.txt').read_bytes())["files"]:
    path = project/item["path"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"], path
resource.setrlimit(resource.RLIMIT_CPU,(30,35))
def timed(argv, **kw):
    def cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    t,c = time.monotonic(),cpu()
    try:
        subprocess.run(argv,check=True,**kw)
    finally:
        print('Child CPU seconds',round(cpu()-c,4),'wall seconds',round(time.monotonic()-t,4),flush=True)
env = dict(os.environ,TMPDIR=str(out),CLANG_MODULE_CACHE_PATH=str(out))
cc = env.get("CXX","c++")
timed([cc,"--version"],env=env)
for source in ("simple.cpp","screen.cpp"):
    print(source,flush=True)
    with tempfile.NamedTemporaryFile(dir=out,delete=False) as f:
        exe = pathlib.Path(f.name)
    try:
        timed([cc,"-std=c++17","-O2","-I",str(ins),str(out/source),"-o",str(exe)],env=env)
        with (out/"path-cases.txt").open("rb") as cases:
            timed([str(exe),str(out/"edge-cases.txt")],stdin=cases,cwd=out,env=env)
    finally:
        exe.unlink(missing_ok=True)
