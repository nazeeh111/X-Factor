"""Independent Ta32 count using path conflicts and weighted Boolean model counting.
Run python3 -B -S count.py PATH_TO_DATA PATH_TO_PROFILE_JSON.
No source modules from the audit target are loaded. Python 3.10+, standard library.
"""
from collections import Counter, deque
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json
import sys

N, M, J, H = 450, 15, 30, 1783
DATA_HASH = "2f51a55a21922c37c643aaa3a78fa4910782b77c46d7ff81818c2ac47d4f3732"
INC_HASH = "d054176be71e0d00f3ba4cd9d4ab3d91d0a133a8356bf446941625a2fcf37c84"
PUBLIC_HASH = "4a14a2bfef896c2f8095a23f55f9664f0d3896c7ea1b7cd2eaf91d9b145c731f"

def need(value, explanation):
    if not value:
        raise ValueError(explanation)

def inputs(folder):
    data = (folder / "ta32.txt").read_bytes()
    times = (folder / "witness.json").read_bytes()
    need(sha256(data).hexdigest() == DATA_HASH, "Ta32 digest")
    need(sha256(times).hexdigest() == INC_HASH, "incumbent digest")
    lines = [list(map(int, x.split())) for x in data.splitlines()]
    witness = json.loads(times)
    need(lines[0] == [J,M] and len(lines)==J+1, "problem shape")
    starts = witness["starts"]
    need((witness["instance"], witness["makespan"], len(starts)) == ("ta32js", H, J), "metadata")
    # IDs in this program are machine-major, then incumbent rank.
    by_machine = [[] for m in range(M)]
    for j, (line, ts) in enumerate(zip(lines[1:],starts)):
        need(len(line)==2*M and sorted(line[::2])==list(range(M)) and len(ts)==M, "routes")
        t = 0
        for k,(m,d,s) in enumerate(zip(line[::2],line[1::2],ts)):
            need(d>0 and type(s) is int and s>=t, "duration or job collision")
            by_machine[m].append((s,s+d,j,k))
            t = s+d
    p, incumbent = [], []
    jobs = [[None]*M for j in range(J)]
    public = ""
    for m, row in enumerate(by_machine):
        row.sort()
        need(len(row)==J and all(a[1]<=b[0] for a,b in combinations(row,2)), "machine collision")
        public += " ".join(str(z[2]) for z in row)+"\n"
        for s,e,j,k in row:
            jobs[j][k]=len(p)
            p.append(e-s)
            incumbent.append(s)
    need(sha256(public.encode()).hexdigest()==PUBLIC_HASH, "public order digest")
    loads = [sum(p[m*J:(m+1)*J]) for m in range(M)]
    need(max(t+d for t,d in zip(incumbent,p))==H and max(loads)==loads[9]==1774, "bounds")
    print("Verified 450 operations, 6525 machine pairs, posted order digest and loads", loads, flush=True)
    return jobs,p,incumbent

def filter_rows(jobs,p,horizon,control=None):
    """Compute projections by literal DFS over complete rows, allowing waiting.
    Start by charging all mandatory jobs to the left/right of each position.
    Preconditioning reduces the size of the first exhaustive scan.
    """
    lo,hi = [0]*N, [horizon]*N  # starts and finishes
    def tighten():
        for job in jobs:
            for a,b in zip(job,job[1:]):
                lo[b] = max(lo[b],lo[a]+p[a])
            for a,b in zip(job[-2::-1],job[:0:-1]):
                hi[a] = min(hi[a],hi[b]-p[b])
    # For each prospective block, relax its left and right portions to
    # arbitrary machine permutations. Earliest possible completion ignoring
    # deadlines is found by release order. Reverse for the start of a suffix.
    for k in range(100):
        previous = lo[:], hi[:]
        tighten()
        alive=set()
        for base in range(0,N,J):
            row = range(base,base+J)
            by_release = sorted(row,key=lo.__getitem__)
            by_due = sorted(row,key=hi.__getitem__,reverse=True)
            early,late={},{}
            for cut in range(base,base+J+1):
                t=0
                for y in by_release:
                    if y<cut: t=max(t,lo[y])+p[y]
                early[cut]=t
                t=horizon
                for y in by_due:
                    if y>=cut: t=min(t,hi[y])-p[y]
                late[cut]=t
            minstart,maxend={},{}
            for x in row:
                for block in ((x,), (x+1,x)) if x+1 in row else ((x,),):
                    a,b=early[x],late[x+len(block)]
                    first,last={},{}
                    for y in block:
                        first[y]=max(a,lo[y])
                        a=first[y]+p[y]
                    for y in reversed(block):
                        last[y]=min(b,hi[y])
                        b=last[y]-p[y]
                    if any(first[y]+p[y]>last[y] for y in block): continue
                    alive.add(block)
                    for y in block:
                        minstart[y]=min(minstart.get(y,horizon),first[y])
                        maxend[y]=max(maxend.get(y,0),last[y])
            for x in row:
                if x not in minstart:
                    print("H",horizon,"relaxed scan",k+1,"excludes rank",x%J,"machine",base//J,flush=True)
                    return None
                lo[x],hi[x]=minstart[x],maxend[x]
        if (lo,hi)==previous: break
    print("Outer relaxation",horizon,k+1,"passes, pairs",sum(len(a)==2 for a in alive),flush=True)
    # Only small rows survive. Do not approximate any missing combinations.
    def visit(a,t,mask):
        nonlocal qualifying, union, seen
        seen+=1
        if seen>2_000_000:
            raise RuntimeError("row DFS budget")
        if a==end:
            qualifying+=1
            union |= mask
            t=horizon
            for y in reversed(order):
                t=min(t,hi[y])
                if best_hi[y]<t: best_hi[y]=t
                if best_lo[y]>starts[y]: best_lo[y]=starts[y]
                t-=p[y]
            return
        for block in ((a,), (a+1,a)) if a+1<end else ((a,),):
            if block not in alive: continue
            f=t
            for y in block:
                starts[y]=max(lo[y],f)
                f=starts[y]+p[y]
                if f>hi[y]:
                    break
            else:
                order.extend(block)
                visit(a+len(block), f, mask if len(block)==1 else mask|(1<<(a-base)))
                del order[-len(block):]
    seen=0
    for iteration in range(100):
        previous=lo[:],hi[:]
        tighten()
        best_lo,best_hi = [horizon]*N,[0]*N
        starts=[0]*N
        possible,counts=[],[]
        for base in range(0,N,J):
            end=base+J
            order=[]
            qualifying=union=0
            visit(base,0,0)
            if qualifying==0:
                print("H",horizon,"no row on machine",base//J,"at scan",iteration+1,
                      "visited",seen,"prefixes",flush=True)
                return None
            possible.append([i for i in range(J-1) if (union>>i)&1])
            counts.append(qualifying)
        lo,hi=best_lo,best_hi
        if control is not None:
            need(all(a<=s and s+d<=b for s,d,a,b in zip(control,p,lo,hi)),"lost schedule")
        if (lo,hi)==previous:
            print("H",horizon,"exhaustive projections",iteration+1,"visited",seen,"prefixes",
                  "eligible",sum(map(len,possible)),"viable row counts",counts,flush=True)
            return lo,hi,possible
    raise RuntimeError("iteration budget")

def conflicts(jobs,p,lo,hi,possible):
    """Find assignments implying overlong paths, keeping conditions as two bit masks.
    Each label on x means "under this partial assignment, x starts no earlier than t".
    All unconditional machine pairs go in the graph. Remaining arcs are conditional.
    """
    variables=[m*J+i for m,indices in enumerate(possible) for i in indices]
    bit={x:1<<k for k,x in enumerate(variables)}
    arcs=[[] for x in range(N)]
    for job in jobs:
        for x,y in zip(job,job[1:]):
            arcs[x].append((y,0,0))
    bad=set()  # (bits that are on, bits that are off)
    for a in range(0,N,J):
        for x,y in combinations(range(a,a+J),2):
            if y==x+1 and x in bit:
                arcs[x].append((y,0,bit[x]))
                arcs[y].append((x,bit[x],0))
                if y in bit: bad.add((bit[x]|bit[y],0))
            else: arcs[x].append((y,0,0))
    def excluded(pos,neg):
        return any(u&pos==u and v&neg==v for u,v in bad)
    queue=deque((x,0,0,lo[x]) for x in range(N))
    known=[{(0,0):lo[x]} for x in range(N)]
    work=0
    while queue:
        x,pos,neg,t=queue.popleft()
        work+=1
        if work>200_000: raise RuntimeError("path budget")
        if known[x].get((pos,neg))!=t or excluded(pos,neg): continue
        f=t+p[x]
        for y,a,b in arcs[x]:
            if f<=lo[y] or (a&neg) or (b&pos): continue
            u=pos|a
            v=neg|b
            if excluded(u,v): continue
            if f+p[y]>hi[y]:
                bad={(h,k) for h,k in bad if not (u&h==u and v&k==v)}
                bad.add((u,v))
                continue
            # A longer path with weaker requirements renders this one redundant.
            table=known[y]
            if any(d>=f and h&u==h and k&v==k for (h,k),d in table.items()):
                continue
            for h,k in list(table):
                if table[h,k]<=f and u&h==u and v&k==v: del table[h,k]
            table[u,v]=f
            queue.append((y,u,v,f))
    print("Conditional labels processed",work,"conflicts by size",
          sorted(Counter((u|v).bit_count() for u,v in bad).items()),flush=True)
    return tuple(sorted(bad)),variables

def mult(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): c[i+j]+=x*y
    return tuple(c)

def weighted(formula,size):
    """Return the Hamming-weight histogram and union of positive bits over models.
    Recursively factor disconnected formulas, multiply free-variable factors, split
    on a frequent bit of a shortest remaining clause. No time labels enter here.
    """
    @cache
    def solve(free,clauses):
        if solve.cache_info().misses>250000: raise RuntimeError("model-counting budget")
        if (0,0) in clauses: return (0,),0
        if not clauses:
            k=free.bit_count()
            return tuple(comb(k,i) for i in range(k+1)),free
        active=0
        components=[]
        for u,v in clauses:
            z=u|v
            active|=z
            untouched=[]
            for c in components:
                if z&c: z|=c
                else: untouched.append(c)
            components=untouched+[z]
        if active!=free or len(components)>1:
            hist,support=solve(free^active,())
            for c in components:
                a,s=solve(c,tuple((u,v) for u,v in clauses if (u|v)&c))
                if not any(a): return (0,),0
                hist=mult(hist,a)
                support|=s
            return hist,support
        z=min((u|v for u,v in clauses),key=int.bit_count)
        def incidence(b): return sum(bool((u|v)&b) for u,v in clauses)
        b=max((1<<i for i in range(size) if z&(1<<i)),key=incidence)
        yes=tuple(sorted({(u&~b,v) for u,v in clauses if not v&b}))
        no=tuple(sorted({(u,v&~b) for u,v in clauses if not u&b}))
        y,sy=solve(free^b,yes)
        n,sn=solve(free^b,no)
        hist=list(n)+[0]*max(0,len(y)+1-len(n))
        for i,count in enumerate(y): hist[i+1]+=count
        if not any(hist): return (0,),0
        while hist[-1]==0: hist.pop()
        return tuple(hist),sn|sy|(b if any(y) else 0)
    result=solve((1<<size)-1,formula)
    print("Weighted subproblems",solve.cache_info().misses,flush=True)
    return result

def direct(jobs,p,swaps):
    """Earliest dispatch using two queues per operation, no projected windows.
    A stalled queue indicates a directed cycle. 'swaps' is sequential, so the
    radius-two comparison can also check ordered overlapping transformations.
    """
    rows=[list(range(a,a+J)) for a in range(0,N,J)]
    for m,i in swaps:
        row=rows[m]
        row[i],row[i+1]=row[i+1],row[i]
    previous=[-1]*N
    for row in rows:
        for a,b in zip(row,row[1:]): previous[b]=a
    ends=[None]*N+[0]
    indices=[0]*J
    remaining=N
    while remaining:
        progressed=False
        for j,job in enumerate(jobs):
            while indices[j]<M:
                k=indices[j]
                x=job[k]
                end=ends[previous[x]]
                if end is None: break
                ends[x]=max(end,ends[job[k-1]] if k else 0)+p[x]
                indices[j]+=1
                remaining-=1
                progressed=True
        if not progressed:
            return None
    return max(ends)

def check_distance_two(jobs,p,candidates,all_pairs=False):
    # Every new tied disjoint pair is among the surviving 81 moves. With
    # --full, drop that shortcut and sweep even the independently ruled-out pairs.
    def category(seq):
        h=direct(jobs,p,seq)
        need(h is None or h>=H,"improvement found")
        return "cycle" if h is None else "tied" if h==H else "late"
    moves=[(m,i) for m in range(M) for i in range(J-1)]
    singles=Counter(category([x]) for x in moves)
    doubles=Counter()
    overlaps=Counter()
    for (m,i),(n,j) in combinations(moves,2):
        if m==n and j==i+1:
            overlaps[category([(m,i),(n,j)])]+=1
            overlaps[category([(n,j),(m,i)])]+=1
        elif all_pairs or (i in candidates[m] and j in candidates[n]):
            doubles[category([(m,i),(n,j)])]+=1
    print("Direct checks", "all" if all_pairs else "eligible disjoint pairs only",
          "singles",dict(singles),"disjoint",dict(doubles),"overlaps",dict(overlaps),flush=True)
    need((singles["tied"],doubles["tied"],overlaps["tied"])==(51,1280,20),"radius-two ties")
    if all_pairs:
        all_cases=singles+doubles+overlaps
        need(all_cases==Counter({"tied":1351,"cycle":464,"late":93435}),"radius-two totals")

def witness_checks(profile,jobs,p):
    def evaluate(rows):
        moves=[]
        for m,positions in enumerate(rows):
            taken=set()
            for i in positions:
                need(0<=i<J-1 and not ({i,i+1}&taken),"overlap")
                taken.update((i,i+1))
                moves.append((m,i))
        need(len(moves)==60 and len(rows)==M,"support")
        return direct(jobs,p,moves)
    rows=profile["witness_swaps_by_machine"]
    need(evaluate(rows)==H and not rows[10] and sum(map(bool,rows))==14,"wrong distance-60 witness")
    wrong=[a.copy() for a in rows]
    wrong[0][1]=wrong[0][0]+1
    try: evaluate(wrong)
    except ValueError as e: need(str(e)=="overlap","unexpected control error")
    else: raise ValueError("accepted adjacent active switches")
    # Move a genuine swap to the known rigid machine. This remains disjoint.
    wrong=[a.copy() for a in rows]
    wrong[0].pop()
    wrong[10]=[0]
    need(evaluate(wrong)!=H,"accepted a false tie on 10")
    print("Distance-60 witness confirmed. Overlap and rigid-machine mutants rejected.",flush=True)

def write_input(path,jobs,p,inc,possible):
    with path.open("w") as stream:
        for row in jobs:
            for x in row:
                print(x,p[x],inc[x],file=stream)
        for allowed in possible:
            print(sum(1<<i for i in allowed),file=stream)

if __name__=="__main__":
    folder=Path(sys.argv[1])
    jobs,p,inc=inputs(folder)
    need(direct(jobs,p,[])==H,"earliest baseline")
    need(filter_rows(jobs,p,H-1) is None,"unexpected feasible relaxation")
    lo,hi,candidates=filter_rows(jobs,p,H,inc)
    formula,variables=conflicts(jobs,p,lo,hi,candidates)
    counts,support=weighted(formula,len(variables))
    need(support==(1<<len(variables))-1,"some surviving swaps are not realized")
    print("Model count",sum(counts),"max distance",len(counts)-1,"extreme count",counts[-1],flush=True)
    print("Histogram",list(counts),flush=True)
    profile=json.loads(Path(sys.argv[2]).read_bytes())
    need(list(counts)==profile["counts_by_swaps"],"coefficient discrepancy")
    need(candidates==profile["possible_swaps_by_machine"],"swap projection discrepancy")
    need((sum(counts),len(counts),counts[-1])==(444299227924285440,61,15360),"published totals")
    need(not candidates[10],"rigid row")
    witness_checks(profile,jobs,p)
    if "--export" in sys.argv:
        write_input(Path(sys.argv[sys.argv.index("--export")+1]),jobs,p,inc,candidates)
    check_distance_two(jobs,p,candidates,"--full" in sys.argv)
