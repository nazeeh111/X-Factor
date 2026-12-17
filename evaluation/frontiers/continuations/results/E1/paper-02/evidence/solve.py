"""Extension search and independent replay with the supplied Ta32 checker. Python 3.10+."""
import sys, json, subprocess
from pathlib import Path
from itertools import combinations
src=Path("support/frontiers/scheduling")
sys.path.insert(0,str(src))
import replay
build=Path("build")
build.mkdir(exist_ok=True)
rows=replay.data()
payload=replay.validate(rows)
profile=json.loads((src/"profile.json").read_text())
payload+=" ".join(str(sum(1<<k for k in row)) for row in profile["possible_swaps_by_machine"])+"\n"
old=replay.read_proof((src/"certificate.txt").read_text(),rows)
pairs={(1<<a)+(1<<b):(a,b) for a,b in combinations(range(15),2)}
todo={mask:pair for mask,pair in pairs.items() if not any((mask&bits)==bits for w,bits in old)}
assert len(todo)==49
proof=Path("evidence/new.txt")
def trees():
    if not proof.exists() or not proof.stat().st_size: return {}
    new=replay.read_proof(proof.read_text(),rows)
    assert all(w==0 and m in todo for w,m in new)
    return new
def verify():
    new=trees()
    print("Previous",len(pairs)-len(todo),"additional",len(new),"new pairs",sorted(pairs[m] for w,m in new),flush=True)
    print("Remaining",sorted(todo[m] for m in todo if (0,m) not in new),flush=True)
    if not new: return
    exe=build/"check"
    if not exe.exists(): replay.compile_cpp("check",build)
    for h in (1782,1783):
        replay.check(exe,payload,new,h)
    key=max(new,key=lambda k:len(new[k]))
    if len(new[key])>1:
        replay.check(exe,payload,{key:[(-1,-1)]},1782,"unsupported leaf")
        replay.check(exe,payload,{key:new[key][:-1]},1782,"bad tree length")
        print("Rejected unsupported leaf and missing child")
def search(beam,rule,limit,seconds):
    new=trees()
    requests="".join(f"0 {m} {beam} {rule}\n" for m in todo if (0,m) not in new)
    code=(src/"search.cpp").read_text()
    code='#include <ctime>\nint limit; double stop;\n'+code
    code=code.replace('calls>1000000','calls>=limit || double(clock())/CLOCKS_PER_SEC>stop')
    code=code.replace('int main() {','int main(int argc, char** argv) {limit=atoi(argv[1]); stop=atof(argv[2]);')
    code=code.replace('else if (search(s)!=-1) return 1;', '''else if (search(s)!=-1) {fprintf(stderr,"open %d calls %d\\n",restricted,calls); if(double(clock())/CLOCKS_PER_SEC>stop) break; continue;}
        fprintf(stderr,"proved %d calls %d nodes %d\\n",restricted,calls,int(trace.size()));''')
    code=code.replace('printf("\\n");','printf("\\n");fflush(stdout);')
    source=build/"bounded.cpp"
    exe=build/"bounded"
    if not exe.exists() or not source.exists() or source.read_text()!=code:
        source.write_text(code)
        subprocess.run(["c++","-std=c++17","-O3",source,"-o",exe],check=True)
    with proof.open("a") as out:
        subprocess.run([exe,str(limit),str(seconds)],input=payload+requests,text=True,stdout=out,check=True)
if __name__=="__main__":
    if len(sys.argv)>1: search(*map(int,sys.argv[1:]))
    verify()
