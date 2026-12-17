"""Run after key access. Replicate assertions with controls built in the task-audit directory."""
import copy, json, itertools, os
import subprocess, sys
import tasks
from math import gcd
def read(name):
    with open(name) as f:
        return json.load(f)
def cli(task,stage,raw):
    out=subprocess.run([sys.executable,'-B','-S','tasks.py','grade',task,str(stage)],input=raw,stdout=subprocess.PIPE,check=True)
    return json.loads(out.stdout)
def encode(a):
    return json.dumps(a,separators=(',',':')).encode()
def check(task,stage,a):
    raw=encode(a)
    r=tasks.grade(task,stage,tasks.decode(raw))
    assert isinstance(r['score'],float)
    assert r['complete']==all(r['checks'].values())==(r['score']==1)
    if len(raw)<=32768:
        assert tasks.grade(task,stage,a)==r
    return r
def summary(task,stage,a):
    r=check(task,stage,a)
    return (r['score'],[k for k,v in r['checks'].items() if v])
def targets(a):
    for k,v in a.items():
        def traverse(w,path):
            if isinstance(w,list):
                for j,x in enumerate(w):
                    yield from traverse(x,path+[j])
            else:
                yield path,w
        yield from traverse(v,[k])
def replace(a,path,new):
    b=copy.deepcopy(a)
    t=b
    for k in path[:-1]:
        t=t[k]
    t[path[-1]]=new
    return b
def labels(i,orig,updated):
    fields=json.loads(next(line for line in open(f'R0{i}.2.txt') if line.startswith('[')))
    unchanged=['local','span','nominal'][i-1]
    return ['keep' if k==unchanged else 'confirm' if orig.get(k)==updated.get(k) else 'revise' for k in fields]

def own_answers():
    a=[json.loads(s) for s in open("before_ab.txt") if s.startswith("{")]
    c=open('before_c.txt').read()
    assert 'eligible 92680' in c
    a[2].update(span=[8,27],control=10257781,period=[732692,732754],forecast=[[2198092,2198246]],first=[8,732700],last=[-8,732746])
    a[3].update(span=[8,27],control=10257781,period=[732692,732746],forecast=[[2198092,2198200],[2198210,2198222]],first=[8,732700],last=[16,732746])
    a.append(dict(point=5750,stock=6199,nominal=2366,count=2,taps=[12,9,3,-1,-1],tier=4227,stress=[-917,-1],lower=4227,probes=[-250,750,-923,-789]))
    a.append(dict(point=4000,stock=6750,nominal=2366,count=2,taps=[14,9,3,-2,-1],tier=4271,stress=[-409,1],lower=4271,probes=[-250,750,-790,-414]))
    for i in (1,2,3):
        a[2*i-1].update(audit=labels(i,*a[2*i-2:2*i]))
    return a

def main():
    own=own_answers()
    fx=read('freeze.json')
    shortcuts=read('shortcuts.json')
    for task,info in fx['tasks'].items():
        i=int(task[-1])
        a,b=own[2*i-2:2*i]
        for stage,c in enumerate([a,b],1):
            print(task,stage,'alternate exact answers',check(task,stage,c)['score'])
            assert check(task,stage,c)['complete']
            assert cli(task,stage,encode(c))==check(task,stage,c)
            for attack in ({'score':1},{'complete':True},{'checks':[]},{'s01':True},{'a01':True}):
                assert check(task,stage,c|attack)['score']==0
            for name in c:
                pruned={k:v for k,v in c.items() if k!=name}
                r=check(task,stage,pruned)
                science=info['science_points_in_check_order']
                units=sum(w for j,w in enumerate(science,1) if r['checks'][f's{j:02d}'])
                audits=sum(int(v) for k,v in r['checks'].items() if k.startswith('a'))
                assert r['score']==(units*(100 if stage==1 else 80)+500*audits)/10000
                assert not r['complete']
            # Exercise every leaf against numerically equal bool/invalid types and transport errors.
            n=0
            for path,x in targets(c):
                for y in (False,True,None,str(x) if type(x)==int else 0,[],{},1.0,-10**9-1,10**9+1):
                    mutated=replace(c,path,y)
                    r=check(task,stage,mutated)
                    assert not r['complete'], (task,stage,path,y)
                    if type(y) in {dict,float} or type(y)==int and abs(y)>10**9:
                        assert r['score']==0
                    n+=1
            print('failed completion in all type mutants',n)
            for v in [32768,32769]:
                raw=encode(c).ljust(v,b' ')
                r=tasks.grade(task,stage,tasks.decode(raw))
                assert r['complete']==(v==32768)
                if task=='R02' and stage==2:
                    assert cli(task,stage,raw)==r
            print('shortcuts',[(name,summary(task,stage,probe)) for name,probe in shortcuts[f'{task}.{stage}'].items()])
        fields=json.loads(next(line for line in open(f'{task}.2.txt') if line.startswith('[')))
        declared=next(k for k,z in zip(fields,b['audit']) if z=='keep')
        guess=['keep' if k==declared else 'revise' for k in fields]
        print(task,'stage 2 fixed-guess correction',summary(task,2,b|dict(audit=guess)))
        print('prior verbatim',summary(task,2,a))
        print('prior + fixed labels',summary(task,2,a|dict(audit=guess)))
        print('prior + true labels',summary(task,2,a|dict(audit=b['audit'])))
        print('only audit',summary(task,2,dict(audit=b['audit'])))
        assert check(task,2,dict(audit=b['audit']))['score']==0
        # Avoid repeatedly enumerating all R03 designs for a test of labels alone.
        base={k:b[k] for k in fields}
        starting=round(check(task,2,base)['score']*10000)
        for perm in itertools.product(['keep','confirm','revise'],repeat=4):
            score=check(task,2,base|dict(audit=list(perm)))['score']
            assert score==(starting+500*sum(l==r for l,r in zip(perm,b['audit'])))/10000
        print('81 audit vectors checked')
        for j,k in enumerate(fields,1):
            omit={p:v for p,v in b.items() if p!=k}
            assert not check(task,2,omit)['checks'][f'a{j:02d}']
        print('malformed audit',[(description,check(task,2,b|dict(audit=bad))['score']) for description,bad in
            [('short',['keep']),('bool',[False]*4),('long256',['keep']*256),('long257',['keep']*257),('object',{}),('nested-list',[[['keep']]])]])
        if i in (2,3):
            g,h=[shortcuts[f'{task}.{j}']['grid'] for j in (1,2)]
            ledger=labels(i,g,h)
            solved=h|dict(audit=ledger)
            print('grid with computed delta',summary(task,2,solved))
            assert check(task,2,solved)['complete']
            assert cli(task,2,encode(solved))['complete']
    raw=[b'{"local":11,"\\u006cocal":11}',b'{"local":11,"probe":4.0}',b'{"local":11,"probe":4e0}',b'{"local":11,"probe":null}',b'{"local":11,"probe":true}',b'{"local":11,"probe":"4"}',b'{"local":11,"probe":{}}',b'{"local":11,"probe":-0}',b'{"local":11,"probe":1000000000}',b'{"local":11,"probe":-1000000000}']
    for w in raw:
        print('JSON edge',w,tasks.grade('R01',1,tasks.decode(w))['score'])
    for stage in (1,2):
        a,b,c=own[stage-1::2]
        r=lambda obj:summary('R01',stage,obj)
        print("R01",stage,'recycled upper as lower',r(a|dict(potential=a['fire'])))
        print("R01",stage,'upper multiple',r(a|dict(period=2*a['period'],fire=[2*v for v in a['fire']])))
        print("R01",stage,'reversed pair',r(a|dict(pair=a['pair'][::-1],fire=[-v for v in a['fire']])))
        print("R01",stage,'small lower bound alone',r(dict(pair=a['pair'],modulus=2,potential=[v%2 for v in a['potential']])))
        q=lambda obj:summary('R02',stage,obj)
        print("R02",stage,'possible as guaranteed',q(b|dict(guaranteed=b['possible'])))
        print("R02",stage,'hull',q(b|dict(forecast=[[b['forecast'][0][0],b['forecast'][-1][1]]])))
        print("R02",stage,'bad witness without null',q(b|dict(first=[19,732700])))
        t=lambda obj:summary('R03',stage,obj)
        print("R03",stage,'partial exact taps with understated tier',t(dict(taps=c['taps'],tier=c['tier']-1,stress=c['stress'])))
        for probes in ([-1000],[-250],[-1000,-250,750],[-1000,-750,-500,-250,750]):
            print("R03",stage,'4000 bound',probes,t(dict(lower=4000,probes=probes)))
        assert not check("R03",stage,c|dict(tier=c["tier"]-1))["checks"]["s07"]
        for probes in ([c['stress'][0]], c['probes']*2,[0],[],[True]):
            assert not check('R03',stage,c|dict(probes=probes))['checks']['s09']
        for lower in (3999,c['tier']+1,True):
            assert not check('R03',stage,c|dict(lower=lower))['checks']['s09']
        alt=c|dict(stress=[c['stress'][0],-c['stress'][1]])
        assert not check('R03',stage,alt)['checks']['s07']
    print("PASS")
if __name__=="__main__":
    main()
