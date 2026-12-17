"""Reconstruct the independent order-111 calculation offline."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from stage import HERE,assemble,check,manifest,require,verify_prior
from audit import inspect,sole,UNBALANCED,ORDER

# The old generation programs are reproduced from the pinned earlier review.
SOURCES={
    'images':'relabel.cpp',
    'raw':'unpruned.cpp',
    'alternate':'alternate.cpp',
    'generate':'generate.cpp',
    'generate_high':'more/generate_high.cpp',
    'primary':'elevenx.cpp',
    'dense55':'dense55.cpp',
    'rank55':'rank55.cpp',
    'small56':'small56.cpp',
    'choose56':'choose56.cpp',
    'parity_check':'parity_check.cpp',
    'checkgen':'checkgen.cpp',
    'control':'control.cpp',
    'target':'test_target.cpp',
    'charges':'test_joint.cpp',
    'assign':'assign.cpp',
    'rank':'rank.cpp',
    'flow':'flow.cpp',
    'chargefast':'chargefast.cpp',
    'rowcheck':'rowcheck.cpp',
    'spatial':'spatial.cpp',
    'boundaries':'occupancy_test.cpp',
}
SUPPORT={
    'controls':['./control'],
    'target':['./target'],
    'boundaries':['./boundaries'],
    'six':['./dense55'],
    'parity':['./parity_check'],
    'charges':['./charges'],
    'chargefast':['./chargefast'],
    'rowsneutral':['./rowcheck','1'],
    'rowsactive':['./rowcheck','0'],
    'vacancies':['python3','-B','-S','vacancies.py'],
    'highgen':['./generate_high'],
    'diagonal':['python3','-B','-S','diagonal.py'],
    'select56':['./choose56','more/high-56.bin','44','55','first56'],
    'checkgen':['./checkgen'],
}
CATALOGUES={
    'gen':['./generate'],
    'generate55':['./rank55','43','0','1','accepted55.bin'],
    'generate56':['./small56','43','0','1','accepted56.bin'],
    'batches':['python3','-B','-S','batches.py'],
    'assign':['./assign'],
    'images':['./images'],
    'rawfull':['./raw', '1'],
    'alternate55':['./alternate', '55', '44', '54', 'accepted55.bin'],
    'alternate56':['./alternate', '56', '43', '43', 'accepted56.bin'],
}
SURFACE={'sixroute','rapid','flow','basic'}
DIRECTIONAL={'primary','rank','combined','quick','spatial'}
def plan():
    return json.loads((HERE/'jobs.json').read_text())

def command(job):
    solver=job['solver']
    path=job['path']
    lo,hi=job['start'],job['stop']
    if solver=='primary':
        size=int(Path(path).stem.split('-')[-1])
        require(size in UNBALANCED and path==f'q7-{size}.bin','unbalanced file')
        run=['./primary',str(size),path]
        if size==57:return run+[str(lo),str(hi),'1']
        require(lo==0 and hi==UNBALANCED[size],'wrong unbalanced range')
        return run
    if solver in DIRECTIONAL:
        size=ORDER[Path(path).stem[0]]
        return ['./'+solver,str(size),path,'48',str(lo),str(hi),'1']
    require(solver in SURFACE,'unsupported method')
    token=job['name']
    prefix={'sixroute':'six','rapid':'rapid','flow':'flow','basic':'strong'}[solver]
    require(job['record']==f'more/{prefix}-{token}-{lo}-{hi}-1.bin','unexpected output name')
    return ['./'+solver,path,str(lo),str(hi),'1',token]

def controls(logs):
    sole(logs['controls'],r'Vacancy rejected=38502 at least 99 edges=336 retained unbalanced=0 retained nonzero width=60')
    sole(logs['controls'],r'Order 111 controls=40070 vacancy permitted=1568 extra-edge negatives=1568 unbalanced=20560 first 55=6108 positive width=19190')
    sole(logs['target'],r'Exact 111-side controls at 55=12 at 56=12 stricter negatives=48 stronger with one endpoint=[1-9]\d* largest actual bound=\d+')
    sole(logs['charges'],r'Six-cube charges=[1-9]\d* additional omitted tips=[1-9]\d* require their credit=\d+ small opposite order=[1-9]\d* positive crossing width=[1-9]\d* sampled out=\d+')
    require(logs['charges'].strip()==logs['chargefast'].strip(),'disagreement in local lower-bound controls')
    sole(logs['vacancies'],r'Labelled cuts 2264 colour tests 27168 false rule with no contacts loses 5040')
    sole(logs['vacancies'],r'Construction length 191 colour tests 576 false rule with no contacts loses 19')
    sole(logs['rowsneutral'],r'Rows neutral=1 groups=40 skipped=0 products=262440 local=1271 charge failures=0 retained=1271 positive width=57 nonempty groups=40')
    sole(logs['rowsactive'],r'Rows neutral=0 groups=40 skipped=0 products=262440 local=1271 charge failures=1255 retained=16 positive width=0 nonempty groups=16')
    for n,size in enumerate([3403,581,43,13,0,0,0,0],57):
        top=sole(logs['diagonal'],rf'High diagonal order {n} classes {size} maximum (-?\d+)')
        require((n-12<=int(top)<=48 if size else int(top)==-1),'wrong diagonal bound')
    sole(logs['boundaries'],r'Face masks=14911 anchors=105 sampled maxima=5250 ties=3505 below cardinality=4818')
    sole(logs['boundaries'],r'Placement controls=40 stricter negatives=80 additional vacancy exclusions=0')
    sole(logs['checkgen'],r'Order-56 first sides at 44 and above compared=172476')

def additional(logs):
    sole(logs['images'],r'Original placements=40 first classes=[1-9]\d* face choices=1400 transformed=2800 width zero=1120 width one=1680')
    count=0
    for size,n in UNBALANCED.items():
        count+=n
        sole(logs['rawfull'],rf'Unscreened size={size} records={n} stride=1 cumulative={count} solutions=0')
    sole(logs['alternate55'],r'Alternate construction order=55 edges=44\.\.54 classes=724258')
    sole(logs['alternate56'],r'Alternate construction order=56 edges=43\.\.43 classes=181015')

def recorded_receipt(name,entry,expected):
    require(entry.get('exit')==0 and entry.get('log')==name+'.log','failed receipt '+name)
    if name=='vacancies':expected=['python3','-B','-S','src/vacancies.py','../release/more/controls.cpp']
    if name=='diagonal':expected=['python3','-B','-S','src/diagonal.py']
    if name=='batches':expected=['python3','-B','-S','src/batches.py']
    require(entry.get('command')==expected,'changed recorded command '+name)

def stored(frontiers,previous,jobs):
    data={}
    for name,cmd in list(SUPPORT.items())+list(CATALOGUES.items())+[(j['name'],command(j)) for j in jobs]:
        if name=='gen':
            path=frontiers/'cube223/review/gen.log'
        elif name=='highgen':
            path=previous/'logs/highgen.log'
        else:
            path=HERE/'logs'/(name+'.log')
        lines=path.read_text().splitlines()
        receipt=json.loads(lines.pop())
        require(receipt['exit']==0 and receipt['log']==name+'.log','wrong receipt '+name)
        if name not in {'gen','highgen'}:recorded_receipt(name,receipt,cmd)
        require(name not in data,'repeated job '+name)
        data[name]='\n'.join(lines)
    controls(data)
    additional(data)
    return data

def generated_inputs(directory,frontiers,previous):
    if sys.byteorder=='little':
        for p in (frontiers/'cube223/review/catalogue.sha256',previous/'high.sha256',HERE/'inputs.sha256'):
            check(directory,manifest(p))
    print('Binary input checks complete.',flush=True)

def compare(first,second,jobs):
    terminal={j['name'] for j in jobs}
    require(set(first)==set(second),'different command lists')
    count=0
    def canonical(name,body):
        lines=body.splitlines()
        if name in terminal:lines=lines[-2:]
        return [re.sub(r' cpu=\S+', '', line.rstrip()) for line in lines]
    for name in sorted(first):
        a=canonical(name,first[name])
        b=canonical(name,second[name])
        require(a==b,'counter disagreement '+name)
        count+=len(a)
    print(f'Comparison matched {len(first)} programs or jobs and {count} stable lines.',flush=True)

def run(frontiers,previous,work,mode,jobs):
    assemble(frontiers,previous,work)
    if mode=='stage':return
    built=set()
    logs={}
    def execute(argv,name=None):
        before=os.times()
        shown=['python3',*argv[1:]] if argv[0]==sys.executable else argv
        print('Running',*shown,flush=True)
        if name is None:
            subprocess.run(argv,cwd=work,check=True)
        else:
            p=work/(name+'.log')
            with p.open('x') as stream:
                subprocess.run(argv,cwd=work,stdout=stream,check=True)
            logs[name]=p.read_text()
            print(*logs[name].splitlines()[-3:],sep='\n',flush=True)
        after=os.times()
        cpu=after.children_user+after.children_system-before.children_user-before.children_system
        print(f'CPU seconds {cpu:.3f}, elapsed {after.elapsed-before.elapsed:.3f}.',flush=True)
    def launch(name,cmd):
        if cmd[0].startswith('./'):
            exe=cmd[0][2:]
            if exe not in built:
                execute([os.environ.get('CXX','c++'),'-O3','-std=c++17','-I.','-Imore',SOURCES[exe],'-o',exe])
                built.add(exe)
        elif cmd[0]=='python3':
            cmd=[sys.executable,*cmd[1:]]
        else:raise ValueError('unsupported command')
        execute(cmd,name)
    for name,cmd in SUPPORT.items():launch(name,cmd)
    controls(logs)
    if mode=='controls':return
    (work/'bands').mkdir()
    for name,cmd in CATALOGUES.items():launch(name,cmd)
    generated_inputs(work,frontiers,previous)
    additional(logs)
    if mode=='inputs':return
    for job in jobs:launch(job['name'],command(job))
    inspect(logs,jobs,work)
    print('Conditional on the four pinned earlier layer exclusions, an induced path in Q9 has at most 220 edges.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode',choices=('full','controls','inputs','recorded','compare','stage'),default='full')
    p.add_argument('--work',type=Path,help='a new working directory, or an existing one in compare or recorded mode')
    p.add_argument('--frontiers',type=Path,default=HERE.parent.parent)
    p.add_argument('--review221',type=Path)
    a=p.parse_args()
    frontiers=a.frontiers.resolve()
    previous=(a.review221 or frontiers/'cube221/review').resolve()
    check(HERE,manifest(HERE/'proof.sha256'))
    jobs=plan()
    work=a.work.resolve() if a.work else None
    if a.mode in ('recorded','compare'):
        verify_prior(frontiers,previous)
        logs=stored(frontiers,previous,jobs)
        if work:generated_inputs(work,frontiers,previous)
        inspect(logs,jobs,work,verbose=a.mode=='recorded')
        if a.mode=='compare':
            require(work,'a retained full work directory is required')
            fresh={key:(work/(key+'.log')).read_text() for key in logs}
            controls(fresh)
            additional(fresh)
            inspect(fresh,jobs,work)
            compare(logs,fresh,jobs)
        return
    if work:
        run(frontiers,previous,work,a.mode,jobs)
    else:
        with tempfile.TemporaryDirectory(prefix='cube-review-') as tmp:
            run(frontiers,previous,Path(tmp)/'run',a.mode,jobs)

if __name__=='__main__':
    main()
