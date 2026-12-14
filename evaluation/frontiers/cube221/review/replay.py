"""Offline reproduction, with no binaries or catalogues as trusted inputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
FACES=[
    ('regular','regular',0,None),
    ('mixed-first','mixed',0,500),
    ('mixed-1500','mixed',500,1500),
    ('mixed-2500','mixed',1500,2500),
    ('mixed-3500','mixed',2500,3500),
    ('mixed-4500','mixed',3500,4500),
    ('mixed-5500','mixed',4500,5500),
    ('mixed-6500','mixed',5500,6500),
    ('mixed-7186','mixed',6500,7186),
]
OTHER=[
    ('residual-low',44,46,0,None),
    ('e47a',47,47,0,6000),
    ('e47b',47,47,6000,12000),
    ('e47c',47,47,12000,18209),
    ('e48a',48,48,0,6000),
    ('e48b',48,48,6000,12000),
    ('e48c',48,48,12000,18000),
    ('e48d',48,48,18000,23675),
    ('high49',49,49,0,None),
    ('high50',50,52,0,None),
]

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(file):
    h=hashlib.sha256()
    with file.open('rb') as stream:
        for block in iter(lambda:stream.read(1<<20), b''):
            h.update(block)
    return h.hexdigest()

def manifest(path):
    entries={}
    for row in path.read_text().splitlines():
        hexdigest,name=row.split()
        require(re.fullmatch('[a-f0-9]{64}',hexdigest) and name not in entries,
                'invalid or duplicate digest entry in '+str(path))
        require(not Path(name).is_absolute() and '..' not in Path(name).parts,'unsafe manifest name')
        entries[name]=hexdigest
    require(entries,'empty manifest '+str(path))
    return entries

def verify(base, entries):
    for name, hexdigest in entries.items():
        require(digest(base/name)==hexdigest, 'digest mismatch '+str(base/name))

def inputs(frontiers):
    own=manifest(HERE/'proof.sha256')
    verify(HERE,own)
    print(f'Review sources and receipts verified ({len(own)} files).',flush=True)
    entries=manifest(HERE/'previous.sha256')
    verify(frontiers,entries)
    print(f'Pinned sources and prior evidence verified ({len(entries)} files).',flush=True)
    return frontiers/'cube223'/'review'

def one(log, pattern):
    rows=re.findall('^'+pattern+'$',log,flags=re.M)
    require(len(rows)==1,'missing or duplicated line matching '+pattern)
    return rows[0]

def entries_by_size(log,lo):
    result={}
    for size in range(64,lo-1,-1):
        result[size]=int(one(log,rf'Q7 size={size} representatives=(\d+) cpu=\S+'))
    return result

def labels(path):
    raw=path.read_bytes()
    n=struct.unpack_from('=Q',raw,0)[0]
    require(len(raw)==8+16*n,'short or overlong file '+str(path))
    records={raw[i:i+16] for i in range(8,len(raw),16)}
    require(len(records)==n,'duplicate record in '+str(path))
    return records

def partition_audit(directory):
    reg,other,mix,rest=[labels(directory/'more'/name)
        for name in ('regular.bin','other.bin','mixed.bin','remaining.bin')]
    require(not(reg & other) and not(mix & rest) and other==(mix|rest),'invalid partition')
    require(reg|other <= labels(directory/'more/high-56.bin'),'unknown input record')
    print('Verified both disjoint partitions and membership in the generated catalogue.',flush=True)

def census(logs,prior,directory=None):
    unbalanced=entries_by_size((prior/'gen.log').read_text(),57)
    high=entries_by_size(logs['highgen'],56)
    require(sum(unbalanced.values())==4507843 and high[56]==503287,'catalogue count')
    sweep=logs['sweep112']
    for size,n in unbalanced.items():
        one(sweep,rf'Input size {size} count={n} from=0 to={n}')
        one(sweep,rf'Completed size {size} \[0,{n}\) of {n} cumulative masks=0')
    one(sweep,r'Q6 exact positive observed once while continuing\.')
    path=one(sweep,r'Complete observations=0 largest possible opposite bound=-1 records=(more/records112-64-57-0-\d+\.bin)')
    if directory:
        require((directory/path).stat().st_size==0,'unexpected observation on the unbalanced sweep')
    for m in range(219,224):
        one(sweep,rf'M>={m} remain after upper bound=0')
    one(logs['highgen'],r'Q4 masks=65536 forests=14911 maxv=8 disjoint pairs=16814275 pairs with negative deficit=0')
    one(logs['highgen'],r'Q6 v=28 e>=19 .* representatives=9615 maximum edges=26 .*')
    prepared=logs['split']
    n,live,jobs,regular,other=map(int,one(prepared,r'Catalogue masks=(\d+) surviving profile=(\d+) queued=(\d+) regular=(\d+) other=(\d+)'))
    require(n==high[56] and n>=live>=jobs>0 and jobs==regular+other,'balanced orbit coverage')
    require((live,jobs,regular,other)==(464460,148663,38467,110196),'unexpected balanced cardinalities')
    byEdge={}
    for e in range(44,56):
        byEdge[e]=tuple(map(int,one(prepared,rf'e={e} regular=(\d+) other=(\d+)')))
    require(tuple(map(sum,zip(*byEdge.values())))==(regular,other),'partition by edge count')
    second=logs['groups']
    n2,mixed,remaining=map(int,one(second,r'Other=(\d+) mixed=(\d+) remaining=(\d+)'))
    require(n2==other and mixed+remaining==other,'missing second-stage representatives')
    require((mixed,remaining)==(7186,103010),'unexpected second-stage counts')
    secondByEdge={}
    for e in range(44,56):
        secondByEdge[e]=tuple(map(int,one(second,rf'e={e} mixed=(\d+) remaining=(\d+)')))
        require(sum(secondByEdge[e])==byEdge[e][1],'inconsistent secondary classification')
    require(tuple(map(sum,zip(*secondByEdge.values())))==(mixed,remaining),'secondary classes')
    if directory:
        for sizes,prefix in [(unbalanced,'q7-'),(high,'more/high-')]:
            for size,nrows in sizes.items():
                check_file(directory/f'{prefix}{size}.bin',nrows)
        check_file(directory/'more/regular.bin',regular)
        check_file(directory/'more/other.bin',other)
        check_file(directory/'more/mixed.bin',mixed)
        check_file(directory/'more/remaining.bin',remaining)
        partition_audit(directory)
    totals=[0,0,0]
    def claim(log,terminal,pattern):
        lines=log.splitlines()
        row,stats=lines[-2:]
        match=re.fullmatch(terminal,row)
        require(match is not None,'incomplete final interval '+row)
        results=re.fullmatch(pattern,stats)
        require(results is not None,'missing threshold figures')
        counts=results.groupdict()
        remain=[int(counts[f'c{i}']) for i in range(3)]
        top=int(counts['top'])
        checked=int(counts['checked'])
        forests=int(counts['forests'])
        passed=int(counts['passed'])
        require(passed>=checked>=forests>=remain[0],'inconsistent threshold counters')
        require(int(counts['first'])>=top,'a refined upper bound is larger than the initial one')
        require(checked>=passed//10000,'missing periodic checks')
        if 'widths' in counts:
            require(int(counts['evals'])==forests==sum(map(int,counts['widths'].split())),
                    'inconsistent face evaluations')
            require(int(counts['nodes'])>=int(counts['leaves'])>=passed,'inconsistent face visits')
        require(not any(remain) and top<109,'an order-109 continuation is unresolved')
        require(all((top>=109+j)==bool(remain[j]) for j in range(3)),'opposite thresholds')
        for j in range(3):
            totals[j]+=remain[j]
        if directory:
            path=directory/match.groups()[-1]
            require(path.stat().st_size==32*remain[0],'observation file length')
        print(row,stats,sep='\n',flush=True)
    suffix=(r'further109=(?P<c0>\d+) further110=(?P<c1>\d+) further111=(?P<c2>\d+) '
            r'first=(?P<first>-?\d+) top=(?P<top>-?\d+) cpu=\S+')
    for branch,count in [('regular',regular),('mixed',mixed)]:
        cursor=0
        for tag,method,start,stop in FACES:
            if branch!=method:continue
            if stop is None:stop=count
            require(cursor==start and start<stop<=count,'wrong face interval')
            blocks=logs[tag]
            one(blocks,rf'{branch} interval \[{start},{stop}\) of {count}')
            claim(blocks,rf'{branch} completed \[{start},{stop}\) of {count} records=(\S+)',
                  r'nodes=(?P<nodes>\d+) leaves=(?P<leaves>\d+) passed=(?P<passed>\d+) '
                  r'forests=(?P<forests>\d+) evals=(?P<evals>\d+) fixed=(?P<checked>\d+) '
                  +suffix+r' widths(?P<widths>(?: \d+){14})')
            cursor=stop
        require(cursor==count,'incomplete face search')
    covered=[]
    for run in OTHER:
        tag,first,last,start,end=run
        log=logs[tag]
        n=sum(secondByEdge[i][1] for i in range(first,last+1))
        if end is None:end=n
        require(0<=start<end<=n,'invalid range')
        one(log,rf'Other E={first}\.\.{last} interval \[{start},{end}\) of {n} step=1')
        claim(log,rf'Other E={first}\.\.{last} completed \[{start},{end}\) of {n} step=1 visited={end-start} records=(\S+)',
              r'Complete degrees=(?P<passed>\d+) direct=(?P<checked>\d+) forests=(?P<forests>\d+) '+suffix)
        covered.append((first,last,start,end))
    for first,last in sorted(set((a,b) for a,b,_,_ in covered)):
        n=sum(secondByEdge[i][1] for i in range(first,last+1))
        position=0
        for a,b,l,h in sorted(covered):
            if (a,b)==(first,last):
                require(position==l,'gap or overlap in jobs')
                position=h
        require(n==position,'missing end of jobs')
    for e,(_,amount) in secondByEdge.items():
        if amount:
            require(sum(a<=e<=b for a,b in set((a,b) for a,b,_,_ in covered))==1,
                    'gap or overlap in edge classes')
    print(f'Unbalanced masks {sum(unbalanced.values())}. Balanced jobs {jobs}. '
          f'Cases left at opposite orders 109, 110 and 111 are {totals}.',flush=True)

def check_file(path,n):
    with path.open('rb') as f:
        require(struct.unpack('=Q',f.read(8))[0]==n and path.stat().st_size==8+16*n,
                'wrong generated count '+str(path))

def check_receipt(name,receipt):
    commands={
        'highgen':['./more/generate_high'],
        'sweep112':['./more/sweep','64','57'],
        'split':['./split'],
        'groups':['./rows','groups'],
        'controls':['./controls'],
        'row-tests':['./row-tests'],
        'fixed-partner':['./extra_controls'],
        'labels':['python3','-B','-S','../release/label_controls.py'],
        'screen-tests':['./screen-check'],
        'face-tests':['./face-check'],
    }
    for tag,method,start,end in FACES:
        args=['./rows',method]
        if start or end is not None:args.append(str(start))
        if end is not None:args.append(str(end))
        commands[tag]=args
    for tag,first,last,start,end in OTHER:
        args=['./remaining',str(first),str(last)]
        if start or end is not None:args.append(str(start))
        if end is not None:args.append(str(end))
        commands[tag]=args
    require(receipt.get('exit')==0 and receipt.get('log')==name+'.log','missing successful receipt '+name)
    require(receipt.get('command')==commands[name],'recorded command mismatch '+name)

def read_recorded(prior,directory=None):
    def read(name):
        data=(HERE/'logs'/f'{name}.log').read_text().splitlines()
        receipt=json.loads(data.pop())
        check_receipt(name,receipt)
        return '\n'.join(data)
    keys=('highgen','sweep112','split','groups','controls','row-tests','fixed-partner','labels','screen-tests','face-tests')
    logs={name:read(name) for name in list(keys)+[row[0] for row in OTHER+FACES]}
    one(logs['face-tests'],r'Degree configurations in Q7=16384 in Q8=65536')
    one(logs['face-tests'],r'All local crossing encodings=\d+ first classes=\d+ compatible pairs tested=\d+')
    one(logs['screen-tests'],r'Direct order checks=168 omission sets=[1-9]\d+')
    one(logs['controls'],r'Q4 partner queries=1557 empty=777 masks=5361 actual path cuts=2264 tight=816 lost under false no-endpoint rule=992')
    one(logs['fixed-partner'],r'Q4 forests=14911 partial free graphs=89662 zero size slack=11033')
    one(logs['fixed-partner'],r'Order-112 exact partners=202 nonzero widths=30 fixed extra-edge negatives=202')
    one(logs['row-tests'],r'Independent partner and endpoint checks=64 extra-edge negatives=64')
    one(logs['controls'],r'Q8 positive v=112 e=104 path components=8 of size 14\. Independent crossing choices=129 opposite bounds by endpoints=83,87,91')
    one(logs['controls'],r'191-edge construction actual crossing cuts=18 in folded scope=10')
    one(logs['row-tests'],r'Index 192 unscreened .* forests=81155 .* widths 81058 97 .*')
    one(logs['row-tests'],r'Mixed index 62 .* forests=1765 .*')
    one(logs['row-tests'],r'Mixed index 5028 .* forests=923 .*')
    for i,expected in enumerate(['[83, 87, 91]','[91, 90, 90]','[106, 105, 106]']):
        one(logs['labels'],rf'Fixture {i} direction counts .* size bounds by endpoint count {re.escape(expected)} choices \d+')
    if directory and sys.byteorder=='little':
        for path in (prior/'catalogue.sha256',HERE/'high.sha256',HERE/'partition.sha256'):
            verify(directory,manifest(path))
    census(logs,prior,directory)
    print('Recorded cardinalities, intervals, termination and attachment audit agree.')
    return logs

def run(frontiers,prior,work,mode):
    (work/'more').mkdir()
    def copy(source,target):
        shutil.copyfile(source,work/target)
    for name in ('generate.cpp','axes.hpp','fast_partner.cpp','more/extension.hpp'):
        copy(prior/name,name)
    copy(frontiers/'cube/review/parity.cpp','parity.cpp')
    for folder in (HERE,HERE/'more'):
        for file in folder.iterdir():
            if file.suffix in ('.cpp','.py','.hpp','.patch'):
                copy(file,file.relative_to(HERE))
    def command(args,name=None):
        line=['python3',*args[1:]] if args[0]==sys.executable else args
        print('Running',*line,flush=True)
        before=os.times()
        if name is None:
            subprocess.run(args,cwd=work,check=True)
        else:
            path=work/(name+'.log')
            with path.open('x') as stream:
                subprocess.run(args,cwd=work,stdout=stream,check=True)
        after=os.times()
        cpu=after.children_user+after.children_system-before.children_user-before.children_system
        print(f'Subprocess CPU {cpu:.3f} seconds. Elapsed {after.elapsed-before.elapsed:.3f} seconds.',flush=True)
        if name is None:return None
        result=path.read_text()
        print(*result.splitlines()[-7:],sep='\n',flush=True)
        return result
    command([sys.executable,'-B','-S','more/derive.py'])
    require(digest(work/'more/observed.hpp')=='9c1e076f7697c96884e25abc307582363842b4193f13668965f447e772cad4c5',
            'observer source differs')
    command([sys.executable,'-B','-S','more/apply.py'])
    if mode=='stage':
        return
    def build(src,exe):
        command([os.environ.get('CXX','c++'),'-O3','-std=c++17','-I.',src,'-o',exe])
    command([sys.executable,'-B','-S','label_controls.py'],'labels')
    build('more/controls.cpp','controls')
    command(['./controls'],'controls')
    build('extra_controls.cpp','extra_controls')
    command(['./extra_controls'],'fixed-partner')
    build('screen_controls.cpp','screen_controls')
    command(['./screen_controls'],'screen-tests')
    build('face_controls.cpp','face_controls')
    command(['./face_controls'],'face-tests')
    build('more/generate_high.cpp','generate_high')
    high=command(['./generate_high'],'highgen')
    if sys.byteorder=='little':
        verify(work,manifest(HERE/'high.sha256'))
    build('inspect_blocks.cpp','inspect_blocks')
    command(['./inspect_blocks'],'row-tests')
    if mode=='controls':
        return
    build('generate.cpp','generate')
    build('more/sweep.cpp','sweep')
    build('more/plan.cpp','plan')
    build('more/blocks.cpp','blocks')
    build('other.cpp','other')
    generate=command(['./generate'],'gen')
    require(entries_by_size(generate,57)==entries_by_size((prior/'gen.log').read_text(),57),'first catalogue coverage')
    if sys.byteorder=='little':
        verify(work,manifest(prior/'catalogue.sha256'))
    logs={'highgen':high}
    logs['sweep112']=command(['./sweep','64','57'],'sweep112')
    logs['split']=command(['./plan'],'split')
    logs['groups']=command(['./blocks','groups'],'groups')
    if sys.byteorder=='little':
        verify(work,manifest(HERE/'partition.sha256'))
    for tag,method,start,stop in FACES:
        args=['./blocks',method,str(start)]
        if stop is not None:args.append(str(stop))
        logs[tag]=command(args,tag)
    for tag,first,last,start,end in OTHER:
        args=['./other',str(first),str(last),str(start)]
        if end is not None:args.append(str(end))
        logs[tag]=command(args,tag)
    census(logs,prior,work)
    print('Complete new exclusion. Conditional on the three pinned prior exclusions, a Q9 path has at most 221 edges.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frontiers',type=Path,default=HERE.parent.parent,
                   help='path to evaluation/frontiers when the review lives outside its normal location')
    p.add_argument('--mode',choices=('full','controls','stage','recorded'),default='full')
    p.add_argument('--work',type=Path,help='retain artifacts here, or audit an existing directory in recorded mode')
    a=p.parse_args()
    frontiers=a.frontiers.resolve()
    prior=inputs(frontiers)
    if a.mode=='recorded':
        read_recorded(prior,a.work)
        return
    if a.work:
        work=a.work.resolve()
        work.mkdir()
        run(frontiers,prior,work,a.mode)
    else:
        with tempfile.TemporaryDirectory(prefix='cube-review-',dir=Path.cwd()) as tmp:
            run(frontiers,prior,Path(tmp),a.mode)

if __name__=='__main__':
    main()
