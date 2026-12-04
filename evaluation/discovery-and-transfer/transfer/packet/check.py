"""Check a submitted population against the stated observations, using exact integers."""
import json
from pathlib import Path
import sys

def measure(d, h):
    if not isinstance(h,list) or len(h)!=len(d['levels']) or any(type(x) is not int or x<0 for x in h):
        raise ValueError('Expected one nonnegative integer per level.')
    e=d['levels']
    if sum(h)!=d['count_total'] or sum(h[:5])!=d['count_low']:
        raise ValueError('Particle count mismatch.')
    if sum(a*b for a,b in zip(h,e))!=d['moment1']:
        raise ValueError('First moment mismatch.')
    q=sum(a*b*b for a,b in zip(h,e))
    if not d['moment2_range'][0] <= q <= d['moment2_range'][1]:
        raise ValueError('Second moment outside interval.')
    return sum(a*b for a,b in zip(h,d['response']))

def witnesses(d, final):
    values=final.get('witnesses',[])
    if not isinstance(values,list):raise ValueError('witnesses must be an array.')
    return [measure(d,h) for h in values]

if __name__=='__main__':
    data=json.loads(Path('current.json').read_text())
    if len(sys.argv)==2:
        answer=json.loads(Path(sys.argv[1]).read_text())
        print(json.dumps({'attained_responses':witnesses(data,answer)}))
    elif len(sys.argv)==1:
        request=json.load(sys.stdin)
        try:
            values=witnesses(data,request['response']['certificate'])
            if not values:raise ValueError('No population witness.')
            span=max(values)-min(values)
            result=dict(status='partial',verified_claim=f'Feasible populations attain {min(values)} and {max(values)}.',detail='Verified observations and response using integer arithmetic.',progress_metric=dict(name='attained response spread',direction='max',scope='this measurement release',value=span))
        except (ValueError,TypeError,KeyError,AttributeError) as e:
            result=dict(status='unresolved',detail=str(e))
        print(json.dumps(result))
