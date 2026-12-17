"""Independent technical reader. Only the declared, previously read sources can run.
Usage: python3 -IBS replay.py [paper-04 paper-21 ...] [--only=name[,name...]]
Layout: packet directory ../follow-review/math, ../follow-review/math-evidence.json.
"""
from pathlib import Path
from hashlib import sha256
import os, sys, time, datetime, tempfile, subprocess, json, resource, shutil, platform
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/'follow-review'/'math'
PIN='475b4f0a7fa1816147f9ed4946cb3b18120d40fb4b68bd4ef4a0376e494f1297'
PACKET='11dd79ede6bfbbbf5b1083915b26df575be0b300023ad89ca66eb6566be5e37c'
def digest(p): return sha256(p.read_bytes()).hexdigest()
def verify():
    mf=BASE.with_name('math-evidence.json')
    assert digest(mf)==PIN
    manifest=json.loads(mf.read_text())
    assert all(not p.is_symlink() for p in BASE.rglob('*'))
    actual={str(p.relative_to(BASE)):digest(p) for p in BASE.rglob('*') if p.is_file()}
    assert manifest==actual
    return manifest
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='milliseconds')
def cpu():
    u=resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime+u.ru_stime
def log(name,row):
    with (HERE/name).open('a') as out:
        print(json.dumps(row,sort_keys=True),file=out,flush=True)
def run(args,root,outdir,label,seconds=180,stdin=None):
    global remaining
    seconds=min(seconds,max(1,int(remaining)))
    if remaining<2: raise RuntimeError('Local cap reached')
    def limits():
        resource.setrlimit(resource.RLIMIT_CPU,(seconds,seconds+1))
        resource.setrlimit(resource.RLIMIT_FSIZE,(32*1024*1024,32*1024*1024))
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    env={'HOME':str(root),'TMPDIR':str(root),'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','CLANG_MODULE_CACHE_PATH':str(root/'module-cache')}
    start=utc()
    a=time.monotonic()
    before=cpu()
    stdout=outdir/(label+'.out')
    stderr=outdir/(label+'.err')
    try:
        with stdout.open('wb') as out,stderr.open('wb') as err:
            p=subprocess.run(args,cwd=root,env=env,stdin=stdin if stdin else subprocess.DEVNULL,stdout=out,stderr=err,timeout=seconds*20+45,preexec_fn=limits)
        code=p.returncode
    except subprocess.TimeoutExpired:
        code='timeout'
    child=cpu()-before
    remaining-=child
    row=dict(start=start,label=label,args=[str(x) for x in args],exit=code,elapsed_s=round(time.monotonic()-a,4),cpu_s=round(child,4),limit_s=seconds,stdout=digest(stdout),stderr=digest(stderr))
    log('meter.jsonl',row)
    print(label,code,'%.3f CPU %.3f elapsed'%(child,row['elapsed_s']),flush=True)
    if code: print(stderr.read_text()[:1500])
    return code==0
def make_paper(paper,entries,wanted):
    out=HERE/'runs'/paper
    out.mkdir(parents=True,exist_ok=True)
    p=BASE/paper/'evidence'
    for source,spec in sorted(entries.items(),key=lambda x:(x[0].endswith('.py'),x[0])):
        if not spec['runs']: continue
        if wanted and source not in wanted: continue
        label=paper+'_'+source
        with tempfile.TemporaryDirectory(prefix='math-check-') as tmp:
            root=Path(tmp)
            (root/'evidence').mkdir()
            for f in [source,*spec['needs']]:
                assert (p/f).name==f
                target=root/'evidence'/f
                shutil.copyfile(p/f,target)
                assert digest(target)==manifest[paper+'/evidence/'+f]
            if paper=='paper-19' and source in ['residual.cpp','count_cells.py']:
                shutil.copyfile(out/'paper-19_cover.cpp_1.out',root/'summary.log')
                if source=='residual.cpp':
                    shutil.copyfile(out/'paper-19_cover.cpp_rest.dat',root/'rest.dat')
            if paper=='paper-06' and source=='check.py':
                for key in ['verify','crosscheck','small']:
                    shutil.copyfile(out/('paper-06_'+key+'.cpp_1.out'),root/(key+'.csv'))
            if source.endswith('.cpp'):
                compile=['/usr/bin/c++','-std=c++17','-O3','evidence/'+source,'-o','check']
                if not run(compile,root,out,label+'_build',30): continue
                cmd=['./check']
            elif source.endswith('.py'):
                cmd=[sys.executable,'-BS' if spec['needs'] else '-IBS','evidence/'+source]
            else: raise ValueError(source)
            for k,runargs in enumerate(spec['runs']):
                assert all(type(x) in (str,int) for x in runargs)
                if paper=='paper-17' and source=='finite.cpp' and runargs==['AUDIT_BUILD']:
                    audit=compile[:3]+['-DAUDIT']+compile[3:-1]+['audit']
                    if not run(audit,root,out,label+'_audit_build',30): break
                    if not run(['./audit'],root,out,label+'_'+str(k+1),spec['cpu']): break
                elif paper=='paper-09' and source=='audit.py':
                    with (out/'paper-09_check.cpp_2.out').open('rb') as fin:
                        if not run(cmd+[str(x) for x in runargs],root,out,label+'_'+str(k+1),spec['cpu'],fin): break
                elif not run(cmd+[str(x) for x in runargs],root,out,label+'_'+str(k+1),spec['cpu']): break
            for name in spec.get('outputs',[]):
                assert (root/name).is_file()
                shutil.copyfile(root/name,out/(label+'_'+Path(name).name))
def spent():
    meter=HERE/'meter.jsonl'
    return sum(json.loads(row)['cpu_s'] for row in meter.read_text().splitlines()) if meter.exists() else 0.
if __name__=='__main__':
    manifest=verify()
    ledger=[json.loads(row) for row in (HERE/'safety.jsonl').read_text().splitlines()]
    selected=[x for x in sys.argv[1:] if not x.startswith('--')]
    wanted=[v for x in sys.argv[1:] if x.startswith('--only=') for v in x[7:].split(',')]
    remaining=2100-spent()
    for spec in ledger:
        paper=spec['paper']
        if selected and paper not in selected: continue
        assert all(h==manifest[paper+'/evidence/'+n] for n,h in spec['hashes'].items())
        assert {k for k in spec['hashes'] if k.endswith(('.py','.cpp','.hpp'))}==set(spec['entries'])
        make_paper(paper,spec['entries'],wanted)
    print('Cumulative metered child CPU',round(spent(),3))
