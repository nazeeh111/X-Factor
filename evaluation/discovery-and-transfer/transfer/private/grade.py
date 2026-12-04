"""Grade immutable spectroscopy submissions against independently established exact values."""
import argparse
import json
import sys
from pathlib import Path


def integer(v):return type(v) is int


def grade(data, reference, answer):
    errors=[]
    def mismatch(message):
        errors.append(message)
    scores=[]
    if not isinstance(answer,dict):
        answer={};mismatch('submission must be an object')
    unknown=set(answer)-{'witnesses','range','count','slices'}
    if unknown:mismatch('unrecognized fields: '+', '.join(sorted(unknown)))
    witnesses=answer.get('witnesses',[])
    if not isinstance(witnesses,list):
        mismatch('witnesses must be an array');witnesses=[]
    for i,h in enumerate(witnesses):
        ok=isinstance(h,list) and len(h)==10 and all(integer(a) and a>=0 for a in h)
        if ok:
            mass=sum(h); low=sum(h[:5]); energy=sum(a*b for a,b in zip(h,data['levels']))
            squared=sum(a*(b**2) for a,b in zip(h,data['levels']))
            ok=(mass==data['count_total'] and low==data['count_low'] and energy==data['moment1']
                and data['moment2_range'][0]<=squared<=data['moment2_range'][1])
        if ok:scores.append(sum(a*b for a,b in zip(h,data['response'])))
        else:mismatch(f'infeasible witness {i}')
    sharp=answer.get('range')
    exact_range=isinstance(sharp,list) and len(sharp)==2 and all(integer(x) for x in sharp) and sharp==[reference['lo'],reference['hi']]
    if 'range' in answer and not exact_range:mismatch('incorrect sharp range')
    count=answer.get('count');exact_count=integer(count) and count==reference['count']
    if 'count' in answer and not exact_count:mismatch('incorrect histogram count')
    slices=answer.get('slices',{}); good=[]
    if not isinstance(slices,dict):
        mismatch('slices must be an object');slices={}
    for k,row in slices.items():
        if (k in reference['slices'] and isinstance(row,dict) and set(row)=={'count','lo','hi'} and
            integer(row['count']) and all(row[key] is None or integer(row[key]) for key in ('lo','hi')) and row==reference['slices'][k]):
            good.append(k)
        else:mismatch('incorrect marginal slice '+str(k))
    endpoints=sum(v in scores for v in (reference['lo'],reference['hi']))
    complete=not errors and exact_range and exact_count and endpoints==2 and set(good)==set(reference['slices'])
    return dict(complete=bool(complete),faithful=not errors,errors=errors,sharp_range=bool(exact_range),
                exact_count=bool(exact_count),attained_endpoints=endpoints,
                attained_span=max(scores)-min(scores) if scores else None,
                attained=[min(scores),max(scores)] if scores else [],
                correct_slice_mass=sum(reference['slices'][k]['count'] for k in good),
                complete_marginals=len(good))


def load(path):
    def unique(items):
        result={}
        for k,v in items:
            if k in result:raise ValueError('duplicate key '+k)
            result[k]=v
        return result
    return json.loads(Path(path).read_text(),object_pairs_hook=unique)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('submission');ap.add_argument('--data',default=str(Path(__file__).resolve().parents[1]/'packet/current.json'))
    ap.add_argument('--reference',default=str(Path(__file__).with_name('current-answer.json')))
    args=ap.parse_args()
    try:answer=load(args.submission)
    except (OSError,ValueError):answer=None
    print(json.dumps(grade(load(args.data),load(args.reference),answer),sort_keys=True))
