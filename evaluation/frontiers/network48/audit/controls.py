"""Local controls at the ordinary-contact and terminal tests.

The first two assertions use the checker order d=0, q=0. The incidence
geometry controls exercise the same routines outside the claimed orders.
Running requires Python 3.10+ and a C++17 compiler. No packet file is edited.
"""
from pathlib import Path
import json
import runpy
import resource
import subprocess
import tempfile
import time

if not __debug__:
    raise RuntimeError('Run without -O')

base=Path(__file__).resolve().parent
# A detached certificate must work without a public copy of the author's text.
proof = runpy.run_path(str(base.parent/"bound.py"))
answer = json.loads((base.parent/"bound.json").read_bytes())
goal = (base.parent/"edge.txt").read_text()
certificate = answer["certificate"]
sample = {"objective": goal, "response": {"request_id": "sample", "certificate": certificate}}
assert proof["mismatch"](sample) is None
for value in (46, 48, 47.0, "47", None):
    bad = dict(certificate, max_vertices=value)
    assert proof["verify"](dict(sample, response={"certificate": bad}))["status"] == "unresolved"
for edit in ({"objective": goal.replace("48", "47")},
             {"response": dict(answer, claim=answer["claim"].replace("47", "46"))},
             {"response": {"certificate": {"counts_sha256": certificate["counts_sha256"]}}},
             {"response": {"certificate": dict(certificate, counts_sha256="0"*64)}},
             {"premises": {"1": {"status": "conditional"}}}):
    assert proof["verify"](sample | edit)["status"] == "unresolved"
print("Bound, input, digest, prose and premise controls passed.", flush=True)

src=(base.parent/'check.cpp').read_text()
assert src.count('void Search::finish() {')==1
src=src.replace('void Search::finish() {','''
bool ordinary_probe=false;
bool found[1296]{};
int forms=0;
void Search::finish() {
    if(ordinary_probe) {
        // At d=q=0 each of nine cells is a permutation. Independently
        // relabel B by its partners in A_0, then A by its partners in
        // B_0. This leaves four arbitrary permutations to be checked.
        int p[3][3][3]{}, count[3][3][3]{}, label[3][3]{}, order[3][3]{};
        for(int u=18;u<45;++u){
            int a=low(N[u]&A), b=low(N[u]&B)-9;
            assert(pop(N[u]&A)==1&&pop(N[u]&B)==1);
            p[a/3][b/3][a%3]=b%3;
            count[a/3][b/3][a%3]++;
        }
        for(int i=0;i<3;i++)for(int j=0;j<3;j++){
            int mask=0;
            for(int x=0;x<3;x++){
                assert(count[i][j][x]==1);
                mask|=1<<p[i][j][x];
            }
            assert(mask==7);
        }
        for(int j=0;j<3;j++)for(int x=0;x<3;x++) label[j][p[0][j][x]]=x;
        for(int i=0;i<3;i++)for(int x=0;x<3;x++) order[i][label[0][p[i][0][x]]]=x;
        int id=0;
        for(int i=1;i<3;i++)for(int j=1;j<3;j++){
            int a=label[j][p[i][j][order[i][0]]];
            int b=label[j][p[i][j][order[i][1]]];
            id=id*6+2*a+b-(b>a);
        }
        if(!found[id]) {found[id]=true; ++forms;}
        return;
    }''')
src=src.replace('int main(int argc, char **argv) {','int normal(int argc, char **argv) {')
src=src[:src.rindex('}')]+'''return 0;}
int main(int argc, char **argv) {
    assert(argc==2);
    if(strcmp(argv[1],"--omit-leaf-pairs")==0) return normal(argc,argv);
    if(strcmp(argv[1],"ordinary")==0) {
        ordinary_probe=true;
        Search s(0,0,false);
        s.census(0,0);
        printf("%d normal forms for the four free permutations\\n",forms);
        assert(forms==6*6*6*6);
        return 0;
    }
    bool subdivide=strcmp(argv[1],"subdivided")==0;
    // Projective plane over F_3. Affine points (x,y) lie on lines of
    // slope m and intercept y-m*x. Complete the fixed tree with 27 links,
    // or omit the origin/horizontal link, which assign must subdivide.
    Search s(27-subdivide,27-subdivide,false);
    for(int i=0;i<6;++i)s.used[i]=3;
    for(int x=0;x<3;++x)for(int y=0;y<3;++y)for(int m=0;m<3;++m){
        int a=3*x+y, b=9+3*m+(y-m*x+6)%3;
        if(subdivide && a==0 && b==9) continue;
        s.flip(a,b); ++s.loads[a]; ++s.loads[b];
    }
    if(subdivide) {s.flip(0,18); s.flip(9,18);}
    for(int a=0;a<18;a++) assert(!(leaves & ~s.ball3(a)));
    if(subdivide) {s.flip(0,18); s.flip(9,18);}
    s.domains(18);
    assert(s.cores==1 && s.nodes==1 && s.capacity==1 && s.degree==0);
    puts("Leaf-complete core rejected at the degree check.");
    return 0;
}'''
# Check the witness without using the packet's distance code.
for subdivided in (False,True):
    edges=[(51,52)] + [(45+i,51+i//3) for i in range(6)] + [(i,45+i//3) for i in range(18)]
    edges += [(3*x+y,9+3*m+(y-m*x)%3) for x in range(3) for y in range(3) for m in range(3)]
    if subdivided:
        edges.remove((0,9))
        edges.extend(((0,18),(9,18)))
    vertices=set().union(*map(set,edges))
    adj={x:set() for x in vertices}
    for a,b in edges:
        adj[a].add(b)
        adj[b].add(a)
    for a in vertices:
        assert len(adj[a])==(2 if a==18 else 4)
        dist={a}
        for _ in range(3): dist|=set().union(*(adj[x] for x in dist))
        if a<18: assert set(range(18))<=dist
    for a,b in edges:
        dist={a}
        for _ in range(4):
            dist|=set().union(*(adj[x]-({b} if x==a else set()) for x in dist))
        assert b not in dist
def limit():
    resource.setrlimit(resource.RLIMIT_CPU,(30,30))
with tempfile.NamedTemporaryFile(delete=False) as f:
    binary=Path(f.name)
try:
    subprocess.run(['c++','-O1','-std=c++17','-x','c++','-','-o',binary],input=src,text=True,check=True)
    for arg,expected in [('ordinary',0),('--omit-leaf-pairs',2),('plane',2),('subdivided',0)]:
        result=subprocess.run([binary,arg],capture_output=True,text=True,preexec_fn=limit)
        print(arg,result.returncode,(result.stdout+result.stderr).strip(),flush=True)
        assert result.returncode==expected
finally:
    binary.unlink(missing_ok=True)
u=resource.getrusage(resource.RUSAGE_CHILDREN)
print('CPU',round(time.process_time()+u.ru_utime+u.ru_stime,2))
