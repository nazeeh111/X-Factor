from pathlib import Path
import sys,json,itertools
base=Path('support/frontiers/scheduling')
sys.path.insert(0,str(base))
import replay as r
rows=r.data()
payload=r.validate(rows)
flex=json.loads((base/'profile.json').read_text())['possible_swaps_by_machine']
payload+=' '.join(str(sum(1<<i for i in f)) for f in flex)+'\n'
old=r.read_proof((base/'certificate.txt').read_text(),rows)
allpairs={(1<<i)|(1<<j):(i,j) for i,j in itertools.combinations(range(15),2)}
free={k for k in allpairs if not any(k&m==m for w,m in old)}
assert len(free)==49 and r.coverage(old,0)[13]==len(free)
print("open",[(m,allpairs[m]) for m in sorted(free)],flush=True)
if sys.argv[1]=='prepare':
    source=(base/'search.cpp').read_text().replace('int restricted,','int budget, restricted,').replace('calls>1000000','calls>budget').replace('scanf("%d%d%d%d",&width,&restricted,&beam,&rule)==4','scanf("%d%d%d%d%d",&width,&restricted,&beam,&rule,&budget)==5').replace('else if (search(s)!=-1) return 1;', '''else if (search(s)!=-1) {fprintf(stderr,"skip %d %d %zu\\n",restricted,calls,trace.size());continue;}
        fprintf(stderr,"done %d %d %zu\\n",restricted,calls,trace.size());''').replace('printf("\\n");\n    }','printf("\\n"); fflush(stdout);\n    }')
    Path('build/attempt.cpp').write_text(source)
elif sys.argv[1]=='requests':
    limit,beam,rule=map(int,sys.argv[2:5])
    selected=set(map(int,sys.argv[5:])) or free
    assert selected<=free
    Path('build/in').write_text(payload+''.join(f'0 {k} {beam} {rule} {limit}\n' for k in sorted(selected)))
elif sys.argv[1]=='check':
    cases=r.read_proof(Path(sys.argv[2]).read_text(),rows)
    assert all(w==0 and k in free for w,k in cases)
    for h in (1782,1783):
        r.check(Path('build/check'),payload,cases,h)
    print("additional",len(cases),sorted(allpairs[k] for w,k in cases))
    print("unresolved",sorted(free-{k for w,k in cases}))
