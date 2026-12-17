"""Alter the archived evidence in memory and challenge the coverage checker."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import re
from replay import command,plan,stored,recorded_receipt,controls
from audit import inspect
from stage import HERE,check,manifest,require,verify_prior

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frontiers',type=Path,default=HERE.parent.parent)
    p.add_argument('--review221',type=Path)
    a=p.parse_args()
    base=a.frontiers.resolve()
    parent=(a.review221 or base/'cube221/review').resolve()
    check(HERE,manifest(HERE/'proof.sha256'))
    verify_prior(base,parent)
    jobs=plan()
    logs=stored(base,parent,jobs)
    def audit(data,records):
        with redirect_stdout(StringIO()):inspect(data,records)
    audit(logs,jobs)
    rejected=[]
    def fails(name,operation):
        try:operation()
        except ValueError:
            rejected.append(name)
            print('Rejected',name)
            return
        raise AssertionError('accepted mutation '+name)
    def change(label,key,old,new):
        require(old in logs[key],'missing negative test position')
        data=dict(logs)
        data[key]=logs[key].replace(old,new)
        fails(label,lambda:audit(data,jobs))
    change('missing Q6 member','parity','n=28 members=21436','n=28 members=21435')
    change('sparse order-55 generation','generate55','stride=1','stride=2')
    change('wrong first split','batches','overall=1077749','overall=1077748')
    change('incorrect high-edge classes','assign','x49 extra=0 count=8864','x49 extra=0 count=8863')
    upper=next(j for j in jobs if j['path']=='q7-57.bin')
    low=next(j for j in jobs if j['path']=='batch/x45.bin')
    change('nonunit stride',upper['name'],'stride=1','stride=4')
    change('changed cap ordering',low['name'],'Priority threshold=48','Priority threshold=47')
    key=low['name']
    maximum=re.search(r'best=-?\d+$',logs[key])[0]
    change('unresolved order-111 attachment',key,maximum,'best=111')
    data=dict(logs)
    data[key]='\n'.join(data[key].splitlines()[:-1])
    fails('truncated completion',lambda:audit(data,jobs))
    fails('missing interval',lambda:audit(logs,[j for j in jobs if j!=low]))
    fails('duplicate interval',lambda:audit(logs,jobs+[dict(low,name='overlap')]))
    altered=[dict(j,start=j['start']+1) if j==upper else j for j in jobs]
    fails('one missing first mask',lambda:audit(logs,altered))
    high=next(j for j in jobs if j['path'].startswith('bands/'))
    key_high=high['name']
    change('surviving attachment in a row search',key_high,'further111=0','further111=1')
    change('wrong step in a row search',key_high,'step=1','step=2')
    change('inconsistent refined count',key_high,'evals=0','evals=1')
    removed=[j for j in jobs if j['path']!=high['path']]
    fails('one high-edge group absent',lambda:audit(logs,removed))
    control=json.loads((HERE/'logs'/(key+'.log')).read_text().splitlines()[-1])
    for title,field,value in [('failed child','exit',1),('unexpected invocation','command',['./rank','55'])]:
        item=dict(control);item[field]=value
        fails(title,lambda:recorded_receipt(key,item,command(low)))
    for label,key,old,new in [
            ('lost charged row example','rowsactive','retained=16','retained=15'),
            ('lost positive-width control','rowsneutral','positive width=57','positive width=56'),
            ('local price disagreement','chargefast','credit=230','credit=229'),
            ('changed label control','vacancies','loses 19','loses 18'),
            ('overlarge diagonal corner','diagonal','maximum 48','maximum 49'),
            ('bad cardinality tie count','boundaries','ties=3505','ties=3504')]:
        data=dict(logs)
        require(old in data[key],'bad control test position')
        data[key]=data[key].replace(old,new)
        fails(label,lambda:controls(data))
    print('Total rejected evidence mutations',len(rejected))
if __name__=='__main__':
    main()
