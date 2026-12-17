"""Measure one depth at a time. Count only depths passing their own separate verification."""
import hashlib,json,resource,subprocess,sys,time
from pathlib import Path

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def job(task,q,limit):
    cmd=["./"+task,str(q),str(q)]
    if task=="prove":
        cmd.append("1000000")
    cert=Path(str(q)+".proof")
    if task=="prove" and cert.exists():raise FileExistsError(cert)
    log=Path(f"{task}-{q}.txt")
    def restricted():
        resource.setrlimit(resource.RLIMIT_CPU,(limit,limit))
    def used():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    with log.open("xb") as out:
        start=time.monotonic()
        before=used()
        r=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,preexec_fn=restricted)
    result=dict(q=q,task=task,argv=cmd,cap=limit,cpu=round(used()-before,6),
                elapsed=round(time.monotonic()-start,6),exit=r.returncode,source=digest(task+".cpp"))
    if cert.is_file():
        result.update(proof=digest(cert),size=cert.stat().st_size)
    with Path("times.jsonl").open("a") as f:print(json.dumps(result),file=f)
    print(q,task,result["cpu"],result["exit"],flush=True)
    r.check_returncode()
    if result["cpu"]>limit:raise ValueError("Exceeded budget")
    return result["proof"]

a,b=map(int,sys.argv[1:])
for q in range(a,b+1):
    cert=job("prove",q,480)
    if job("verify",q,240)!=cert:raise ValueError("Changed proof")
