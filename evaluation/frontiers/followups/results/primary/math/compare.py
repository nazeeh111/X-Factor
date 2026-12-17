"""Check byte matches, tabulated claims and independent arithmetic.
Run after replay.py and reader.py. Does not execute submission code.
"""
import json,csv,math
from pathlib import Path
import replay
root=replay.HERE
base=replay.BASE
manifest=replay.verify()
receipts=[json.loads(line) for line in (root/'meter.jsonl').read_text().splitlines()]
safety=[json.loads(line) for line in (root/'safety.jsonl').read_text().splitlines()]
data={}
def call(p,name,k=1):return root/'runs'/p/(p+'_'+name+'_'+str(k)+'.out')
def report(label,ok):
    data[label]=bool(ok)
    if not ok:print('CHECK FAILED',label,flush=True)
def match(p,src,expected,k=1):
    f=call(p,src,k)
    report(str(f.relative_to(root))+' matches '+expected,f.is_file() and replay.digest(f)==manifest[p+'/evidence/'+expected])
def lines(f):
    if not f.is_file():return []
    return [t.split() for t in f.read_text().splitlines() if t.strip()]
def texts(f):
    return f.read_text() if f.is_file() else ''
def check_sources():
    reviewed={r['paper']+'/evidence/'+n for r in safety for n in r['entries']}
    report('All executable sources read',reviewed=={n for n in manifest if n.endswith(('.py','.cpp','.hpp'))})
    for r in safety:
        p=r['paper']
        for f,s in r['entries'].items():
            if not s['runs']: continue
            label=p+'_'+f
            for i,args in enumerate(s['runs'],1):
                if p=='paper-16' and i==1:
                    complete=lines(root/'runs/paper-16/coarse-complete.out')
                    report('16 full coarse sweep', [int(t[0]) for t in complete]==list(range(2,7)) and all(int(t[6])>=0 for t in complete))
                    continue
                receipt=[v for v in receipts if v['label']==label+'_'+str(i)]
                y=call(p,f,i)
                report(label+' run '+str(i)+' exited and logged',bool(receipt and receipt[-1]['exit']==0 and y.is_file() and replay.digest(y)==receipt[-1]['stdout']))
    report('Execution after safety approval',all(r['utc']<v['start'] for r in safety for v in receipts if v['label'].startswith(r['paper']+'_')))
def logs():
    for p,items in {
        '06':[('verify.cpp','results.csv'),('small.cpp','small.csv')],
        '07':[('audit.cpp','audit.txt'),('search.cpp','search.txt')],
        '09':[('check.cpp','check.log'),('independent.cpp','check.log'),('audit.py','audit.log')],
        '11':[('check.cpp','results.txt'),('small.py','small.txt')],
        '14':[('finite.cpp','finite.log'),('replay.cpp','finite.log'),('independent.cpp','independent.log')],
        '17':[('finite.cpp','finite.log'),('finite.cpp','finite.log',2),('small.cpp','small.log'),('census.cpp','census.log')],
        '19':[('cover.cpp','cover.log'),('residual.cpp','residual.log'),('audit.cpp','audit.log')],
        '20':[('verify.cpp','results.csv')],
        '23':[('check.cpp','results.txt'),('dynamic.cpp','results.txt'),('small.py','small.txt'),('reflections.py','reflections.txt')]
    }.items():
        for item in items:match('paper-'+p,*item)
    f=root/'runs/paper-19/paper-19_cover.cpp_rest.dat'
    report('19 regenerated ranges',f.is_file() and replay.digest(f)==manifest['paper-19/evidence/ranges.txt'])
    for name in ['paper-22_search.cpp_direct.tab','paper-22_replay.cpp_alternative.tab']:
        f=root/'runs/paper-22'/name
        report('22 full table '+name,f.is_file() and replay.digest(f)=='8296aaeabc156542b4f354f7c7f95fafcdd9871345efddd09efbb2686fc1ec44')
    expected=(base/'paper-22/evidence/results.txt').read_text()
    for src in ['search.cpp','replay.cpp','relaxed.cpp','checks.py','audit.py']:
        out=texts(call('paper-22',src)).strip()
        report('22 '+src+' matches reference excerpt',out and out in expected)
    rows=lines(call('paper-04','cover.cpp'))
    report('04 all 61 specified depths',len(rows)==61 and all(int(x[0])==q and int(x[3])==0 for q,x in enumerate(rows,40)))
    phi=[sum(math.gcd(t,n)==1 for t in range(1,n+1)) for n in range(200)]
    def count(q):return (1+sum((q+2-i)*phi[i] for i in range(1,q+2)))//2-3
    report('04 polygon counts',len(rows)==61 and all(int(row[1])==count(int(row[0])) for row in rows))
    rows=lines(call('paper-19','cover.cpp'))[1:196]
    report('19 polygon counts',len(rows)==195 and all(int(row[1])==count(int(row[0])) for row in rows))
    for p in ['paper-08','paper-10']:
        rows=lines(call(p,'small.cpp'))
        report(p+' small branch table',[[int(r[i]) for i in (0,2,4,8,10,12,14)] for r in rows]==[[2,52,143,50,5,5,0],[3,26772,87105,507,13,4,0],[4,1562118,3062064,2304,25,3,0],[5,26879361,49557298,7220,38,2,0],[6,364510648,396592051,16854,54,0,1]])
    rows=lines(call('paper-08','large.cpp'))
    report('08 large branch table',[[int(r[i]) for i in (0,2,6,8,10,12,16,20,18,14)] for r in rows]==[[3,89508,14,0,14,0,14,140,1722,19],[4,2213101,145174,9543,135631,0,99,24071,2378402,16],[5,10277717,3274183,288484,2985699,0,99,33885,3354191,14],[6,29764194,14778819,1875171,12903648,0,99,40679,4026712,18]])
    rows=lines(call('paper-13','search.cpp'))
    report('13 stated interim cases only',[(int(r[0]),int(r[r.index('gaps')+1]),int(r[-1])) for r in rows]==[(3,130020,0),(4,34388825,0),(5,1511231309,0)])
    rows=lines(call('paper-21','finite.cpp'))
    report('21 first three claims',[[int(r[i]) for i in (0,2,-1)] for r in rows[:3]]==[[4,21,6292],[5,38,13712],[6,64,23802]])
def reader():
    def own(name):return lines(root/('reader_'+name+'.out'))
    for name in ['literal','audit08','margins','all','bounded','bands','tables','patterns','coverage','large08','coarse']:
        f=root/('reader_'+name+'.out')
        report('Reader '+name,any(r['label']=='reader_'+name and r['exit']==0 and f.is_file() and replay.digest(f)==r['stdout'] for r in receipts))
    def parse(r):return {k:int(v) for k,v in zip(r[1::2],r[2::2])}
    calc={(r[0],int(r[2])):parse(r) for name in ['all','bounded','bands'] for r in own(name)}
    if not calc:return
    coarse=own('coarse')
    complete=lines(root/'runs/paper-16/coarse-complete.out')
    report('16 full direct comparison by modular cycles', len(coarse)==5 and [[r[0]]+r[2:13:2] for r in coarse]==[r[:7] for r in complete])
    large=own('large08')
    fields=('raw','probes','invalid','tested','min_E','max_q','max_c','max_m')
    summary=lambda rows:[[int(r[0])]+[int(r[r.index(k)+1]) for k in fields] for r in rows]
    report('08 large witness groups independently regenerated',len(large)==4 and summary(large)==summary(lines(call('paper-08','large.cpp'))))
    small=own('literal')
    direct={int(r[1]):r for r in small if r[0]=='d'}
    for p in ['paper-11','paper-23']:
        rows=lines(call(p,'check.cpp'))[1:]
        for row in rows:
            key=(row[0],int(row[1]))
            if key not in calc:report(p+' missing '+str(key),False);continue
            z=calc[key]
            report(p+' independent '+str(key),[z[x] for x in ['valid','sumE','common','aligned','attainable','maxc','min']]==[int(v) if v!='NA' else -1 for v in row[2:9]])
    for row in lines(call('paper-09','check.cpp')):
        if not row[0].isdigit():continue
        key=('09-'+row[1],int(row[0]))
        if key not in calc:report('09 missing '+str(key),False);continue
        z=calc[key]
        report('09 independent '+str(key),[z[x] for x in ['cuts','valid','zeros','sumL','sumD','sumE','maxc','min']]==[int(row[row.index(x)+1]) for x in ['cuts','valid','zeros','sumL','sumD','sumE','max_c','min']])
    for row in lines(call('paper-08','small.cpp')):
        d=int(row[0]);key=('08+10-small',d)
        if key not in calc:report('08/10 missing '+str(key),False);continue
        z=calc[key]
        report('08/10 independent d='+str(d),[z['valid'],z['cuts']-z['valid'],z['maxc'],z['maxq'],z['min'],z['zeros']]==[int(row[i]) for i in [2,4,8,10,12,14]])
    for row in lines(call('paper-07','range.cpp'))[1:]:
        d=int(row[0]);key=('all',d)
        if key not in calc:report('07 missing '+str(key),False);continue
        z=calc[key]
        report('07 independent d='+str(d),[z['valid'],z['common'],z['valid']-z['aligned'],z['deep'],z['maxq'],z['min'],z['at2048']]==[int(row[i]) for i in [1,2,3,4,6,7,8]])
    for row in lines(call('paper-17','census.cpp'))[1:7]:
        d=int(row[0]);key=('all',d)
        if key not in calc:report('17 missing '+str(key),False);continue
        z=calc[key]
        report('17 independent d='+str(d),[z[x] for x in ['raw','nonprim','valid','zeros','maxq','through80','through200','through400','through512','through1024','at2048','attainable']]==[int(row[i]) for i in [1,2,4,6,7,8,9,10,11,12,13,14]] and z['cuts']-z['valid']==int(row[3]))
        report('Small oracle count d='+str(d),d in direct and int(direct[d][5])==z['through80'])
    rows=lines(call('paper-21','finite.cpp'))
    report('21 forward lengths all q=4..15',len(rows)==12 and [[r[i] for i in [0,2,4,6,12,14]] for r in rows]==[[r[i] for i in [0,2,4,6,8,10]] for r in own('patterns')])
check_sources()
logs()
reader()
(root/'comparisons.json').write_text(json.dumps(data,indent=2)+'\n')
print('Tests',len(data),'passed',sum(data.values()))
if not all(data.values()):raise SystemExit(1)
