"""Positive controls for upgrade.cpp. Generate tiny fixtures, or check the output."""
from itertools import combinations
from collections import Counter
from pathlib import Path
import sys

build = Path("build")
original = {tuple(map(int,s.split())) for s in Path("support/ports.txt").read_text().splitlines()}

def relabel(edges, perm):
    return {tuple(sorted((perm[x],perm[y]))) for x,y in edges}

# Move original vertex 26 to the last label. Repair the two missing pairs.
target = relabel(original, [i if i<26 else 40 if i==26 else i-1 for i in range(41)])
base = {e for e in target if 40 not in e} | {(0,21),(10,30)}
assert len(base)==80 and len(target)==82

def cases():
    for i,j in [(0,0)] + list(combinations(range(41),2)):
        perm = list(range(41))
        perm[i],perm[j] = perm[j],perm[i]
        graph = relabel(target,perm)
        lost = sorted(base-graph)
        if 2<=len(lost)<=6:
            yield lost,graph

def generate():
    build.mkdir(exist_ok=True)
    (build/"control.txt").write_text("".join(f"{x} {y}\n" for x,y in sorted(base)))
    lines = [str(len(lost))+" "+" ".join(f"{a} {b}" for a,b in lost) for lost,_ in cases()]
    (build/"known.txt").write_text("\n".join(lines)+"\n")
    src = Path("evidence/upgrade.cpp").read_text().split("int main(")[0]
    src = src.replace("n=41, m=82", "n=40, m=80")
    src = src.replace("support/ports.txt", "build/control.txt")
    src = src.replace("FOUND size 42", "FOUND size 41")
    # Hand the unmodified deletion-set processor and repair code each known set.
    src += r"""
int main(){
    read_graph();
    ifstream in("build/known.txt");
    int id=0;
    while(in>>k){
        assert(2<=k && k<=6);
        Mask touched=0;
        for(int j=0;j<k;j++){
            int a,b;
            in>>a>>b;
            auto idx=find_if(E,E+m,[a,b](const Edge& e){return e.a==a && e.b==b;});
            assert(idx!=E+m);
            sel[j]=int(idx-E);
            touched|=idx->endpoints;
        }
        sort(sel,sel+k);
        printf("CASE %d\n",id++);
        process_set(touched);
    }
}
"""
    (build/"control.cpp").write_text(src)
    print("Generated",len(lines),"positive controls")

def verify():
    lines = (build/"control.log").read_text().splitlines()
    count = Counter()
    data = list(cases())
    i=0
    found=set()
    current=None
    while i<len(lines):
        line=lines[i]
        i+=1
        if line.startswith("CASE "):
            current=int(line.split()[1])
        elif line.startswith("FOUND "):
            edges={tuple(map(int,s.split())) for s in lines[i:i+82]}
            i+=82
            if data[current][1]==edges:
                found.add(current)
    if found!=set(range(len(data))):
        raise ValueError("Missing known completions",set(range(len(data)))-found)
    for lost,_ in data:
        count[len(lost)]+=1
    print("Exactly recovered planted targets by loss count",dict(sorted(count.items())))

if __name__=="__main__":
    {"generate":generate,"verify":verify}[sys.argv[1]]()
