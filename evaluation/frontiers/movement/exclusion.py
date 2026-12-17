"""Rebuild the time-reversed Ta32 checker and verify the complete 37-pair tree."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
from pathlib import Path
import re
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import replay

DIGEST = "c14fd7a4779196da2e170e70f994f897a5fb1d5239e38b74bdd36e1cb9369ec0"
BYTES, NODES = 21110782,6913941


def need(test, problem):
    if not test:
        raise ValueError(problem)


def unpack(file):
    with gzip.open(file,"rb") as src:
        data=src.read(BYTES+1)
    need(len(data)==BYTES and sha256(data).hexdigest()==DIGEST and data.endswith(b"\n"),
         "Wrong or incomplete tree")
    # Inspect before relying on the generator's summary. No scheduling inference here.
    stack=[(0,0)]
    offset=costs=times=leaves=height=max_times=0
    token=re.compile(rb"\.|[A-O][a-o]|@([0-9]+),([0-9]+),")
    while stack:
        level,count=stack.pop()
        height=max(height,level)
        max_times=max(max_times,count)
        m=token.match(data,offset)
        need(m is not None,"Invalid node")
        offset=m.end()
        if m[0]==b".":
            leaves+=1
            continue
        if m[1]:
            need(int(m[1])<450 and int(m[2])<1782,"Invalid time split")
            times+=1
            count+=1
        else:
            need(count==0,"Order split after fixing a profile")
            costs+=1
        stack.extend([(level+1,count)]*2)
    need(offset==len(data)-1 and costs+times+leaves==NODES and
         (costs,times,leaves,height,max_times)==(1897528,1559442,3456971,56,19),"Tree census")
    print("Structural count",NODES,"nodes,",leaves,"leaves, depth",height,flush=True)
    return data


def measure(cwd,*argv):
    def restrict():
        resource.setrlimit(resource.RLIMIT_CPU,(10000,10000))
    def cpu():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    start,first = monotonic(),cpu()
    p=subprocess.run(argv, cwd=cwd, stdout=subprocess.PIPE, text=True, stdin=subprocess.DEVNULL,
                     preexec_fn=restrict)
    used=cpu()-first
    print(argv[0],"exit",p.returncode,"CPU",round(used,4),"elapsed",round(monotonic()-start,3),flush=True)
    p.check_returncode()
    need(used<=10000,"Exceeded CPU bound")
    return p.stdout


def main():
    cli=ArgumentParser(description=__doc__)
    mode=cli.add_mutually_exclusive_group()
    mode.add_argument("--inventory",action="store_true",help="Only inspect file integrity and the split census")
    mode.add_argument("--regenerate",type=int,choices=range(1,13),metavar="JOBS",
                      help="Also rebuild every part, using 1–12 workers")
    cli.add_argument("--tree-only",action="store_true",help="Take the four movement bounds as assumptions")
    args=cli.parse_args()
    data=unpack(HERE/"37.tree.gz")
    if args.inventory:
        return
    if not args.tree_only:
        replay.python(HERE,"../ta32/verify.py","--prior","--secondary")
    with TemporaryDirectory() as tmp:
        _,folder=replay.stage(Path(tmp).resolve())
        tree=folder/"37.tree"
        tree.write_bytes(data)
        if args.regenerate:
            replay.check(folder/"chunks.cpp","09c8dc345fd5c608e16303a8b3486e51a3432e7c65e60d8998f87a917c82324a")
            replay.python(folder,"cut.py")
            replay.check(folder/"cut.cpp",replay.SOURCES["cut.cpp"])
            (folder/"parts").mkdir()
            measure(folder,"./pieces","input.txt","37","12",str(args.regenerate),"parts")
            need((folder/"parts/joined.tree").read_bytes()==data,"Different regeneration")
        subprocess.run(["c++","-std=c++17","-O3","ver0.cpp","-o","ver0"],cwd=folder,check=True)
        for bad,expected in [(".","Unsupported leaf"),("Ap..","Bad threshold"),("!","Invalid or unresolved")]:
            (folder/"control").write_text(bad+"\n")
            p=subprocess.run(["./ver0","input.txt","37","control"],cwd=folder,
                             text=True,capture_output=True)
            need(p.returncode==1 and expected in p.stderr,"Invalid control accepted")
        text=measure(folder,"./ver0","input.txt","37",tree.name)
        need(text.startswith(f"Verified H 1782 budget 37 nodes {NODES} rejections "),"Wrong traversal")
        print(text,end="")


if __name__=="__main__":
    main()
