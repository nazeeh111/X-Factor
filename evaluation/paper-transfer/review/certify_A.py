"""Second full enumeration using minimum accessible values modulo m."""
from bisect import bisect_left
from collections import defaultdict
from math import gcd


class Data:
    def __init__(self):
        self.depth=defaultdict(lambda:[0,0,10**6,0,10**6,0,()])
        self.near=[]

    def add(self,m,a,b,c,g,q,d,nu):
        L=c-g
        p=m+3-d
        W=L*p-c
        E=W-(p-3)*(L-q)
        row=self.depth[q]
        row[0]+=1
        row[1]+=nu
        if E<row[2]:
            row[2:4]=[E,1]
            row[6]=(m,a,b,c)
        elif E==row[2]:
            row[3]+=1
            row[6]=min(row[6],(m,a,b,c))
        if W<row[4]:
            row[4:6]=[W,1]
        elif W==row[4]:
            row[5]+=1
        if E<0:
            self.near.append([g,m,a,b,c,L,p,E,W])

    def report(self):
        r=self.depth
        return dict(census=[[q,*r[q][:2]] for q in sorted(r)],
                    minima=[[q,*r[q][2:6]] for q in sorted(r)],
                    witness=[[q,*r[q][6]] for q in sorted(r)],near=sorted(self.near))


def scan(specs):
    totals={n:Data() for n in specs}
    coprime=Data()
    G=max(x['max_genus'] for x in specs.values())
    G0=specs['base']['max_genus']
    top=3*G+1
    for m in range(2,G+2):
        for a in range(m+1,2*G-2):
            if a-1-(a-1)//m >= G:
                break
            if a % m == 0:
                continue
            lower=[top]*m
            for val in range(0,top,a):
                pos=val%m
                if lower[pos]<top:
                    break
                lower[pos]=val
            before=a-1-a//m
            for b in range(a+1,2*G-1):
                if before >= G:
                    break
                if lower[b%m]<=b:
                    continue
                dist=lower.copy()
                for v in range(b,top,b):
                    for val in range(v,top,a):
                        pos=val%m
                        if val<dist[pos]:
                            dist[pos]=val
                nu=int(gcd(m,a,b)>1)
                ordered=sorted(dist)
                g=before
                before+=1
                for last in range(b+1,2*G):
                    if last>=dist[last%m]:
                        continue
                    g+=1
                    c=last+1
                    q=last//m+1
                    d=bisect_left(ordered,c+m)
                    for key,spec in specs.items():
                        if g<=spec['max_genus'] and q*m-c>=spec['min_slack']:
                            totals[key].add(m,a,b,c,g,q,d,nu)
                    if g<=G0 and nu==0:
                        coprime.add(m,a,b,c,g,q,d,nu)
                    if g==G:
                        break
    return {k:v.report() for k,v in totals.items()},coprime.report()


def via_deleted_generators(G):
    # All semigroups up to genus G, descending by deleting a primitive >= c.
    width=3*G+3
    tiers=[frozenset({})]
    r=Data()
    sizes=[]
    for g in range(G+1):
        sizes.append(len(tiers))
        descendants=[]
        for gaps in tiers:
            c=max(gaps,default=-1)+1
            m=next(k for k in range(1,G+2) if k not in gaps)
            small=sorted(set(range(1,c))-gaps)
            allpos=set(range(1,c+m))-gaps
            sums={x+y for x in small for y in small if x+y<c+m}
            if c==0:
                allpos={1}
            prim=allpos-sums
            left=sorted(x for x in prim if x<c)
            if len(left)==3:
                mm,a,b=left
                assert mm==m
                r.add(m,a,b,c,g,1+(c-1)//m,len(sums.intersection(range(c,c+m))),
                      int(gcd(m,a,b)>1))
            if g<G:
                for k in prim:
                    if c<=k<width:
                        descendants.append(gaps|{k})
        tiers=descendants
    return sizes,r.report()


if __name__=='__main__':
    from pathlib import Path
    import json,time
    from independent_A import census
    start=time.process_time()
    specs={n:json.loads(Path('../paper-private/cases/A/'+n+'.json').read_bytes())
           for n in ('base','correction','stress')}
    expected=json.loads(Path('predictions.json').read_text())['A']
    sizes,tiny=via_deleted_generators(16)
    assert tiny==census(16,0)
    print('Whole semigroup tree populations through genus 16',sizes,flush=True)
    out,wrong=scan(specs)
    assert out==expected
    for n,a in out.items():
        print(n,len(a['census']),sum(v[1] for v in a['census']),
              sum(v[2] for v in a['census']),len(a['near']),flush=True)
    Path('control-coprime.json').write_text(json.dumps(wrong))
    print('Alternative enumeration CPU',time.process_time()-start)
