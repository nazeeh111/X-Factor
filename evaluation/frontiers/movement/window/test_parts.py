"""Test staged search, a partially populated folder and the original reverse verifier."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import call

def check(condition,label):
    if not condition:raise ValueError(label)

def test(reference,dir):
    folder=Path(dir)
    target=folder/"joined.tree"
    folder.mkdir()
    argv=["./pieces","input.txt","28","7","2",str(folder)]
    call("parts28",argv,str(target))
    source=Path(reference).read_bytes()
    check(source==target.read_bytes(),"Different certificate")
    call("full28",["./ver0","input.txt","28",str(target)],str(target))
    # Model a restart from a strict subset of the completed parts.
    recovery=folder/"partial"
    recovery.mkdir()
    (recovery/"prefix").write_bytes((folder/"prefix").read_bytes())
    pieces=list(folder.glob("[0-9]*.tree"))
    check(len(pieces)>4,"Degenerate control")
    for p in pieces[::2]:
        (recovery/p.name).write_bytes(p.read_bytes())
    call("resume28",[*argv[:-1],str(recovery)],str(recovery/"joined.tree"))
    check((recovery/"joined.tree").read_bytes()==source,"Different after resumption")
    check("Reused "+str(len(pieces[::2]))+" of "+str(len(pieces)) in Path("resume28.log").read_text(),"No actual reuse")
    for i,bad in enumerate([b".\n",source[:-2],source.replace(b".",b"!",1),source+b".\n"]):
        bad_tree=folder/("negative-"+str(i))
        bad_tree.write_bytes(bad)
        result=subprocess.run(["./ver0","input.txt","28",bad_tree],capture_output=True)
        check(result.returncode==1,"Accepted altered tree")
        print(i,result.stderr.decode().strip())
    (recovery/"prefix").write_text("!")
    check(subprocess.run([*argv[:-1],recovery],capture_output=True).returncode==1,"Changed prefix")
    print("Verified identical proof, resumption and all five negative controls")

if __name__=="__main__":
    test(*sys.argv[1:])
