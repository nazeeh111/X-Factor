"""Check, resume and combine disjoint ranges for the 220-edge prefix test."""
from pathlib import Path
import argparse,ast,datetime,hashlib,json,os,resource,shutil,subprocess,sys,tempfile,time
from audit import command,countmap,digest,hashes,inspect,intervals,require,verify

HERE=Path(__file__).resolve().parent
COMPILERS={'generate':['generate.cpp'],'balanced':['balanced.cpp'],
           'direct1':['direct.cpp'],'direct3':['direct3.cpp'],'fastrow':['fastrow.cpp']}
EXTRAS={'checks1':['-DSOLVER_FILE="direct.cpp"','check_direct.cpp'],
        'checks3':['-DSOLVER_FILE="direct3.cpp"','check_direct.cpp'],
        'fastcheck':['fastcheck.cpp'],'local_control':['local_control.cpp'],
        'faceaudit':['faceaudit.cpp'],'catalogue_check':['catalogue_check.cpp'],
        'second_basis':['second_basis.cpp'],'parity_check':['parity_check.cpp']}

def sha(data):return hashlib.sha256(data).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=p.parent,delete=False) as f:
        json.dump(value,f,sort_keys=True)
        f.write('\n')
    os.replace(f.name,p)

def children(argv,name,cwd,work):
    attempts=work/'attempts'
    attempts.mkdir(parents=True,exist_ok=True)
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    start=datetime.datetime.now(datetime.timezone.utc).isoformat()
    t=time.monotonic()
    path=attempts/(str(time.time_ns())+'-'+name+'.log')
    with path.open('xb') as stream:
        status=subprocess.run(argv,cwd=cwd,stdout=stream,stderr=subprocess.STDOUT).returncode
    wall=time.monotonic()-t
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    item={'name':name,'cmd':argv,'exit':status,'start':start,'cpu':round(cpu,6),'wall':round(wall,6),
          'children_rss_highwater_bytes':after.ru_maxrss*(1 if sys.platform=='darwin' else 1024),
          'sha256':digest(path)}
    write(path.with_suffix('.json'),item)
    print(f'{name} exit {status}, child CPU {cpu:.3f} seconds, elapsed {wall:.3f} seconds',flush=True)
    if status:
        print(path.read_text()[-2000:],file=sys.stderr,flush=True)
        raise RuntimeError('No proof credit. Inspect '+str(path))
    return item,path.read_text()

def init(work,cache):
    require(sys.byteorder=='little','use a little-endian host')
    require(not (work/'ready.json').exists(),'already prepared, use run or controls')
    work.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='build-',dir=work))
    shutil.copytree(HERE/'code',folder,dirs_exist_ok=True)
    verify(folder,hashes(HERE/'sources.sha256'))
    compiler=os.environ.get('CXX','c++')
    for exe,files in COMPILERS.items():
        children([compiler,'-std=c++17','-O3',*files,'-o',exe],'compile-'+exe,folder,work)
    required=hashes(HERE/'inputs.sha256')
    if cache:
        verify(cache,required)
        for name in required:shutil.copyfile(cache/name,folder/name)
    else:
        for name,argv in [('six',['./balanced']),('unbalanced',['./generate']),
                          ('order56',['./balanced','56']),('order55',['./balanced','55'])]:
            children(argv,name,folder,work)
    verify(folder,required)
    write(work/'ready.json',{'build':folder.name,'executables':{exe:digest(folder/exe) for exe in COMPILERS}})
    print('Ready. Verified all',len(required),'binary inputs.',flush=True)

def ready(work):
    meta=read(work/'ready.json')
    require(Path(meta['build']).name==meta['build'],'invalid build name')
    folder=work/meta['build']
    require(set(meta['executables'])==set(COMPILERS),'incomplete build')
    for source in ['sources.sha256','inputs.sha256']:verify(folder,hashes(HERE/source))
    verify(folder,meta['executables'])
    return folder

def controls(work,extra):
    folder=ready(work)
    compiler=os.environ.get('CXX','c++')
    for source in ['challenge.py','complete.py','contact_control.py']:
        argv=[sys.executable,'-B','-S',source]+([] if source=='challenge.py' else ['--check'])
        print(children(argv,source,folder,work)[1],flush=True)
    for exe,files in EXTRAS.items():
        if not extra and exe in ('second_basis','parity_check'):continue
        children([compiler,'-std=c++17','-O3',*files,'-o',exe],'compile-'+exe,folder,work)
        variants={'fastcheck':[['1'],['0']],'second_basis':[['56'],['55']]}.get(exe,[[]])
        for args in variants:print(children(['./'+exe,*args],exe,folder,work)[1],flush=True)

def validate(job,item):
    require(item['job']==job and item['proof_id']==proof_id(),'wrong input, interval or solver')
    report=item['receipt']
    require(report['exit']==0 and report['name']==job['name'] and report['cmd']==command(job),'unsuccessful or incorrect command')
    require(report['cpu']>=0 and report['wall']>=0,'negative cost')
    require(sha(item['body'].encode())==report['sha256'],'receipt hash mismatch')
    return inspect(job,item['body'])

def proof_id():
    return sha(b''.join((HERE/path).read_bytes() for path in ('sources.sha256','inputs.sha256','jobs.json')))

def collect(jobs,roots):
    index={j['name']:j for j in jobs}
    records={}
    duplicates=0
    for folder in roots:
        for artifact in sorted(folder.glob('*.json')):
            name=artifact.stem
            require(name in index,'unrecognized record '+name)
            item=read(artifact)
            stats,stable=validate(index[name],item)
            if name in records:
                require(records[name][1]==stable,'conflicting duplicate '+name)
                duplicates+=1
            else:records[name]=(stats,stable,item)
    if duplicates:print('Identical stable duplicates counted once',duplicates,file=sys.stderr)
    return records

def selected(args,jobs,records):
    names={j['name'] for j in jobs}
    files={j['file'] for j in jobs}
    require(set(args.job)<=names and set(args.file)<=files,'unknown job or input')
    shard,parts=map(int,args.shard.split('/'))
    require(0<=shard<parts,'shards are numbered from zero')
    out=[]
    for i,j in enumerate(jobs):
        if j['name'] in records or i%parts!=shard:continue
        if args.file and j['file'] not in args.file:continue
        if args.job and j['name'] not in args.job:continue
        out.append(j)
    return out

def status(jobs,records,planned):
    done=sum(r[0][0] for r in records.values())
    residual=sum(r[0][-1] for r in records.values())
    missing=[j for j in jobs if j['name'] not in records]
    return {'proof_id':proof_id(),'masks_covered':done,'masks_pending':6182936-done,
            'jobs_covered':len(records),'jobs_pending':len(missing),'labelled_residuals':residual,
            'remaining':missing,'selected':[j['name'] for j in planned]}

def run(work,planned,limit):
    folder=ready(work)
    for job in planned[:limit]:
        key=job['name']
        target=work/'records'/(key+'.json')
        require(not target.exists(),'record already present '+key)
        receipt,body=children(command(job),key,folder,work)
        item={'proof_id':proof_id(),'job':job,'receipt':receipt,'body':body}
        validate(job,item)
        write(target,item)
        validate(job,read(target))
        print(body.splitlines()[-1],flush=True)

def opposite(work,jobs,records):
    # Retain exact inputs and outputs for replay on managed filesystems.
    folder=Path(tempfile.mkdtemp(prefix='opposite-',dir=work))
    active=[]
    expected=0
    for j in jobs:
        key=j['name']
        if key not in records:continue
        stats,stable,item=records[key]
        if not stats[-1]:continue
        path=folder/(key+'.log')
        path.write_text(item['body'])
        active.append(str(path))
        expected+=stats[-1]
    if not active:
        print('No printed residuals in the selected records.')
        return
    for script,prefix in [('complete.py','Continuation '),('contact_control.py','Contact check ')]:
        _,body=children([sys.executable,'-B','-S',str(HERE/'code'/script),*active],script,folder,work)
        last=body.strip().splitlines()[-1]
        require(last.startswith(prefix),'incomplete result '+script)
        stats=ast.literal_eval(last[len(prefix):])
        require(stats['forests']==expected,'missed an opposite graph')
        print(body,flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['status','prepare','controls','run','check','verify'])
    ap.add_argument('--work',type=Path,default=Path('work219'))
    ap.add_argument('--inputs',type=Path,help='optional directory containing all 37 input files')
    ap.add_argument('--add',type=Path,action='append',default=[],help='additional records directory, repeat as needed')
    ap.add_argument('--fresh',action='store_true',help='do not credit packaged records')
    ap.add_argument('--extra',action='store_true',help='also run alternate basis checks')
    ap.add_argument('--shard',default='0/1',help='stable zero-based index/count')
    ap.add_argument('--job',action='append',default=[])
    ap.add_argument('--file',action='append',default=[])
    ap.add_argument('--limit',type=int)
    ap.add_argument('--json',action='store_true')
    args=ap.parse_args()
    verify(HERE,hashes(HERE/'proof.sha256'))
    jobs=read(HERE/'jobs.json')
    intervals(jobs)
    for j in jobs:
        require(j['name']==f"run-{j['solver']}-{j['file'][:-4]}-{j['start']}-{j['stop']}",'invalid job name')
        require(j['solver'] in COMPILERS,'solver unavailable')
    work=args.work.resolve()
    if args.mode=='prepare':return init(work,args.inputs.resolve() if args.inputs else None)
    if args.mode=='controls':return controls(work,args.extra)
    base=[] if args.fresh else [HERE/'records']
    for x in args.add:require(x.is_dir(),'missing records folder '+str(x))
    records=collect(jobs,base+[work/'records',*args.add])
    planned=selected(args,jobs,records)
    info=status(jobs,records,planned)
    if args.json:print(json.dumps(info,indent=2),flush=True)
    else:
        print('Covered',info['masks_covered'],'masks, pending',info['masks_pending'],'masks,',info['jobs_pending'],'jobs, residuals',info['labelled_residuals'],flush=True)
        if args.mode=='status':
            for job in planned:print(job['name'],flush=True)
    if args.mode=='run':
        require(args.limit is None or args.limit>0,'invalid limit')
        return run(work,planned,args.limit)
    if args.mode in ('check','verify'):
        work.mkdir(parents=True,exist_ok=True)
        opposite(work,jobs,records)
        if info['jobs_pending']:
            print('INCOMPLETE. No exclusion for uncovered ranges.',flush=True)
            if args.mode=='verify':raise SystemExit(3)
        else:
            require(info['masks_covered']==6182936,'count')
            print('Intervals complete. Conditional on the stated forest bounds and finite programs, no 220-edge prefix remains.',flush=True)
if __name__=='__main__':main()
