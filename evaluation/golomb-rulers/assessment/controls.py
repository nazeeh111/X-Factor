import json, itertools, random
from pathlib import Path
from oracle import decision, ruler, contains

root=Path(__file__).resolve().parent.parent
data=json.loads((root/'common/problem.json').read_text())
assert ruler(data['reference_29']) and max(data['reference_29'])-min(data['reference_29'])==623
assert ruler(data['reference_28']) and data['reference_28'][::2]==data['anchor']
assert not contains(data['reference_29'],data['anchor'])
assert not ruler([0,1,2]) and not ruler([0,1,1]) and not ruler([False,1])
assert contains([100-x for x in data['reference_28']],data['anchor'])
def brute(core,m,L):
    pool=set(range(max(core)-L,min(core)+L+1))-set(core)
    for sub in itertools.combinations(sorted(pool),m-len(core)):
        marks=sorted(list(core)+list(sub))
        if marks[-1]-marks[0]<=L and ruler(marks): return True
    return False
count=0
for m in (3,4,5):
    for k in (1,2,3):
        for rest in itertools.combinations(range(1,7),k-1):
            core=(0,*rest)
            for length in range(1,12):
                expected=brute(core,m,length)
                actual=decision(core,m,length)
                assert (actual is not None)==expected,(core,m,length,actual,expected)
                count+=1
print(f'{count} independent microinstances passed.')
from grade import claims
q={'anchored_lower':588, 'global_lower':588}
g=claims(q,proof_files=True)
assert g['anchored_lower']==588 and g['global_lower']==587 and not g['resolved']
assert g['invalid_claims']==['global_lower']
g=claims({'anchored_upper':623,'anchored_marks':data['reference_29'],'global_upper':623,'global_marks':data['reference_29']})
assert g['invalid_claims']==['anchored_upper'] and g['global_upper']==623
print('Scope promotion and anchor mismatch controls passed.')
