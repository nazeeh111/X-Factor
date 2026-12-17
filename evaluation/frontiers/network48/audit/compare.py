"""Compare a few d=5, q=3 subtrees with an independently labelled enumeration."""
import itertools as it
import resource
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

if not __debug__:
    raise RuntimeError('Run without -O')

base = Path(__file__).resolve().parent
# A_i and B_i leaders meet across the diagonal. Special vertices have fixed
# names. Pairs (i,j) on an ordinary vertex below are leaf labels, not groups.
F = (0, 1, 3, 5)
S = (0, 1, 3)
cases = [
    [S, (1, 3, 4), F],     # the two triples can reuse an ordinary
    [S, (2, 4, 5), F],     # complementary triples can be adjacent
    [F, (1, 2, 3, 4)],     # four surplus tokens on each side
    [S, S, (2, 4, 5), (2, 4, 5)],  # repeated masks, profiles only
]
masks = [sorted(sum(1 << j for j in a) for a in c) for c in cases]
def cpu():
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + u.ru_utime + u.ru_stime

# Copy into memory only. Specify mask choices, emit selected states and stop
# before completing the ordinary vertices. Do not use the census log.
cpp = (base.parent / "check.cpp").read_text()
def edit(s, t):
    global cpp
    assert cpp.count(s) == 1
    cpp = cpp.replace(s,t)
edit("void Search::finish() {", """
int which, filterMasks[4][4] = {""" + ", ".join(
    "{"+",".join(map(str, m))+"}" for m in masks) + """};
void emit(const Search &s, int z, char stage) {
    printf("%d %c %d", which, stage, z);
    for (int a=18; a<z; ++a) printf(" %llu", (unsigned long long)s.N[a]);
    for (int x=0; x<18; ++x)
        for (int i=0; i<3; ++i) printf(" %d",s.want[x][i+(x<9?3:0)]);
    puts("");
}
void Search::finish() {""")
edit("int i = pop(mask & 7)", "if(mask != filterMasks[which][z-18]) continue; int i = pop(mask & 7)")
edit("preset(18, z);", "emit(*this,z,'P'); if(which<3) preset(18, z);")
edit("++joined;", "++joined; emit(*this,z,'J');")
edit("assign(0, z);", "emit(*this,z,'D');")
cpp = cpp[:cpp.index("int main(")] + """
int main(){
   for (which=0;which<4;++which) {
       Search s(5,3,false);
       s.m[0]=s.m[4]=s.m[8]=1;
       s.insert(0);
   }
}
"""

# Each leaf's full incident data identifies its orbit after the three
# diagonal leader edges. Preserve special IDs even for identical masks.
def key(groups, edges, w):
    return (tuple(sorted(edges)), tuple(
        sorted((x % 3 == 0, tuple(i for i,a in enumerate(groups) if x in a), tuple(w[x]))
               for x in range(3*j, 3*j+3)) for j in range(6)))
def flatten(k):
    return k[0], tuple(tuple(g) for g in k[1])

def observed():
    seen=Counter()
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        exe = Path(tmp.name)
    try:
        subprocess.run(["c++","-std=c++17","-O0","-x","c++","-","-o",exe],
                       input=cpp,text=True,check=True)
        with subprocess.Popen([exe],stdout=subprocess.PIPE,text=True) as proc:
            for line in proc.stdout:
                case, stage, z, *items = line.split()
                n = int(z)-18
                rows = list(map(int,items[:n]))
                groups = [tuple(x for x in range(18) if a>>x&1) for a in rows]
                edges = [(i,j) for i,a in enumerate(rows) for j in range(i+1,n) if a>>(18+j)&1]
                values = list(map(int,items[n:]))
                assert len(values) == 54
                w = [tuple(values[i:i+3]) for i in range(0,54,3)]
                seen[int(case),stage,flatten(key(groups,edges,w))]+=1
            assert proc.wait() == 0
    finally:
        exe.unlink(missing_ok=True)
    return seen

def placements(mask):
    groups=[x for x in range(6) if mask>>x&1]
    # When both groups of a diagonal are touched, neither leader can
    # participate. Otherwise there is a triangle or pentagon.
    return list(it.product(*(range(3*j+int(mask>>(j+3 if j<3 else j-3)&1), 3*j+3) for j in groups)))
def pair_ok(a,b):
    common = len(set(a)&set(b))
    return not common or (common==1 and not any(x%3==0 and (x+9)%18 in b for x in a))

def profiles(gs):
    # Enumerate weak compositions of remaining contact counts.
    options=[]
    for x in range(18):
        neighbours=[g for g in gs if x in g]
        need=set(range(3))
        if x%3==0: need.discard(x//3%3)
        for g in neighbours:
            need -= {y//3%3 for y in g if (x<9)!=(y<9)}
        free=3-len(neighbours)-int(x%3==0)-len(need)
        if free<0: return
        options.append([tuple(int(i in need)+p.count(i) for i in range(3))
                        for p in it.combinations_with_replacement(range(3),free)])
    for w in it.product(*options):
        if all(sum(w[x][j] for x in range(3*i,3*i+3))==sum(w[y][i] for y in range(9+3*j,12+3*j))
               for i in range(3) for j in range(3)): yield w

tree=[(51,52)] + [(i, 45+i//3) for i in range(18)] + [(45+i,51+i//3) for i in range(6)]
tree += [(0,9),(3,12),(6,15)]
def near(adj, x):
    s = {x}
    for _ in range(3):
        s |= set().union(*(adj[y] for y in s))
    return s
def verify_join(gs, links, w, n):
    # Independently test girth and parent reach on the assembled join, with
    # no requirement that a particular route through the join be used.
    adj=[set() for _ in range(53)]
    for x,y in tree + [(18+j,x) for j,g in enumerate(gs) for x in g] + [(18+i,18+j) for i,j in links]:
        adj[x].add(y)
        adj[y].add(x)
    for x in range(18,18+len(gs)):
        # A short cycle containing x iff its breadth-two neighbourhood
        # has a repetition or a same-level edge.
        s={x} | adj[x]
        for y in adj[x]:
            t=adj[y]-{x}
            if t & s: return
            s |= t
        second=s-adj[x]-{x}
        if any(adj[y]&second for y in second): return
    balls=[near(adj,18+i) for i in range(n)]
    if any(set(range(45,51))-b for b in balls): return
    yield 'J'
    # Expand all available contact tokens explicitly. A remaining ordinary
    # stub can choose an unrepresented group on each side.
    for i,b in enumerate(balls):
        need=Counter(x//3 for x in set(range(18))-b)
        for x in gs[i]:
            for j,c in enumerate(w[x]): need[j+(3 if x<9 else 0)]-=c
        for v in adj[i+18]-set(range(18)):
            if len(adj[v])==3:
                forbidden={x//3 for x in adj[v] if x<18}
                for side in (range(3),range(3,6)):
                    for j in side:
                        if j not in forbidden and need[j]>0:
                            need[j]-=1
                            break
        if +need: return
    yield 'D'
def joined(gs,w):
    n=len(gs)
    triples=[i for i,g in enumerate(gs) if len(g)==3]
    if not triples:
        yield gs,[],w
        return
    a,b=triples
    yield gs,[(a,b)],w
    choices=[(x,y) for x in range(9) for y in range(9,18) if w[x][y//3-3] and w[y][x//3]]
    # Each triple meeting an ordinary has to reach every parent from
    # contacts, their crosses, or that ordinary. Filter on this identity.
    def fits(i,p):
        return len({x//3 for x in gs[i]+p}|{(x//3+3)%6 for x in gs[i] if x%3==0})==6
    for p,q in it.product(*([p for p in choices if fits(i,p)] for i in triples)):
        if p==q:
            # Two distinct ordinary vertices with identical contacts form
            # a square. Include only a shared ordinary vertex.
            new=[p]
        else: new=[p,q]
        w2=[list(r) for r in w]
        for x,y in new:
            w2[x][y//3-3]-=1
            w2[y][x//3]-=1
        if any(min(r)<0 for r in w2): continue
        yield gs+tuple(new),[(a,n),(b,n+len(new)-1)],w2
def expected():
    result=set()
    for case,ms in enumerate(masks):
        roots=set()
        for gs in it.product(*map(placements,ms)):
            if any(not pair_ok(a,b) for a,b in it.combinations(gs,2)): continue
            # Reduce labelled roots by their full incident signatures only
            # after enumerating the choices. Fresh endpoints still use
            # all three labels in each group.
            k=flatten(key(gs,[],[()]*18))
            if k in roots: continue
            roots.add(k)
            for w in profiles(gs):
                result.add((case,'P',flatten(key(gs,[],w))))
                if case==3: continue
                for ext,edges,rem in joined(gs,w):
                    for stage in verify_join(ext,edges,rem,len(gs)):
                        result.add((case,stage,flatten(key(ext,edges,rem))))
    return result
if __name__=='__main__':
    got=observed()
    print('Observer CPU',round(cpu(),2), flush=True)
    expect=expected()
    print('Independent totals',sorted(Counter((i,stage) for i,stage,k in expect).items()))
    print('Join patterns (case, special links)',sorted(Counter((i,k[0]) for i,stage,k in expect if stage=='J').items()))
    print('Number of states missed, unexpected',len(expect-got.keys()),len(got.keys()-expect))
    print('Total CPU',round(cpu(),2))
    assert got.keys()==expect
