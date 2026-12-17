"""Rebuild the three pretrial reviews and verify the numerical starting points."""
from hashlib import sha256
import json
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE=Path(__file__).resolve().parent
SEALS={
    "math": "e0f1d83043fcf742bb7a2d0e7d4906179d0c8b11cd0e6416c542ec32699cbb02",
    "physics": "58908bbf4c1327e409ca135f87dce38e5a0fbf4c57c3110d5f3831e2f55fd482",
    "engineering": "35e2d54af70abaf847e5e0c29a9e1a8ce36f9566e5014c1ba3fbc1daf0f041ab"
}


def require(ok,label):
    if not ok:
        raise ValueError(label)


def packet(t,root):
    src=BASE/t
    raw=(src/"SHA256SUMS").read_bytes()
    require(sha256(raw).hexdigest()==SEALS[t],"Changed review for "+t)
    out=root/"output"
    out.mkdir(parents=True)
    binding=json.loads((BASE/"reviews.json").read_bytes())[t]
    require(binding["signed"]==SEALS[t],"Wrong original seal")
    for name,digest in binding["inputs"].items():
        data=(src/name).read_bytes()
        require(sha256(data).hexdigest()==digest,"Changed brief")
        (root/name).write_bytes(data)
    for line in raw.decode().splitlines():
        digest,name=line.split("  ")
        data=(BASE.parent/t/"optimal342.txt" if name=="sequences_342_2328.txt" else src/name).read_bytes()
        if name in ("direct.cpp","filter.cpp"):
            # Restore the one terminal space in each engine's original signed source.
            lines=data.splitlines(keepends=True)
            pos=84 if name=="direct.cpp" else 76
            lines[pos]=lines[pos].replace(b";\n",b"; \n")
            data=b"".join(lines)
        require(sha256(data).hexdigest()==digest,t+"/"+name)
        (out/name).write_bytes(data)
    for name in {"math":["engelsma.txt"],"physics":[],"engineering":["ports.txt"]}[t]:
        (root/name).write_bytes((BASE.parent/t/name).read_bytes())
    return out


def replay(t,root):
    out=packet(t,root)
    def program(src, data=b"", args=()):
        if src.endswith(".cpp"):
            subprocess.run(["c++","-O3","-std=c++17",out/src,"-o",root/"solve"],check=True,cwd=root)
            cmd=[str(root/"solve"),*args]
        else:
            cmd=[sys.executable,"-IBS",str(out/src)]
        return subprocess.check_output(cmd,cwd=root,input=data).decode().splitlines()

    if t=="math":
        require(program("test.py")== (out/"catalog-check.txt").read_text().splitlines(),"Changed catalogue")
        def stable(lines):
            return [x.partition(" cumulative cpu")[0] for x in lines]
        actual=program("cross.cpp",(root/"engelsma.txt").read_bytes(),["8","10","11","12"])
        require(stable(actual)==stable((out/"cross-check.txt").read_text().splitlines()),"Different coverage")
        print("Reconstructed all 16 optimal rows and excluded at most 12 replacements")
    elif t=="engineering":
        require(program("check.py")== (out/"check.txt").read_text().splitlines(),"Wrong graph")
        data=(root/"ports.txt").read_bytes()
        for name in ("filter","radius"):
            expected=[x for x in (out/(name+".txt")).read_text().splitlines() if x.startswith("k=")]
            require(program(name+".cpp",data)==expected and expected,"Unconfirmed graph filter")
        print("Both completions exclude five lost links, 27,285,336 cut sets each")
    else:
        def stable(lines):
            return [x for x in lines if "display only" not in x]
        actual=program("check.py")
        require(stable(actual)==stable((out/"check.log").read_text().splitlines()) and actual[-1]=="PASS",
                "Unconfirmed chain")
        print("Thermal examples, branch switch and exclusion reproduced")


if __name__=="__main__":
    with TemporaryDirectory() as work:
        for task in ("physics","math","engineering"):
            replay(task,Path(work).resolve()/task)
    used=resource.getrusage(resource.RUSAGE_CHILDREN)
    print("Children used",round(used.ru_utime+used.ru_stime,4),"CPU seconds")
