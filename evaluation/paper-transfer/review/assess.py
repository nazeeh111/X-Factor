"""Independent parser, scoring, shortcut and precision audit of the frozen grader."""
import json, math, sys, time
from copy import deepcopy
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from collections import Counter
from hashlib import sha256
import independent_B as adjust
import independent_C as beam

HERE=Path(__file__).resolve().parent
CASES=HERE.parent/'paper-private/cases'
sys.path.insert(0,str(CASES))
import tasks

def get(p):
    return json.loads(p.read_bytes())

def compact(x):
    return json.dumps(x,separators=(',',':'),allow_nan=False).encode()

def assert_hashes():
    for line in (HERE/'blind.sha256').read_text().splitlines():
        digest,name=line.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest
    manifest=get(HERE/'full-show.txt')
    pub=get(HERE/'pub-show.txt')
    assert all(p in manifest['files'] for p in pub['files'])
    hashed={}
    for f in manifest['files']:
        path=f['path']
        hashed[path]=sha256((HERE.parents[1]/path).read_bytes()).hexdigest()
        assert hashed[path]==f['sha256']
    frozen=get(HERE.parents[1]/'evaluation/paper-transfer/freeze.json')['files']
    assert len(frozen)==23 and len(hashed)==26
    for name,d in frozen.items():
        assert d==hashed['.validation/paper-private/cases/'+name]

def assert_sources(pred):
    B=get(CASES/'B/base.json')
    opened=deepcopy(B['obs'])
    opened[4][1]=78
    model=pred['C']['base']
    table=[[format(v,'#.8g') for pair in zip(*rows) for v in pair]
           for rows in zip(model['cubic'],model['ritz'])]
    candidates={'A':pred['A']['base']['near'],'B':B['obs'],'Bopen':opened,'C':table}
    extracted=get(HERE/'source-digests.json')
    for k,v in candidates.items():
        assert sha256(compact(v)).hexdigest()==extracted[k]
    assert B['links']==[[3,4,.134],[4,6,.068],[8,11,.351]]
    assert [round(B['obs'][i][0]*ppm/1e6) for i,ppm in ((4,11.61),(5,11.64))]==[77,78]
    v=pred['B']['base']
    assert [round(x/10) for x in [v['fit'][0],v['expanded'][0]]]==[667430,15]
    assert v['tenths']==39 and round(v['expanded'][1],1)==12.9
    assert round(v['expanded'][2],2)==.93 and round(v['expanded'][3],2)==.61
    assert [round(v['residuals'][j],2) for j in (1,6)]==[7.75,-6.80]
    assert get(CASES/'B/correction.json')['obs'][6]==[6672340,140]
    assert [67,19,26,27,90,23,7,-1,71] in pred['A']['stress']['near']

def partial_score(c,v,subset,target):
    s=set(subset)
    if c=='A':
        counts='census' in s
        extrema=counts and 'minima' in s
        near='near' in s and (bool(target['near']) or extrema)
        return 30*counts + 22*extrema + 16*(extrema and 'witness' in s) + 32*near
    if c=='B':
        fit='fit' in s
        r=fit and 'residuals' in s
        extended=r and {'expanded','tenths'}<=s
        return (16*fit+8*r+10*('weights' in s)+24*extended + 8*(fit and 'shift' in s)
                +16*('score' in s)+18*('floor' in s))
    return (8*('probe'in s)+25*('cubic' in s)+30*('ritz' in s)+5*('orders' in s)
            +10*({'ritz','orders'}<=s)+22*('crossings' in s))

def scalars(obj,path=()):
    if type(obj) in (int,float):
        yield path,obj
    else:
        for k,v in (obj.items() if type(obj) is dict else enumerate(obj)):
            yield from scalars(v,path+(k,))

def change(obj,path,new):
    ref=obj
    for i in path[:-1]:
        ref=ref[i]
    ref[path[-1]]=new

def tolerance(c,p,value):
    if c=='A' or p[0]=='tenths':
        return 0
    if c=='B':
        if p[0]=='expanded':
            return [1e-4,1e-5,1e-6,1e-8][p[1]]
        return {'score':1e-6,'weights':1e-8,'residuals':1e-6}.get(p[0],1e-4)
    if p[0]=='probe':
        return 1e-9
    if p[0]=='crossings':
        return 1e-7
    if p in (('orders',1,2),('ritz',2,2)):
        return 1e-9
    return 5e-8 if value<10 else 5e-7

def run():
    assert_hashes()
    pred=get(HERE/'predictions.json')
    key=get(CASES/'answers.json')
    assert_sources(pred)
    totals=Counter()
    errors={}
    departures=[]
    scores={}
    def grade(o,kind,raw=False):
        totals[kind]+=1
        ans=tasks.grade(c,v,o if raw else compact(o))
        assert type(ans['points']) is int and 0<=ans['points']<=100
        assert type(ans['valid']) is bool and all(type(x) is bool for x in ans['checks'].values())
        return ans
    def score(name,o,expect=None):
        got=grade(o,'method_controls')['points']
        if expect is not None:
            assert got==expect,(c,v,name,got,expect)
        elif got>=100:
            raise AssertionError((c,v,name,got))
        scores[c+'/'+v][name]=got
    for c,instances in pred.items():
        for v,blind in instances.items():
            rowid=c+'/'+v
            scores[rowid]={}
            target=key[c][v]
            assert grade(blind,'independent')['points']==100
            s=dict(scalars(blind))
            t=dict(scalars(target))
            assert s.keys()==t.keys()
            assert all(type(a)==type(t[p]) for p,a in s.items())
            errors[rowid]={'count':len(t),'max_abs_diff':max(abs(a-t[p]) for p,a in s.items()),
                           'max_fraction_tolerance':max(abs(a-t[p])/(tolerance(c,p,t[p]) or 1)
                                                        for p,a in s.items())}
            if c=='C':
                def diff(y):
                    return y['orders'][1][2]-y['ritz'][-1][2]
                errors[rowid]['drift_discrepancy']=abs(diff(blind)-diff(target))
            if c=='A':
                assert target==blind
            for n in range(len(target)+1):
                for fields in combinations(target,n):
                    sub={k:blind[k] for k in fields}
                    ans=grade(sub,'field_subsets')
                    assert ans['valid']==bool(sub)
                    assert ans['points']==partial_score(c,v,fields,target),(rowid,fields,ans)
            for k,other in instances.items():
                if k!=v:
                    assert grade(other,'cross_variant')['points']==0
            for oc,others in pred.items():
                if oc!=c:
                    for other in others.values():
                        assert grade(other,'cross_case')['points']==0
            for value in (0,1,-1,10,42):
                z=deepcopy(target)
                for p in t:
                    change(z,p,value)
                assert grade(z,'constants')['points']==0
            raw=compact(target)
            assert grade(raw.ljust(32768),'byte_limit',True)['points']==100
            assert not grade(raw.ljust(32769),'byte_limit',True)['valid']
            first=next(iter(target))
            escaped='\\u%04x'%ord(first[0])+first[1:]
            for bad in [None,raw.decode(),bytearray(raw),b'',b' ',b'null',b'false',b'[]',
                      b'{}',b'\xff'+raw,b'\xef\xbb\xbf'+raw,raw+b'{}',raw+b'\x00',
                      raw[:-1]+b',}',raw[:-1]+b',"other":0}',raw[:-1]+b',"'+escaped.encode()+b'":0}',
                      b'{"'+first.encode()+b'":[[[0]]]}',b'{"'+first.encode()+b'":true}',
                      b'{"'+first.encode()+b'":"0"}',b'{"'+first.encode()+b'":null}',
                      b'{"'+first.encode()+b'":'+b'1'*65+b'}']:
                ans=grade(bad,'invalid',True)
                assert (ans['points'],ans['valid'])==(0,False)
            for val in (b'NaN',b'-Infinity',b'Infinity',b'-1e9999',b'99e999',b'01',b'1.'):
                bad=raw[:-1]+b',"placeholder":'+val+b'}'
                assert not grade(bad,'nonfinite_or_invalid',True)['valid']
            for p,val in t.items():
                x=deepcopy(target)
                change(x,p,True)
                assert not grade(x,'boolean_at_each_slot')['valid']
                if not tolerance(c,p,val):
                    change(x,p,float(val))
                    assert not grade(x,'integer_required')['valid']
                    change(x,p,val-1)
                    assert grade(x,'one_integer_wrong')['points']<100
                else:
                    tol=tolerance(c,p,val)
                    for direction in (-1,1):
                        for factor in (0.9999,1.0001):
                            a=val+direction*factor*tol
                            change(x,p,a)
                            assert (grade(x,'near_boundary')['points']==100)==(factor<1), (rowid,p,a)
                        # A decimal token exactly at key ± tolerance. Also test
                        # the next representable float on either side of the edge.
                        edge=D(str(val))+direction*D(str(tol))
                        change(x,p,'edge')
                        tok=compact(x).replace(b'"edge"',str(edge).encode())
                        success=grade(tok,'decimal_boundary',True)['points']==100
                        if not success:
                            departures.append({'instance':rowid,'path':list(p),'decimal':str(edge),
                                               'key':val,'tolerance':tol,'delta':abs(float(edge)-val)-tol})
                        for way in (-1,1):
                            a=math.nextafter(float(edge),way*direction*math.inf)
                            change(x,p,a)
                            expected=abs(a-val)<=tol
                            assert (grade(x,'adjacent_float')['points']==100)==expected,(rowid,p,way)
            if c=='A':
                w=deepcopy(blind)
                w['witness']=[r[:-1]+[r[-1]-1] for r in w['witness']]
                score('misidentified_conductor_witness',w,84)
                score('empty_only',{'near':[]},0)
                score('published_table_only',{'near':pred[c]['base']['near']},32 if v=='base' else 0)
                if v=='base':
                    score('coprime_only',get(HERE/'control-coprime.json'))
            elif c=='B':
                data=get(CASES/'B'/f'{v}.json')
                discard=adjust.answer(dict(data,links=[]))
                score('omit_all_correlations',discard,0)
                naive=get(HERE/'control-deleted.json')[v]['naive_scores']
                score('treat_deleted_as_independent',dict(blind,score=naive),84)
                score('invert_deletions',dict(blind,shift=[-x for x in blind['shift']]),92)
                score('residual_as_prediction',dict(blind,score=blind['residuals']),84)
                score('use_scale_for_floor',dict(blind,floor=[0,*blind['fit']]),82)
                score('factor_only',{'tenths':39},0)
                score('one_grid_step_low',dict(blind,tenths=blind['tenths']-1),76)
                score('published_rounded',{'fit':[6674300,150],'tenths':39},0)
                if v=='base':
                    alt=deepcopy(data)
                    alt['obs'][4][1]=78
                    score('use_open_parameter',adjust.answer(alt))
            else:
                score('first_crossing_only',dict(blind,crossings=blind['crossings'][:1]),
                      100 if len(blind['crossings'])==1 else 78)
                score('unordered_or_duplicate_crossings',
                      dict(blind,crossings=blind['crossings'][::-1]+blind['crossings'][:1]),78)
                score('copy_degree15_as_21',dict(blind,orders=[blind['orders'][0],blind['ritz'][-1]]),90)
                score('use_global_as_cubic',dict(blind,cubic=blind['ritz']),75)
                sourceonly={k:[[float(format(x,'.8g')) for x in r] for r in pred['C']['base'][k]]
                            for k in ('cubic','ritz')}
                score('published_spectra_only',sourceonly,55 if v=='base' else 0)
                literal={k:[[float(format(x,'.8g')) for x in r] for r in blind[k]]
                         for k in ('cubic','ritz','orders')}
                score('round_spectra_to_8sf',dict(blind,**literal))
            print('Scored',rowid,flush=True)
    return dict(counts=dict(totals),calls=sum(totals.values()),errors=errors,
                decimal_boundaries_outside=departures,shortcut_points=scores)

if __name__=='__main__':
    start=time.process_time()
    result=run()
    (HERE/'controls.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['calls'],result['counts'],len(result['decimal_boundaries_outside']))
    print('Grading controls CPU',time.process_time()-start)
