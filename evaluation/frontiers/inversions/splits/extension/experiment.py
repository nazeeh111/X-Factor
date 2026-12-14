from pathlib import Path
import sys, resource, subprocess, time, json, hashlib, math, os

def used():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime


def run(label,args,cap):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU,(cap,cap+1))
    with Path(label+".log").open("xb") as f:
        then = time.monotonic()
        cpu=used()
        result = subprocess.run(list(map(str,args)),preexec_fn=limit,stdout=f,stderr=subprocess.STDOUT)
        receipt=dict(label=label,command=args,cap=cap,status=result.returncode,elapsed=time.monotonic()-then,cpu=used()-cpu)
    with open("times.jsonl","a") as log:
        print(json.dumps(receipt),file=log)
    print(label,result.returncode,receipt["cpu"],receipt["elapsed"],flush=True)
    return result.returncode


def block(n,policy,stamp,cap):
    p=f"B{n}-{stamp}-{policy}"
    name=p+".tree"
    cpu=used()
    if run("gen-"+p,["./try","input.txt",n,name,policy],cap)!=0:
        print("Incomplete",p,flush=True)
        return
    remaining=max(0,math.floor(cap-used()+cpu))
    digest=hashlib.sha256(Path(name).read_bytes()).hexdigest()
    if remaining and run("verify-"+p,["./ref","input.txt",n,name],remaining)==0:
        print("Closed",p,digest,"total CPU",used()-cpu,flush=True)
    else:print("Unchecked",p,flush=True)


if __name__=="__main__":
    if sys.argv[1]=="build":
        for src,out in [("trial-bound.cpp","try"),("trial-check.cpp","ref")]:
            if run("build-"+out,["c++","-std=c++17","-O3","-Wall","-Wextra","-Werror",src,"-o",out],120):
                raise SystemExit(1)
    else:
        _,n,stamp,cap,*policies=sys.argv
        for policy in policies:
            block(int(n),int(policy),stamp,int(cap))
