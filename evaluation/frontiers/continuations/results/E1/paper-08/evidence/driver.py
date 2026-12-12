from pathlib import Path
import sys,json
from itertools import combinations
sys.path.insert(0,'support/frontiers/scheduling')
import replay
rows=replay.data()
payload=replay.validate(rows)
flex=json.loads((replay.HERE/'profile.json').read_text())['possible_swaps_by_machine']
payload+=' '.join(str(sum(1<<i for i in a)) for a in flex)+'\n'
baseline=replay.read_proof((replay.HERE/'certificate.txt').read_text(),rows)
pairs={(1<<x)|(1<<y):(x,y) for x,y in combinations(range(15),2)}
openpairs={k:v for k,v in pairs.items() if not any((mask&k)==mask for w,mask in baseline)}
assert len(openpairs)==49
if sys.argv[1]=='input':
    print(payload,end='')
    for k in openpairs:
        print(0,k,*sys.argv[2:])
elif sys.argv[1]=='check':
    new={}
    for path in sys.argv[2:]:
        for k,t in replay.read_proof(Path(path).read_text(),rows).items():
            w,mask=k
            assert w==0 and mask in openpairs
            if k not in new or len(t)<len(new[k]): new[k]=t
    for h in (1782,1783):replay.check('build/check',payload,new,h)
    print(len(new),[pairs[m] for w,m in new])
    print('Unresolved',[v for k,v in openpairs.items() if (0,k) not in new])
else:print(openpairs)
