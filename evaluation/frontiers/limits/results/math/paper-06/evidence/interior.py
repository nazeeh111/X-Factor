"""Upper bound on common entries with every optimal row inside the candidate hull."""
from pathlib import Path

rows = [list(map(int,line.split())) for line in
        Path("support/optimal342.txt").read_text().splitlines() if line.strip()]
primes = [p for p in range(3,344,2) if all(p%i for i in range(3,p,2))]
assert len(rows)==16
assert {tuple(row) for row in rows} == {tuple(sorted(2328-x for x in row)) for row in rows}

def residue_data(row):
    assert len(row)==len(set(row))==342 and min(row)==0 and max(row)==2328
    assert not any(x%2 for x in row)
    data=[]
    for p in primes:
        cls=[0]*p
        for i,x in enumerate(row):
            cls[x%p] |= 1<<i
        gaps=[a for a in range(p) if not cls[a]]
        assert gaps
        if len(gaps)<=4:
            data.append((p,cls,gaps))
    return data

def bound(data, required, miss5):
    # A missing residue of the improvement costs all row entries in its class.
    # Use only a subset of primes, trying every eligible omission for each.
    choices=[]
    fixed=0
    cap=10000
    used=[]
    for p,cls,gaps in data:
        blocked={x%p for x in required}
        if len(blocked)==p: return None
        if p==5 and miss5 is not None:
            if miss5 in blocked: return None
            fixed |= cls[miss5]
            used.append(p)
            continue
        if any(a not in blocked for a in gaps): continue
        allowed=[mask for a,mask in enumerate(cls) if a not in blocked]
        if len(allowed)>cap: continue
        cap//=len(allowed)
        used.append(p)
        if len(allowed)==1: fixed |= allowed[0]
        else: choices.append(allowed)
    best=343
    def extend(lost,index):
        nonlocal best
        count=lost.bit_count()
        if count>=best: return
        if index==len(choices):
            best=count
            return
        for mask in choices[index]:
            extend(lost|mask,index+1)
    extend(fixed,0)
    return best,used

out={}
for i,row in enumerate(rows,1):
    data=residue_data(row)
    for D in (2334,2336,2338):
        for g in range(2,D-2328,2):
            for h in range(g,D-2328,2):
                if D==2334 and (g,h)!=(2,4): continue
                for a in range(0,D-2328+1,2):
                    required=[x-a for x in (0,g,D-h,D)]
                    for alpha in ((1,3) if D==2334 else (None,)):
                        # alpha is in the coordinates of T. Translate for the row.
                        answer=bound(data,required,None if alpha is None else (alpha-a)%5)
                        if answer is None: continue
                        loss,used=answer
                        item=(loss,i,g,h,a,used)
                        out.setdefault((D,alpha,'all'),[]).append(item)
                        if D==2334 and a==2:
                            out.setdefault((D,alpha,'core'),[]).append(item)
for key,values in out.items():
    print(key,'cases',len(values),'minimum and example',min(values))

# Replicate the lower endpoint from the 342-term premise alone.
extensions=0
for row in rows:
    for d in (2330,2332,2334,2336,2338):
        for x in (d,2328-d):
            extended=row+[x]
            assert len(set(extended))==343
            assert any(len({y%p for y in extended})==p for p in primes)
            extensions+=1
print("one-end extensions rejected",extensions)
