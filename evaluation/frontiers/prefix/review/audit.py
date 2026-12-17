"""Receipt hashes, labelled residuals and contiguous coverage of every input."""
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
import hashlib,json,re,struct

HERE=Path(__file__).resolve().parent
SIZES={64:0,63:0,62:0,61:6,60:619,59:16315,58:281937,57:4208966}
BALANCED={
    55:[366775,273155,305410,190408,130255,48346,6855,498,0,0,0],
    56:[180915,49355,18907,15626,18209,54584,13062,2273,397,63,0,0,0]}
SIX=[21436,1939,198,18,6]
def require(ok,what):
    if not ok:raise ValueError(what)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for part in iter(lambda:f.read(1<<20),b''):h.update(part)
    return h.hexdigest()
def hashes(path):
    entries={}
    for row in path.read_text().splitlines():
        h,n=row.split()
        require(n not in entries and not Path(n).is_absolute() and '..' not in Path(n).parts,'unsafe or repeated file name')
        require(re.fullmatch('[a-f0-9]{64}',h),'bad digest')
        entries[n]=h
    require(entries,'no entries')
    return entries
def verify(folder,entries):
    for n,h in entries.items():
        require(digest(folder/n)==h,'digest mismatch for '+n)
def countmap():
    d={f'q7-{n}.bin':(n,amount) for n,amount in SIZES.items()}
    for n,counts in BALANCED.items():
        require(len(counts)==2*n-99,'missing edge bin')
        for e,k in enumerate(counts,99-n):d[f'm{n}-{e}.bin']=(n,k)
    require(sum(k for _,k in d.values())==6182936,'target count')
    return d

def one(body,pattern):
    matches=re.findall('^'+pattern+'$',body,re.M)
    require(len(matches)==1,'missing or duplicated line '+pattern)
    return matches[0]

def catalogue(generation,work=None):
    d=countmap()
    for n,k in SIZES.items():
        one(generation['unbalancedgen'],rf'Q7 size={n} representatives={k} cpu=\S+')
    one(generation['unbalancedgen'],r'Q4 masks=65536 forests=14911 maxv=8 disjoint pairs=16814275 pairs with negative deficit=0')
    for n,counts in BALANCED.items():
        log=generation['gen'+str(n)]
        for e,k in enumerate(counts,99-n):
            one(log,rf'm{n}-{e}\.bin order={n} e={e} count={k}')
        one(log,rf'Q7 order={n} candidates=\d+ valid=\d+ retained={sum(counts)}')
    if work:
        for name,(_,k) in d.items():verify_count(work/name,k,16)
        for n,k in enumerate(SIX,28):verify_count(work/f'dense-six-{n}.bin',k,8)
        pinned=hashes(HERE/'inputs.sha256')
        require(set(pinned)==set(d)|{f'dense-six-{n}.bin' for n in range(28,33)},'missing input hash')
        verify(work,pinned)

def verify_count(path,k,w):
    with path.open('rb') as f:
        require(path.stat().st_size==8+k*w and struct.unpack('=Q',f.read(8))[0]==k,'wrong input size '+path.name)

def receipt_audit():
    seen=set()
    proof={}
    stats=defaultdict(float)
    end=None
    for line in (HERE/'attempts.jsonl').read_text().splitlines():
        item=json.loads(line)
        name=item['name']
        require(re.fullmatch('[A-Za-z0-9_-]+',name) and name not in seen,'repeated attempt')
        seen.add(name)
        start=datetime.fromisoformat(item['start'])
        require(not end or end<=start+timedelta(seconds=1),'overlapping children')
        end=start+timedelta(seconds=item['wall'])
        require(0<=item['cpu'] and 0<=item['wall'] and 0<item['rss']<2**31,'resource receipt')
        require(re.fullmatch('[0-9a-f]{64}',item['sha256']),'receipt digest')
        stats['cpu']+=item['cpu']
        stats['wall']+=item['wall']
        stats['peak']=max(stats['peak'],item['rss'])
        stats['failures']+=int(item['exit']!=0)
        stats['failed_cpu']+=item['cpu'] if item['exit'] else 0
        if item['archived']:
            require(item['exit']==0,'failed proof command')
            path=HERE/'logs'/(name+'.log')
            require(digest(path)==item['sha256'],'receipt body changed '+name)
            proof[name]=item
    require(stats['cpu']<=10500,'over budget')
    require(set(proof)=={p.stem for p in (HERE/'logs').glob('*.log')},'receipt set differs')
    print('Measured',len(seen),'attempts,',len(proof),'archived proof receipts,',dict(stats))
    return proof

def intervals(plan):
    expected=countmap()
    groups=defaultdict(list)
    names=set()
    for job in plan:
        name=job['name']
        require(name not in names,'duplicate interval name')
        names.add(name)
        n,k=expected[job['file']]
        require(job['order']==n and job['solver'] in ('direct1','direct3','direct6','fastrow'),'incorrect order or method')
        a,b=job['start'],job['stop']
        require(type(a) is int and type(b) is int and 0<=a<=b<=k,'invalid interval')
        groups[job['file']].append((a,b))
    require(set(groups)==set(expected),'missing input')
    total=0
    for name,parts in groups.items():
        endpoint=0
        size=expected[name][1]
        if size==0:require(parts==[(0,0)],'incorrect empty input')
        for a,b in sorted(parts):
            require(endpoint==a and (size==0 or b>a),'gap or overlap in '+name)
            endpoint=b
            total+=b-a
        require(endpoint==size,'unfinished coverage for '+name)
    require(total==6182936,'wrong total')

def command(job):
    return ['./'+job['solver'],str(job['order']),job['file'],str(job['start']),str(job['stop']),'1']

def inspect(job,body):
    a,n=countmap()[job['file']]
    name=job['file']
    lo,hi=job['start'],job['stop']
    lines=body.splitlines()
    require(lines[0]==f'Size {a} input {name} records={n} from={lo} to={hi} stride=1','opening interval')
    terminal=f'Closed {name} [{lo},{hi}) of {n} stride=1 cumulative={hi-lo} '
    match=re.fullmatch(re.escape(terminal)+r'candidates=(\d+) direct=(\d+) best=(-?\d+) remaining=(\d+)',lines[-1])
    require(match,'incomplete interval '+job['name'])
    screens,direct,cap,left=map(int,match.groups())
    pattern=rf'a={a} index={hi} layers=(\d+) widths=\d+ visits=\d+ stored=\d+ pairs=\d+ joins=\d+ residual=\d+ branches=\d+ degreeOK=\d+ fills=\d+ attempts=\d+ complete=(\d+) graphs=(\d+) cpu=\S+'
    q=re.fullmatch(pattern,lines[-2])
    require(q,'missing search counters')
    layers,leaves,graphs=map(int,q.groups())
    rowinfo=[]
    if job['solver']=='fastrow':
        rowinfo=[lines[-4],re.sub(r' cpu=\S+','',lines[-3])]
        m=re.fullmatch(r'Rows=(\d+) empty=(\d+) direct=(\d+) maxloss=2',rowinfo[0])
        require(m,'missing branch sizes')
        byrow,empty,other=map(int,m.groups())
        require(byrow+empty+other==hi-lo and layers<=other,'row branch coverage')
        patt=(r'nodes=(\d+) leaves=(\d+) passed=(\d+) forests=(\d+) evals=(\d+) fixed=(\d+) '
              r'further110=(\d+) further111=(\d+) further112=(\d+) first=(-?\d+) top=(-?\d+) widths((?: \d+){14})')
        m=re.fullmatch(patt,rowinfo[1])
        require(m,'missing row counters')
        nodes,arrivals,passing,valid,evals,visits,r0,r1,r2,first,top=map(int,m.groups()[:-1])
        require(nodes>=arrivals>=passing>=visits>=valid==evals==sum(map(int,m[12].split())),'row nesting')
        require(valid>=r0>=r1>=r2 and visits>=passing//10000 and first>=top and top<=cap,'row filter')
        for k,r in enumerate((r0,r1,r2)):require((top>=110+k)==bool(r),'row continuation')
        require(leaves>=screens-passing>=graphs>=direct-valid>=left-r0>=0,'crossing nesting')
        leaves+=arrivals
        graphs+=visits
    require(layers<=hi-lo and leaves>=screens>=graphs>=direct>=left and cap>=-1 and (cap>=110)==bool(left),'inconsistent counters')
    residuals=[]
    for line in lines:
        if not line.startswith('Residual '):continue
        m=re.fullmatch(r'Residual ([0-9a-f]{1,16}) ([0-9a-f]{1,16}) ([0-9a-f]{1,16}) ([0-9a-f]{1,16}) width=(\d+) edges=(\d+) cap=(\d+)',line)
        require(m,'malformed residual')
        ah,al,bh,bl=[int(v,16) for v in m.groups()[:4]]
        w,e,h=map(int,m.groups()[4:])
        x,y=ah<<64|al,bh<<64|bl
        require(x.bit_count()==a and y.bit_count()==111-a and (x&y).bit_count()==w<=13 and 98<=e<=110 and 110<=h<=cap,'residual geometry')
        residuals.append(line)
    require(len(residuals)==left,'omitted or duplicated residual')
    summary=[hi-lo,leaves,screens,graphs,direct,left]
    stable=[re.sub(r' cpu=\S+$','',lines[-2]),lines[-1],*residuals]
    stable.extend(rowinfo)
    return summary,stable

def coverage(plan,logs,receipts=None,compare=None):
    intervals(plan)
    summary=defaultdict(lambda:[0]*6)
    for job in plan:
        key=job['name']
        if receipts is not None:
            require(receipts[key]['cmd']==command(job) and receipts[key]['cwd']=='src','wrong command '+key)
        counts,stable=inspect(job,logs[key])
        if compare is not None:require(stable==inspect(job,compare[key])[1],'different counters '+key)
        row=(job['order'],job['solver'])
        summary[row]=[a+b for a,b in zip(summary[row],counts)]
    total=[sum(column) for column in zip(*summary.values())]
    print('Order and solver, masks, leaves, screened, graph checks, valid forests, residuals')
    for row,counts in sorted(summary.items()):print(*row,*counts)
    print('Intervals',len(plan),'totals',*total)
    return total[-1]
