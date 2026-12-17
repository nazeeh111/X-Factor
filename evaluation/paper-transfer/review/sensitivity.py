"""Ablation controls outside the frozen participant instances. No changes to keys."""
from pathlib import Path
from copy import deepcopy
from collections import Counter
import json,time
import independent_A as exact
import independent_B as physics
import independent_C as engineering
from assess import HERE, CASES, get


def A(p):
    filtered=exact.census(79,1)
    stressed=p['stress']
    assert filtered['near']==[row for row in stressed['near'] if row[4]%row[1]!=0]
    assert p['base']['near']==[row for row in stressed['near'] if row[0]<=60]
    return {'at_79_positive_slack':len(filtered['near']),
            'least_positive_slack_exception_genus':min(r[0] for r in filtered['near']),
            'at_79_by_depth':dict(Counter((c-1)//m+1 for _,m,_,_,c,*_ in stressed['near'])),
            'eligible_at_79_positive_slack':sum(n for _,n,u in filtered['census'])}


def B(p):
    d=get(CASES/'B/base.json')
    stress=get(CASES/'B/stress.json')
    extra=[v for v in stress['links'] if v not in d['links']]
    def stats(x):
        return {'mean':x['fit'][0],'u':x['fit'][1],'f':x['tenths']/10,
                'tail':x['expanded'][-1],'max_scaled_residual':max(map(abs,x['residuals']))*10/x['tenths'],
                'negative_weights':len([w for w in x['weights'] if w<0]),
                'tau':x['floor'][0],'floor_mean':x['floor'][1]}
    result={k:stats(v) for k,v in p.items()}
    for k,add in enumerate(extra):
        result[f'only_extra_{k+1}']=stats(physics.answer(dict(d,links=d['links']+[add])))
    result['no_links']=stats(physics.answer(dict(d,links=[])))
    alternate=deepcopy(d)
    alternate['obs'][4][1]=78
    result['open_table']=stats(physics.answer(alternate))
    # Exercise the zero extra-scatter branch on a compatible uniform sample.
    x=deepcopy(d)
    x['obs']=[[d['obs'][0][0],s] for _,s in d['obs']]
    equal=physics.answer(x)
    assert equal['floor'][0]==0 and equal['tenths']==10 and equal['expanded'][3]==1
    return result


def C(p):
    d=get(CASES/'C/base.json')
    stress=get(CASES/'C/stress.json')
    result={}
    for t in [d['taper'],stress['taper']]:
        for k in [d['harmonic'],stress['harmonic']]:
            data=dict(d,taper=t,harmonic=k)
            q=engineering.answer(data)
            reference=p['base' if t==d['taper'] else 'stress']
            assert {a:b for a,b in q.items() if a!='crossings'}=={
                a:b for a,b in reference.items() if a!='crossings'}
            result[f'{t}_{k}']=q['crossings']
    for n,pred in p.items():
        result[n+'_max_excess_pct']=[max(100*(x[i]/y[i]-1) for x,y in
                                      zip(pred['cubic'],pred['ritz'])) for i in range(3)]
    return result


if __name__=='__main__':
    start=time.process_time()
    pred=get(HERE/'predictions.json')
    out={}
    for c,calc in zip('ABC',(A,B,C)):
        out[c]=calc(pred[c])
        print(c,out[c],flush=True)
    (HERE/'sensitivity.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Sensitivity CPU',time.process_time()-start)
