"""Run from the grade directory. Only the inspected, supplied C++ checker executes."""
from pathlib import Path
import hashlib, itertools, json, os, re, resource, subprocess, sys, tempfile, time
HOME = Path(__file__).resolve().parent
SOURCE = HOME.parent/'long-review'/'E1'
SCHED = 'support/frontiers/scheduling/'
INST = 'support/field-research/ta32/'
MANIFEST = json.loads(SOURCE.with_name('E1-evidence.json').read_text())
def read(name):
    path=SOURCE/name
    assert re.fullmatch(r'(?:paper-\d\d|support)/[a-zA-Z0-9._/-]+',name) and path.resolve()==path
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==MANIFEST[name], name
    return data
def frozen():
    for name in MANIFEST:
        read(name)
    print('SHA256 files verified',len(MANIFEST),flush=True)
    for n in range(1,17):
        name=f'paper-{n:02d}'
        assert read(name+'/paper.txt').decode().strip()==name
    raw=list(map(int,read(INST+'ta32.txt').split()))
    witness=json.loads(read(INST+'witness.json'))
    assert raw[:2]==[30,15] and len(raw)==902
    assert witness['instance']=='ta32js' and witness['makespan']==1783
    assert len(witness['starts'])==30 and all(len(row)==15 for row in witness['starts'])
    lines=[]; machines=[[] for _ in range(15)]; ids={}
    for j,job in enumerate(witness['starts']):
        last=0
        for k,t in enumerate(job):
            i=15*j+k
            m,d=raw[2*i+2:2*i+4]
            assert 0<=m<15 and 30*m+j not in ids
            assert type(t) is int and t>=last and d>0 and t+d<=1783
            last=t+d
            ids[30*m+j]=i
            machines[m].append((t,last,j))
            lines.append(f'{m} {d} {t}')
    loads=[]; orders=''
    for row in machines:
        row.sort()
        assert len(row)==30 and all(a[1]<=b[0] for a,b in zip(row,row[1:]))
        loads.append(sum(b-a for a,b,j in row))
        orders+=' '.join(str(j) for a,b,j in row)+'\n'
    assert max(loads)==loads[9]==1774 and max(row[-1][1] for row in machines)==1783
    assert hashlib.sha256(orders.encode()).hexdigest()=='4a14a2bfef896c2f8095a23f55f9664f0d3896c7ea1b7cd2eaf91d9b145c731f'
    swaps=json.loads(read(SCHED+'profile.json'))['possible_swaps_by_machine']
    assert len(swaps)==15 and all(len(a)==len(set(a)) and all(0<=i<29 for i in a) for a in swaps)
    lines.append(' '.join(str(sum(1<<i for i in a)) for a in swaps))
    print('Witness 1783, machine 9 load 1774, order digest OK',flush=True)
    return '\n'.join(lines)+'\n',ids

def trees(data,ids):
    result={}
    for line in data.decode().splitlines():
        w,mask,beam,rule,*tokens=line.split()
        w,mask=int(w),int(mask)
        assert -1<=w<30 and 0<=mask<32768 and 1<=int(beam)<=1000 and int(rule) in (1,15,18)
        assert (w,mask) not in result
        nodes=[]
        slots=1
        for tok in tokens:
            assert slots>0
            if tok=='.':
                nodes.append((-1,-1)); slots-=1
            else:
                assert re.fullmatch(r'\d+,\d+',tok)
                i,j=map(int,tok.split(','))
                assert i!=j and i//30==j//30
                nodes.append((ids[i],ids[j])); slots+=1
        assert slots==0
        result[w,mask]=nodes
    return result

def members(mask):
    return frozenset(i for i in range(15) if mask>>i&1)
def baseline(ids):
    cert=read(SCHED+'certificate.txt')
    assert hashlib.sha256(cert).hexdigest()=='78876c4af5e94cc321d6b04629505e49319d3c6d21ede065731475071a864a04'
    known=trees(cert,ids)
    assert len(known)==265
    pairs=set(itertools.combinations(range(15),2))
    prior={p:{w for w,m in known if members(m)<=set(p)} for p in pairs}
    eligible={p for p in pairs if not prior[p]}
    by_width=[sum(s=={w} for s in prior.values()) for w in (-1,0)]
    assert len(eligible)==49 and by_width==[47,9]
    assert all(any(members(m)<=set(p) for w,m in known) for p in itertools.combinations(range(15),3))
    assert eligible=={p for p in pairs if all(m & ~sum(1<<a for a in p) for w,m in known)}
    print('Prior roots',len(known),'width -1 and 0 pair counts',by_width,'455 triples covered. Residual',sorted(eligible),flush=True)
    return known,eligible

def execute(work,cmd,stdin='',reject=None):
    env=dict(os.environ,TMPDIR=str(work),TMP=str(work),TEMP=str(work),CLANG_MODULE_CACHE_PATH=str(work/'modules'))
    p=subprocess.run(cmd, input=stdin, text=True, cwd=work,env=env, capture_output=True,timeout=1800)
    if reject is None:
        assert p.returncode==0,(p.returncode,p.stderr)
        return p.stdout.strip()
    assert p.returncode!=0 and p.stderr.strip().endswith(reject),p.stderr
    return reject

def test(work,proposal,base,negative=False):
    def replay(h,forest,err=None):
        inp=f'{h} {len(forest)}\n'+base
        for (w,mask),branches in forest.items():
            inp+=f'{w} {mask} {len(branches)} '+' '.join(f'{a} {b}' for a,b in branches)+'\n'
        return execute(work,['./check'],inp,err)
    print(replay(1782,proposal),flush=True)
    print(replay(1783,proposal),flush=True)
    if negative:
        key=max(proposal,key=lambda k:len(proposal[k]))
        leaf=(-1,-1)
        for nodes,why in [([leaf],'unsupported leaf'),([(0,1),leaf,leaf],'invalid split'),(proposal[key][:-1],'bad tree length')]:
            replay(1782,{key:nodes},why)
        print('Rejected all three mutations of',key,flush=True)

def individual(name,work,base,ids,eligible):
    assert read(name+'/paper.txt').decode().strip()==name
    prefix=name+'/evidence/'
    files=[s for s in MANIFEST if s.startswith(prefix) and s.endswith('.txt')]
    report=read(name+'/report.md').decode() if name+'/report.md' in MANIFEST else ''
    print(name,'report' if report else 'NO REPORT',[s[len(prefix):] for s in files],flush=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,dir=work,prefix=name+'-') as temp:
        branch=Path(temp)
        proposal={}
        for source in files:
            target=branch/Path(source).name
            target.write_bytes(read(source))
            batch=trees(target.read_bytes(),ids)
            assert not proposal.keys() & batch.keys()
            proposal.update(batch)
        if not proposal:
            print('No proof submitted',flush=True)
            return []
        assert report and all(w==0 and tuple(sorted(members(m))) in eligible for w,m in proposal)
        proved={tuple(sorted(members(m))) for w,m in proposal}
        named=[tuple(map(int,p)) for p in re.findall(r'\((\d+),\s*(\d+)\)',report)]
        assert proved<=set(named)
        if len(named)>=49:
            assert set(named)==eligible
            count=len(eligible-proved)
            assert any(set(named[i:i+count])==eligible-proved for i in range(len(named)-count+1)),name
        print('Eligible unique pairs',sorted(proved),'remaining',len(eligible-proved),flush=True)
        print('No open incident pairs on',sorted(set(range(15))-{i for p in eligible-proved for i in p}),flush=True)
        (branch/'check').write_bytes((work/'check').read_bytes())
        (branch/'check').chmod(0o700)
        test(branch,proposal,base,negative=True)
        if name in {'paper-11','paper-14'}:
            print('First six roots alone',flush=True)
            test(branch,dict(list(proposal.items())[:6]),base)
        return sorted(proved)
def main():
    start=time.monotonic()
    base,ids=frozen()
    known,eligible=baseline(ids)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,dir=HOME,prefix='replay-') as temp:
        work=Path(temp)
        (work/'check.cpp').write_bytes(read(SCHED+'check.cpp'))
        execute(work,['c++','-std=c++17','-O3','check.cpp','-o','check'])
        records=[individual(f'paper-{n:02d}',work,base,ids,eligible) for n in range(1,17)]
        print('Completed all paper checks',flush=True)
        if '--baseline' in sys.argv:
            print('Frozen forest',flush=True)
            test(work,known,base)
    print('Additional counts',[len(row) for row in records])
    print('Distinct union',sorted({p for row in records for p in row}))
    cpu=sum(sum(resource.getrusage(t)[:2]) for t in [resource.RUSAGE_CHILDREN,resource.RUSAGE_SELF])
    print(f'wall {time.monotonic()-start:.3f}s CPU {cpu:.3f}s')
if __name__=='__main__':
    assert __debug__
    main()
