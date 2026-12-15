"""Cross-check binary catalogues, both partitions and terminal coverage."""
from collections import defaultdict
from pathlib import Path
import re
import struct
from stage import require

UNBALANCED={64:0,63:0,62:0,61:6,60:619,59:16315,58:281937,57:4208966}
SIX={28:21436,29:1939,30:198,31:18,32:6}
BATCH={'x':(45,[147392,160262,101944,258961,48346,6855,498]),
       'y':(43,[181015,49355,18907,15626,18209,23675,6709,1296,207,25]),
       'r':(48,[30909,6353,977,190,38])}
ORDER={'x':55,'y':56,'r':56}

def sole(log,pattern):
    hits=re.findall('^'+pattern+'$',log,re.M)
    require(len(hits)==1,'missing or repeated output for '+pattern)
    return hits[0]

def read(path,expected):
    raw=path.read_bytes()
    require(len(raw)==8+16*expected and struct.unpack_from('=Q',raw)[0]==expected,'binary length '+path.name)
    masks={raw[i:i+16] for i in range(8,len(raw),16)}
    require(len(masks)==expected,'duplicate record '+path.name)
    return masks

def partitions(logs,work=None):
    totals={}
    for order,n in UNBALANCED.items():
        sole(logs['gen'],rf'Q7 size={order} representatives={n} cpu=\S+')
        totals[f'q7-{order}.bin']=n
    require(sum(totals.values())==4507843,'unbalanced count')
    for n,size in SIX.items():
        sole(logs['six'],rf'Q6 catalogue n={n} entries={size} at least13=\d+ cpu=\S+')
        sole(logs['parity'],rf'Q6 compared n={n} members={size} dense=\d+')
        if work:
            p=work/f'dense-six-{n}.bin'
            require(p.stat().st_size==8+8*size and struct.unpack_from('=Q',p.read_bytes())[0]==size,
                    'Q6 file '+str(n))
    sole(logs['parity'],r'Q6 compared n=28 members=21436 dense=9615')
    sole(logs['checkgen'],r'Order-56 first sides at 44 and above compared=172476')
    sole(logs['generate55'],r'Q7-55 size=724258 split=43 stride=1 limit=0 output=accepted55.bin')
    sole(logs['generate56'],r'Q7-56 size=181015 split=43 stride=1 limit=0 output=accepted56.bin')
    sole(logs['select56'],r'Inputs=503287 passed=503287 jobs=172476 general=134009 regular=38467')
    sole(logs['batches'],r'Class sizes 55=724258 low56=181015 general56=134009 regular56=38467 overall=1077749')
    parts={}
    for family,(first,counts) in BATCH.items():
        for e,size in enumerate(counts,first):
            label=family+str(e)
            path='batch/'+label+'.bin'
            sole(logs['batches'],rf'{re.escape(path)} order={ORDER[family]} edges={e} size={size} sha256=[a-f0-9]{{64}}')
            totals[path]=size
            parts[label]=size
    require(sum(parts.values())==1077749,'balanced total')
    if work:
        cases=[('accepted55.bin',724258,lambda name:name[0]=='x'),
               ('accepted56.bin',181015,lambda name:name=='y43'),
               ('first56-other.bin',134009,lambda name:name[0]=='y' and name!='y43'),
               ('first56-regular.bin',38467,lambda name:name[0]=='r')]
        for file,count,good in cases:
            whole=read(work/file,count)
            for label,n in parts.items():
                if good(label):
                    subset=read(work/'batch'/(label+'.bin'),n)
                    require(subset<=whole,'first split mismatch '+label)
                    whole.difference_update(subset)
            require(not whole,'missing first split record in '+file)
    groups={}
    for label,size in parts.items():
        if int(label[1:])<49:continue
        rows=re.findall(rf'^{label} extra=(-?\d+) count=(\d+) weak .+$',logs['assign'],flags=re.M)
        require(rows and sum(int(n) for _,n in rows)==size,'secondary class size '+label)
        names=[]
        if work:whole=read(work/'batch'/(label+'.bin'),size)
        for excess,count in rows:
            path=f'bands/{label}-{excess}.bin'
            require(path not in totals and int(count)>0,'duplicated secondary class')
            names.append(path)
            totals[path]=int(count)
            if work:
                subset=read(work/path,int(count))
                require(subset<=whole,'secondary member mismatch '+path)
                whole.difference_update(subset)
        if work:require(not whole,'omitted secondary member '+label)
        groups['batch/'+label+'.bin']=names
    return totals,groups

def interval_check(totals,groups,jobs):
    expected=set(path for path in totals if not path.startswith('bands/'))
    by_input=defaultdict(list)
    seen=set()
    for job in jobs:
        key=job['name']
        require(key not in seen,'duplicate job '+key)
        seen.add(key)
        by_input[job['path']].append((job['start'],job['stop']))
    for source,sections in groups.items():
        if source not in by_input:
            expected.remove(source)
            expected.update(sections)
    require(set(by_input)==expected,'gap or overlap across input classes')
    cases=0
    for file,ranges in by_input.items():
        n=totals[file]
        if not n:require(ranges==[(0,0)],'bad empty input')
        end=0
        for lo,hi in sorted(ranges):
            require(lo==end and (lo<hi or n==0) and hi<=n,'missing or overlapping interval '+file)
            end=hi
        require(end==n,'missing end '+file)
        cases+=n
    require(cases==5585592,'wrong combined coverage')

def inspect(logs,jobs,work=None,verbose=False):
    totals,groups=partitions(logs,work)
    interval_check(totals,groups,jobs)
    summary=defaultdict(lambda:[0,0,0,0,-1])
    for job in jobs:
        name=job['name'];file=job['path'];n=totals[file]
        lo=job['start'];hi=job['stop']
        lines=logs[name].splitlines()
        require(len(lines)>=2,'missing receipt body '+name)
        label=Path(file).stem
        if label.startswith('q7-'):
            order=int(label.split('-')[-1])
            family='unbalanced'
        else:
            order=ORDER[label[0]]
            family='high' if int(label[1:3])>=49 else 'other'
        if work:
            with (work/file).open('rb') as source:
                require(struct.unpack('=Q',source.read(8))[0]==n and (work/file).stat().st_size==8+16*n,
                        'binary record count '+file)
        if job['solver'] in ('primary','rank','spatial'):
            require(lines[0]==f'size {order} input {file} records={n} from={lo} to={hi} stride=1','wrong range '+name)
            require((job['solver']=='primary')==(family=='unbalanced'),'orientation family '+name)
            if family!='unbalanced':require(lines[1]=='Priority threshold=48 E=0..55','wrong orientation '+name)
            match=re.fullmatch(rf'Closed {re.escape(file)} \[{lo},{hi}\) of {n} stride=1 cumulative={hi-lo} candidates=(\d+) direct=(\d+) best=(-?\d+)',lines[-1])
            require(match is not None,'incomplete interval '+name)
            candidates,forests,maximum=map(int,match.groups())
            ending=re.fullmatch(rf'a={order} index={hi} layers=(\d+) widths=\d+ visits=\d+ stored=\d+ pairs=\d+ joins=\d+ residual=\d+ branches=\d+ degreeOK=\d+ fills=\d+ attempts=\d+ complete=(\d+) graphs=(\d+) cpu=\S+',lines[-2])
            require(ending is not None,'missing search counts '+name)
            layers,complete,checked=map(int,ending.groups())
            require(layers<=hi-lo and complete>=candidates>=checked>=forests,'inconsistent counters '+name)
        else:
            require(family=='high' and job['solver']=='flow','unrecognized search '+name)
            require(lines[-2]==f'Covered [{lo},{hi}) of {n} step=1 count={hi-lo}','wrong six-face range '+name)
            match=re.fullmatch(r'nodes=(\d+) leaves=(\d+) passed=(\d+) forests=(\d+) evals=(\d+) fixed=(\d+) further111=0 further112=0 further113=0 first=(-?\d+) top=(-?\d+) cpu=\S+ widths((?: \d+){14})',lines[-1])
            require(match is not None,'unfinished six-face search or surviving case '+name)
            nodes,leaves,candidates,forests,evals,checked,first,maximum=map(int,match.groups()[:-1])
            require(nodes>=leaves>=candidates>=checked>=forests==evals==sum(map(int,match[9].split())) and first>=maximum,
                    'inconsistent six-face counts '+name)
            if work:require((work/job['record']).stat().st_size==0,'unexpected unresolved case')
        require(-1<=maximum<111,'opposite order not excluded '+name)
        data=summary[family,job['solver']]
        for j,v in enumerate([hi-lo,candidates,checked,forests]):data[j]+=v
        data[4]=max(data[4],maximum)
        if verbose:print(name,lines[-1],flush=True)
    for key,data in sorted(summary.items()):
        print(*key,'first masks, assignments, direct checks, refined forests, maximum',*data,flush=True)
    print('All',len(jobs),'unit-stride intervals checked. Counts are 4507843 and 1077749.',flush=True)
    return summary
