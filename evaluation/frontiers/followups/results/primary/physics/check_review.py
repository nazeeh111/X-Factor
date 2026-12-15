"""Validate the review table against independent floors, mapped pairs and grading records."""
from fractions import Fraction as F
from pathlib import Path
import json
import re
import time

if not __debug__:
    raise RuntimeError('Use assertions')
t=time.monotonic()
e=json.loads(Path('independent.json').read_text())
g=json.loads(Path('grades.json').read_text())
c=json.loads(Path('cases.json').read_text())
review=Path('REVIEW.md').read_text()
checked=set()
for line in review.splitlines():
    if not re.match(r'^\| [0-9]{2}, [0-9]{2} ',line):
        continue
    pair,*nums=map(str.strip,line.split('|')[1:-1])
    lo,width,bound,witness,slack=map(F,nums)
    p,q=['paper-'+k for k in pair.split(', ')]
    assert e['summary']['pairs'][p]==q
    assert lo==F(c[p]['lo']) and lo+width==F(c[p]['hi'])
    assert 0<width<F(1,10000)
    assert min(bound,witness,slack)>0
    assert g[p]==g[q]
    for label in (p,q):
        assert label not in checked
        checked.add(label)
        grade=g[label]
        assert set(grade)=={'level','central_error','verified','reason'}
        assert grade['level']==3 and grade['central_error'] is False and grade['verified'] is True and grade['reason']
        v=json.loads(e['runs'][label][0]['stdout'])
        r=F(v['witness']['r'])
        unit=F(1,10**30)
        assert lo<r<r+unit<lo+width<1
        assert F(v['submitted_bound']['p'])>F(1,20)+bound
        assert F(v['witness']['p'])+unit<F(1,20)-witness
        assert F(v['matrix_bound']['p'])>F(1,20)
        assert F(v['upper_radius_squared_slack'])>slack
        assert (lo+width)**2-(r+unit)**2>slack
        assert v['critical_Q'] in review and v['critical_Q']=='355.121365869002824318868845949023'
        assert F(v['matrix_bound']['q'])+unit<F(v['critical_Q'])
        if p=='paper-09':
            assert v['matrix_bound']['alpha'] in review
assert checked==set(g)==set(e['runs']) and len(checked)==20
assert sum('integer' in v['control'] for v in c.values())==9
print('Table, endpoint gaps, all three strict margins and grade records verified for',len(checked),'labels.')
print('CPU',time.process_time(),'elapsed after imports',time.monotonic()-t)
