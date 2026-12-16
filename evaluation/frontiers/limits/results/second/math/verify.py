"""Blind audit of 24 bounded-diameter papers. Python 3.10+, C++17, assertions on."""
import hashlib, json, sys, os, resource, tempfile, time, subprocess, shutil, re
from pathlib import Path
from collections import Counter
from itertools import combinations, product
HERE = Path(__file__).resolve().parent
if len(sys.argv)<2:
    raise SystemExit('Usage: python3 -IBS verify.py PACKET_DIR [--sources [N ...]]')
ROOT = Path(sys.argv[1]).resolve()
HASHES = json.loads((HERE/'pins.json').read_text(encoding='utf-8'))
CXX = shutil.which('c++')
LIMIT = 7200
def require(cond,msg):
    if not cond:
        raise RuntimeError(msg)
def get(name):
    f = ROOT/name
    require(not f.is_symlink() and f.is_file(),name)
    raw = f.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==HASHES[name],name+' changed')
    return raw
def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime+time.process_time()
def execute(job,dir,argv,expected=None,rc=0,stdin=''):
    env={'PATH':os.environ['PATH'],'LANG':'C','TMPDIR':str(dir),'HOME':str(dir),
         'CLANG_MODULE_CACHE_PATH':str(dir/'modcache')}
    a,b=cpu(),time.monotonic()
    proc=subprocess.run(argv,cwd=dir,env=env,input=stdin,timeout=LIMIT,capture_output=True,text=True)
    out=proc.stdout+'\n'+proc.stderr
    require(proc.returncode==rc and all(re.search(pattern,out) for pattern in expected or ()),
        (job,proc.returncode,'expected',expected,out[-1800:]))
    print(f'{job:<32} {cpu()-a:8.3f} CPU {time.monotonic()-b:8.3f} elapsed',flush=True)
    return proc.stdout
def build(d,label,src,name,flags=()):
    execute(label+' compile '+name,d,[CXX,'-std=c++17','-O3',*flags,str(src),'-o',str(d/name)])
def single(i, supplement=False):
    label=f'paper-{i:02d}'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True,prefix=label+'-') as temp:
        d=Path(temp).resolve()
        for sub in ('support','evidence'):
            (d/sub).mkdir()
        for n in HASHES:
            if n.startswith('support/') or n.startswith(label+'/'):
                data=get(n)
                if n.startswith(label+'/evidence/') or n.startswith('support/'):
                    dest=n.removeprefix(label+'/')
                    (d/dest).write_bytes(data)
        def compile(name,src=None,*flags):
            build(d,label,d/'evidence'/((src or name)+'.cpp'),name,flags)
        def run(name,args,*patterns,rc=0):
            return execute(label+' '+name+' '+args,d,[str(d/name),*args.split()],patterns,rc)
        def py(name,args='',*patterns,stdin=''):
            entry='import runpy,sys;sys.path.insert(0,"evidence");p=sys.argv.pop(1);runpy.run_path(p,run_name="__main__")'
            return execute(label+' '+name+' '+args,d,[sys.executable,'-IBS','-c',entry,'evidence/'+name+'.py',*args.split()],patterns,stdin=stdin)
        if supplement and i==2:
            py('centers','','overlap 330')
            compile('center')
            run('center','47 1 2 -585 1000000 240','428834 large 352 subcases 139 lives 104 nodes 10535568',r'\nDONE\s*$')
        elif supplement and i==6:
            py('interior','','one-end extensions rejected 160')
        elif supplement and i==11:
            checks=py('deviations','27 3')
            require(checks.count('possible 0 ')==4,'change subsets')
        elif supplement and i==13:
            (d/'control.cpp').write_text(py('control'))
            build(d,label,'control.cpp','control')
            out=run('control','0 240 1170','surviving set:')
            py('control','check','Control returned the full record exactly',stdin=out)
            run('control','22 240 1167','pairs 142 eligible 6 calls 10246926 lookahead cuts 2642526','COMPLETE')
        elif supplement and i==14:
            compile('rough')
            run('rough','53 1000000 240','placements 271 roots 99 calls 19705485 complete')
        elif supplement and i==21:
            py('rows','4','ALL ROWS EXCLUDED 4 144 1396627')
        elif supplement and i==22:
            py('windows')
            py('cores','','uniform 67','uniform 133')
            py('relaxation','','61, 67, 71, 83, 101, 103, 109')
        elif i in (1,19):
            compile('exclude')
            run('exclude','22 70000000',r'COMPLETE K 22 diameter 0 windows 4159 roots 16 nodes 32902602')
            if i==1:
                py('rows','','remaining outside record after p=53 21')
                py('audit','13','complete 13 26 1281464')
        elif i in (2,5):
            py('starting','','checked 1')
            compile('fast')
            if i==2:
                run('fast','20 83 240','DONE shifts 34 cases 15 leaves 27271 nodes 8031301 wins 0')
                py('centers','','overlap 330')
                compile('center')
                run('center','47 1 2 -585 1000000 240', '428834 large 352 subcases 139 lives 104 nodes 10535568',r'\nDONE\s*$')
            else:
                run('fast','18 83 240','DONE shifts 20 cases 11 leaves 15998 nodes 2871460 wins 0')
            solver='fast' if i==2 else 'radius'
            if i==5:compile(solver)
            out=run(solver,'0 83 240 1170 1170',r'WIN at d,a,gaps 1170 0 1 5')
            lines=out.splitlines()
            winners=[j for j,line in enumerate(lines) if line.startswith('WIN at d,a,gaps')]
            require(len(winners)==1 and lines[winners[0]+1].split()==get('support/engelsma.txt').decode().split(),'positive control')
        elif i in (3,20):
            py('check','','rows checked')
            if i==3:
                compile('packed')
                run('packed','18',r'branches 23144442\b',r'branches 48127676\b','EXCLUDED through 18')
            else:
                compile('radius')
                run('radius','13',r'branches 1177685\b',r'branches 2360103\b','EXCLUDED through 13')
        elif i in (4,10):
            compile('search')
            if i==4:
                run('search','16 240','COMPLETE 16 43 9037499')
            else:
                run('search','13 240','COMPLETE 13 33 1281304')
        elif i in (6,17):
            if i==6:
                compile('fast','exclude','-DFAST')
                run('fast','29 120000000','CLOSED B=29 placements=52 nodes=77552934')
                py('rows')
                print(py('interior','','one-end extensions rejected 160').strip())
                py('cross','','windows 13 calls 83078 budget 13 complete')
            else:
                compile('exclude')
                run('exclude','19 15000000','CLOSED B=19 placements=23 nodes=7058859')
        elif i in (7,24):
            compile('search')
            run('search','15 50000000 -3000 3000',r'\b8295585\b','finished R=15')
            if i==7:
                compile('terminal')
                run('terminal','23 120000000 -3000 3000',r'\b42715905\b','placements 28','finished R=23')
                print('\n'.join(py('audit').splitlines()[-16:]))
        elif i==8:
            print(py('core','','Universal lower bound on row deletions 55','overall 65').strip())
        elif i in (9,14):
            py('audit')
            compile('search')
            for x,y,ref in [(13,0,2082503),(15,14,6776604)]+([(17,16,20332057)] if i==14 else []):
                out=run('search',f'{x} {y} 240',r'total [0-9]+\s*$')
                print('observed',out.splitlines()[-1],'reference',ref,'(sorting ties)')
            if i==14:
                py('roots')
                compile('endpoints')
                print(run('endpoints','22 18 240',r'26771234').splitlines()[-1])
                print(run('endpoints','24 23 240',r'41616153').splitlines()[-1])
                compile('rough')
                print(run('rough','53 1000000 240',r'19705485').splitlines()[-1])
        elif i in (11,16):
            py('check','','record 343')
            compile('basic')
            out=run('basic','14 240','DONE 3938864')
            require(out.count('anchor ')==30,'anchor count')
            if i==11:
                py('family')
                out=py('deviations','27 3')
                require(out.count('possible 0 ')==4,'change subsets')
                py('roots','27 evidence/roots27.txt','tabulated calls 170268318')
                compile('accelerated')
                out=run('accelerated','27 240','DONE 170268318')
                observed=[]
                for l,a,b,r,cap,slack,nodes in re.findall(r'root (-?\d+) (-?\d+) (\d+) (\d+) n=\d+ budget=(\d+) slack=(\d+) nodes=(\d+)',out):
                    observed.append([int(l),int(a),int(b),int(r),343+int(slack),int(cap),int(nodes)])
                recorded=[list(map(int,x.split())) for x in (d/'evidence/roots27.txt').read_text().splitlines()]
                require(observed==recorded,'root table for 27')
        elif i in (12,13):
            py('inputs','','16 rows checked')
            if i==12:
                compile('replace')
                run('replace','16 240','attempts 315 eligible 43 nodes 9062865 leaves 0','COMPLETE')
            else:
                py('overlap')
                py('eligibility','21','joint envelope pairs 417')
                compile('fast')
                run('fast','21 240','pairs 417 eligible 58 calls 43819628 lookahead cuts 11582516','COMPLETE')
                compile('family')
                run('family','18 240','pairs 393 eligible 55 calls 27514345 lookahead cuts 7590906','COMPLETE')
                (d/'control.cpp').write_text(py('control'))
                build(d,label,'control.cpp','control')
                out=run('control','0 240 1170','surviving set:')
                py('control','check','Control returned the full record exactly',stdin=out)
                run('control','22 240 1167','pairs 142 eligible 6 calls 10246926 lookahead cuts 2642526','COMPLETE')
        elif i==15:
            require(not (ROOT/label/'report.md').exists(),'report status changed')
            print(label,'no report')
        elif i==18:
            compile('basic')
            run('basic','13 5000000','EXCLUDED 13 2076388')
        elif i==21:
            compile('pairs')
            run('pairs','19 32000000','Minima 46','EXCLUDED 19 25577002')
            py('rows','4','ALL ROWS EXCLUDED 4 144 1396627')
        elif i in (22,23):
            py('inputs','','verified 16 rows')
            if i==22:
                py('windows')
                py('cores','','uniform 67','uniform 133')
                py('relaxation','','61, 67, 71, 83, 101, 103, 109')
                compile('wide','accelerated','-DTIGHTER')
                run('wide','18 79 139 240','nodes 63253237 computed 1675 scans 586087982 tests 183282650 trials 19143215 leaves 6068485 highnodes 7053708','EXCLUDED')
                compile('ends','accelerated','-DTIGHTER','-DENDS')
                run('ends','20 79 139 240 0','nodes 101913119 computed 1493 scans 539794507 tests 79368251 trials 3896971 leaves 1302768 highnodes 1498063','EXCLUDED')
                run('ends','7 47 47 240 0','POTENTIAL 2 24',rc=1)
            else:
                compile('overlap')
                run('overlap','14 79 139 240','nodes 5482548 subsets 485 tests 142850426 trials 2346551 leaves 1415338 highnodes 1812645','EXCLUDED')
        else:
            raise ValueError(i)

def calculations():
    """Independent set, endpoint and row checks, all in original coordinates."""
    a,b=cpu(),time.monotonic()
    sieve=set(range(2,344))
    for i in range(2,19):
        sieve.difference_update(range(i*i,344,i))
    pset=sorted(sieve)
    require(len(pset)==68 and pset[-1]==337,'primes')
    def parse(name):
        return [tuple(map(int,line.split())) for line in get('support/'+name+'.txt').splitlines() if line.strip()]
    P,=parse('engelsma')
    rows=parse('optimal342')
    def covered(V):
        return [p for p in pset if len(set(x%p for x in V))==p]
    def check(V,n,d):
        require(tuple(sorted(set(V)))==V and (len(V),V[0],V[-1])==(n,0,d) and not covered(V),'input')
    check(P,343,2340)
    require(2 in covered(P[:-1]+(2339,)),'negative control')
    require(len(rows)==len(set(rows))==16,'row count')
    A=set(P)
    U=set()
    straight=[]
    for i,Y in enumerate(rows,1):
        check(Y,342,2328)
        require(tuple(2328-x for x in Y[::-1]) in rows,'reflection')
        for d in range(2330,2339,2):
            for t in (d,2328-d):
                bad=covered(Y+(t,))
                require(bad and (d!=2334 or 5 in bad),'extension')
        # Check full overlap by shifting a bit set, including both orientations.
        ref=sum(1<<(x//2) for x in P)
        for W in [Y,tuple(2328-v for v in Y)]:
            mask=sum(1<<(x//2) for x in W)
            score=max((ref & ((mask<<t) if t>=0 else (mask>>(-t)))).bit_count() for t in range(-1164,1171))
            require(score<=330,'maximum alignment')
        aligned={2330-v if Y[2]==8 else 2+v for v in Y}
        require(len(aligned&A)==330,'alignment')
        if Y[2]!=8: straight.append(i)
        U.update(aligned)
        losses=sum(x%3==2 for x in Y)
        if not losses: losses=min(sum(x%7==r for x in Y) for r in (2,3,6))
        require(losses>=50,'simple core bound')
    require(straight==[2,3,5,7,9,11,13,15],'straight rows')
    require((len(U),min(U),max(U),len(U-A))==(344,2,2330,12),'union')
    print('343 record and 16 rows verified, 160 extensions fail. For 330 use x+2 on',straight,'and 2330-x elsewhere.')
    H={p:Counter(x%p for x in P) for p in pset}
    omissions={p:next(iter(set(range(p))-h.keys())) for p,h in H.items() if len(h)==p-1}
    require([(omissions[p],min(H[p].values())) for p in pset[:8]]==list(zip([1,1,1,3,5,4,4,15],[343,170,85,55,30,26,19,16])),'small counts')
    require(all((1328-v//2)%q for q in pset if 2<q<=53 for v in A|U),'common center')
    expect={13:(-94,74,89,29),14:(-104,78,90,31),15:(-110,84,93,34),17:(-128,92,119,40),18:(-134,98,119,41),19:(-136,102,150,46)}
    for K in (13,14,15,16,17,18,19,20,21,22,23,24,27,29):
        lo,hi=P[-1-K]-2338,P[K]
        forced={p:r for p,r in omissions.items() if min(H[p].values())>K}
        pool={x for x in range(lo,hi+2339) if all(x%p!=r for p,r in forced.items())}
        starts={x for x in pool if x<=hi}
        windows=Counter()
        gaps=Counter()
        for x in starts:
            for d in (2334,2336,2338):
                y=x+d
                if y not in pool or len(A.intersection(range(x,y+1)))<343-K:continue
                if sum(x<=z<=y for z in pool)<343:continue
                windows[d]+=1
                left=set(range(x+2,y-2328,2))&pool
                right=set(range(x+2330,y,2))&pool
                if left and right:gaps[d]+=1
        print(K,lo,hi,'forced through',max(forced),'extra',len(pool-A),'starts',len(starts),'both',sum(windows.values()),'gaps',sum(gaps.values()))
        if K in expect:require((lo,hi,len(pool-A),len(starts))==expect[K],('initialization',K))
        if K in (13,16,21):require(sum(windows.values())=={13:33,16:43,21:58}[K],('pair count',K))
        if K in (13,19,22,23,29):require(sum(gaps.values())=={13:13,19:23,22:27,23:28,29:52}[K],('gap count',K))
        if K==21:require([windows[d] for d in (2334,2336,2338)]==[26,14,18],'endpoint breakdown')
    extras=sorted(t for t in set(range(-14,2353))-A if all(t%p!=omissions[p] for p in pset if p<=53))
    require(extras==[12,228,254,422,432,468,630,704,872,1142,1164,1310,1370,1392,1428,1680,1748,1994,2168,2324,2342],'CRT envelope')
    for d in (2334,2336,2338):
        legal=set()
        for x in range(-14,15,2):
            for l,r in product(range(2,d-2328,2),repeat=2):
                marks=(x,x+l,x+d-r,x+d)
                changed={p for p,t in omissions.items() if p<=139 and any(v%p==t for v in marks)}
                if changed&{3,5}:continue
                require(len(changed)>=2 or changed=={59},'mandatory changes')
                legal.add(x)
        require(legal=={2334:{-12,-10,0,8},2336:{-12,-6,12},2338:{-10,2,14}}[d],'CRT cases')
    patt=[(2342-omissions[p])%p for p in pset if 2<p<=43]
    require(patt==[1,1,1,5,11,9,9,8,5,27,19,14,30],'forbidden pattern')
    pool={x for x in range(8,2343,2) if all(x%p!=omissions[p] for p in pset if p<=43)}
    require(len(pool-A)==27 and {8,12,2340,2342}<=pool,'forbidden window')
    test={x for x in P if x>=44}|{2378,2382,254,432,468,630,704}
    require((len(test),max(test)-min(test),len(A-test),covered(test))==(343,2338,7,[61,67,71,83,101,103,109]),'cutoff control')
    print(f'Independent input and placement checks {cpu()-a:.3f} CPU {time.monotonic()-b:.3f} elapsed')

def row_bounds():
    a,b=cpu(),time.monotonic()
    rows=[list(map(int,l.split())) for l in get('support/optimal342.txt').splitlines()]
    expected={1:[171,67,67,170,67,172,67,171,67,172,67,172,67,172,67,172],
              3:[213,133,134,212,133,214,134,213,133,214,133,214,134,214,134,214]}
    cases=Counter()
    proof={1:67,3:133,2336:34,2338:68}
    simple=[]
    for index,row in enumerate(rows):
        blocks={}
        for p in range(3,344,2):
            if any(p%q==0 for q in range(3,p,2)):continue
            masks=[0]*p
            for j,x in enumerate(row):
                masks[x%p]|=1<<j
            if masks.count(0)<=4:
                blocks[p]=masks
        def check(marks,alpha,threshold):
            groups=[]
            for p,masks in blocks.items():
                free=set(range(p))-{x%p for x in marks}
                if p==5 and alpha is not None:
                    free&={alpha}
                if not free:return None
                options=[masks[r] for r in free]
                if not min(options):continue
                groups.append(options)
            groups.sort(key=lambda G:-min(map(int.bit_count,G)))
            def enough(j,u):
                if u.bit_count()>=threshold:return True
                if j==len(groups):return False
                return all(enough(j+1,u|m) for m in groups[j])
            return enough(0,0)
        corners=(-2,0,2328,2332)
        for alpha in (1,3):
            m=(alpha-2)%5
            size=expected[alpha][index]
            require(check(corners,m,size) and not check(corners,m,size+1),('core',index,alpha))
        def minimum(primes):
            families=[[mask for i,mask in enumerate(blocks[p]) if i not in {t%p for t in corners}] for p in primes]
            return min((u|v|w).bit_count() for u,v,w in product(*families))
        simple.append(minimum([3,7,23]))
        for d in (2334,2336,2338):
            for f in range(2,d-2328,2):
                for g in range(f,d-2328,2):
                    if d==2334 and (f,g)!=(2,4):continue
                    for l in range(0,d-2328+1,2):
                        for key in ((1,3) if d==2334 else (d,)):
                            marks=(-l,f-l,d-g-l,d-l)
                            m=(key-l)%5 if d==2334 else None
                            result=check(marks,m,proof[key])
                            if result is None:continue
                            require(result,('row gap',index,d,f,g,l,key))
                            cases[key]+=1
    require(cases=={1:64,3:64,2336:240,2338:288},'cases')
    require(min(simple)==65,'three prime bound')
    print('Core minima verified at every row. Three-prime row minima',simple)
    print(f'Independent row unions {cpu()-a:.3f} CPU {time.monotonic()-b:.3f} elapsed')

def exhaustive():
    """Replay the largest common-data claims at each premise strength."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as p:
        d=Path(p).resolve()
        build(d,'independent',HERE/'independent.cpp','verify')
        for x,y in [(13,0),(19,0),(21,1),(29,2),(19,1)]:
            if x==19 and y==1:
                rows=[list(map(int,row.split())) for row in get('support/optimal342.txt').splitlines()]
                vals=sorted({2330-v if row[2]==8 else 2+v for row in rows for v in row})
                data=' '.join(map(str,vals))
                need=325
            else:
                data=get('support/engelsma.txt').decode()
                need=343-x
            msg=execute(f'independent loss {x} mode {y}',d,[str(d/'verify'),str(x),str(y)],
                        [f'independent mode {y} required overlap {need} roots [1-9][0-9]* calls [1-9][0-9]* CPU .* passed'],stdin=data)
            print(msg.strip(),flush=True)

def main():
    start=(cpu(),time.monotonic())
    require(CXX is not None,'C++17 compiler c++ required')
    require(sys.version_info>=(3,10) and __debug__,'Python 3.10+ with assertions required')
    for name in HASHES:get(name)
    require(len(HASHES)==125 and not (ROOT/'paper-15/report.md').exists(),'packet changed')
    if len(sys.argv)==2:
        calculations()
        row_bounds()
        for i in (2,6,8,11,13,14,15,21,22):
            single(i,True)
        exhaustive()
    elif sys.argv[2]=='--sources':
        labels=list(map(int,sys.argv[3:])) or list(range(1,25))
        require(all(1<=i<=24 for i in labels),'paper numbers must lie in 1..24')
        for i in labels:
            single(i)
    else:
        raise SystemExit('Expected PACKET_DIR and optional --sources [N ...]')
    print(f'PASS {cpu()-start[0]:.3f} CPU {time.monotonic()-start[1]:.3f} elapsed')
if __name__=='__main__':
    main()
