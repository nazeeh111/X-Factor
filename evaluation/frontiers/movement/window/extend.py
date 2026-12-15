"""Run one generator or reverse verification under a fixed process CPU ceiling."""
from hashlib import sha256
from pathlib import Path
import json
import resource
import subprocess
import sys
from time import monotonic


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def run(folder,role,limit,threads):
    folder=Path(folder)
    folder.mkdir(exist_ok=True)
    certificate=folder/"joined.tree"
    if role=="generate":
        command=["./pieces","input.txt","37","12",str(threads),str(folder)]
    elif role=="verify":
        command=["./ver0","input.txt","37",str(certificate)]
    else:
        raise ValueError("Action")
    if digest("input.txt")!="43d24cd53512be6b0c575b98a655fa2a7410b80474bcd308b56e5e412208cd36":
        raise ValueError("Different input")
    files=["input.txt","gen0.cpp","ver0.cpp","chunks.cpp","cut.cpp",command[0]]
    pins={p:digest(p) for p in files}
    binding=folder/(role+".json")
    if binding.exists():
        if json.loads(binding.read_bytes())!=pins:raise ValueError("Different implementation")
    else:
        binding.write_text(json.dumps(pins,sort_keys=True)+"\n")
    def restrict():
        resource.setrlimit(resource.RLIMIT_CPU,(limit,limit))
    def cpu():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    tag=role+"-"+str(len(list(folder.glob(role+"-*.log"))))
    start=monotonic()
    first=cpu()
    with (folder/(tag+".log")).open("xb") as out:
        p=subprocess.run(command,stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,preexec_fn=restrict)
    record=dict(tag=tag,command=command,exit=p.returncode,cpu=round(cpu()-first,6),
                elapsed=round(monotonic()-start,6),cap=limit,completed=len(list(folder.glob("[0-9]*.tree"))))
    if certificate.exists():record.update(digest=digest(certificate),size=certificate.stat().st_size)
    with (folder/"meter.jsonl").open("a") as log:
        print(json.dumps(record),file=log)
    print(json.dumps(record),flush=True)
    p.check_returncode()
    if record["cpu"]>limit or not certificate.is_file():
        raise RuntimeError("Not completed under the limit")


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
