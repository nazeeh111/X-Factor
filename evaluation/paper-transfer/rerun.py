"""Run a previously reviewed scientific program on a fresh copy of one input."""
from hashlib import sha256
import json
import math
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic

LIMIT=32768
CPU=30


def unique(fields):
    obj=dict(fields)
    if len(obj)!=len(fields):
        raise ValueError("Duplicate output key")
    return obj


def finite(text):
    number=float(text)
    if not math.isfinite(number):
        raise ValueError("Nonfinite output")
    return number


def decode(raw):
    if not raw or len(raw)>LIMIT:
        return None
    try:
        obj=json.loads(raw.decode("utf-8"),object_pairs_hook=unique,parse_float=finite,parse_constant=finite)
        return obj if type(obj) is dict and obj else None
    except (UnicodeError,ValueError,OverflowError,RecursionError):
        return None


def identical(x,y):
    """Require the same decoded JSON object, comparing types even in nested arrays."""
    if type(x) is not type(y):
        return False
    if type(x) is dict:
        return x.keys()==y.keys() and all(identical(a,y[k]) for k,a in x.items())
    if type(x) is list:
        return len(x)==len(y) and all(identical(a,b) for a,b in zip(x,y))
    return x==y


def bounded():
    resource.setrlimit(resource.RLIMIT_CPU,(CPU,CPU))


def run(program, question, inputs, review):
    if not program or review.get("safe_to_replay") is not True or (
            sha256(program).hexdigest()!=review.get("reviewed_sha256")):
        raise ValueError("Program not cleared for replay")
    def summarize(file):
        file.seek(0)
        total=0
        h=sha256()
        for chunk in iter(lambda:file.read(65536),b""):
            total+=len(chunk)
            h.update(chunk)
        return total,h.hexdigest()
    with TemporaryDirectory() as tmp,TemporaryFile() as output,TemporaryFile() as errors:
        folder=Path(tmp)
        (folder/"evidence").mkdir()
        files={"evidence/solve.py":program,"question.txt":question,"input.json":inputs}
        for name,raw in files.items():
            (folder/name).write_bytes(raw)
        start=monotonic()
        used=resource.getrusage(resource.RUSAGE_CHILDREN)
        try:
            result=subprocess.run([sys.executable,"-IBS","evidence/solve.py"],cwd=folder,
                                  stdin=subprocess.DEVNULL,stdout=output,stderr=errors,
                                  env=dict(LC_ALL="C",HOME=tmp,TMPDIR=tmp,OMP_NUM_THREADS="1",
                                           OPENBLAS_NUM_THREADS="1"),timeout=900,preexec_fn=bounded)
            status=result.returncode
        except subprocess.TimeoutExpired:
            status=124
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu=after.ru_utime+after.ru_stime-used.ru_utime-used.ru_stime
        elapsed=monotonic()-start
        changed=any(not (folder/n).is_file() or (folder/n).is_symlink()
                    or (folder/n).read_bytes()!=raw for n,raw in files.items())
        n,sha=summarize(output)
        size,err=summarize(errors)
        output.seek(0)
        return dict(exit=status,cpu_s=cpu,wall_s=elapsed,changed=changed,
                    stderr_bytes=size,stderr_sha256=err,output_bytes=n,output_sha256=sha,
                    output=output.read(n).hex() if n<=LIMIT else None)


def eligible(row):
    return (row["exit"]==0 and 0<=row["cpu_s"]<=CPU and row["changed"] is False and
            0<row["output_bytes"]<=LIMIT)


def controls():
    def need(ok):
        if not ok:
            raise ValueError("Replay self-test")
    correct=decode(b'{"a":[1,1.0,true]}')
    need(identical(correct,{"a":[1,1.,True]}))
    for item in ({"a":[True,1.,True]},{"a":[1.,1.,True]},{"a":[1,1,True]}):
        need(not identical(correct,item))
    for raw in (b"{}",b"[]",b'{"a":0,"a":1}',b'{"x":NaN}',b'{"p":1e10000}',b" "*LIMIT+b"{}"):
        need(decode(raw) is None)
    code=b'print(open("input.json").read())'
    reviewed=dict(safe_to_replay=True,reviewed_sha256=sha256(code).hexdigest())
    for altered in (dict(reviewed,safe_to_replay=1),dict(reviewed,reviewed_sha256="0"*64)):
        try:
            run(code,b"question",b"{}",altered)
        except ValueError:
            continue
        raise ValueError("Unreviewed replay")
    passed=run(code,b"question",b'{"x":5}',reviewed)
    need(eligible(passed) and decode(bytes.fromhex(passed["output"]))=={"x":5})
    for row in (dict(passed,changed=True),dict(passed,cpu_s=30.01),dict(passed,exit=2),
                dict(passed,output_bytes=LIMIT+1)):
        need(not eligible(row))
    print("Checked type-sensitive comparison, output limits, approval and input replay.")


if __name__=="__main__":
    controls()
