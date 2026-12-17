"""Run only individually inspected, digest-checked inputs in fresh local trees."""
from pathlib import Path
from tempfile import TemporaryDirectory
import resource, time, sys, subprocess, hashlib, json, shutil
ROOT=Path(__file__).resolve().parent
SRC=ROOT.parent/'long-review'/'P1'
DIGESTS=json.loads(SRC.with_name('P1-evidence.json').read_text())
def check(name):
    f=(SRC/name).resolve()
    assert SRC in f.parents and name.split('/')[0].startswith(('paper-', 'support'))
    assert hashlib.sha256(f.read_bytes()).hexdigest()==DIGESTS[name],name
    return f
def cap():
    resource.setrlimit(resource.RLIMIT_CPU,(90,92))
    resource.setrlimit(resource.RLIMIT_FSIZE,(12000000,12000000))
def run(folder,args,*,bounded=False):
    start=time.perf_counter()
    r=subprocess.run(args,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=1800,preexec_fn=cap,text=True)
    print(' '.join(args),f'  exit {r.returncode} after {time.perf_counter()-start:.3f}s',flush=True)
    print(r.stdout if len(r.stdout)<=12000 else r.stdout[:5000]+"\n...\n"+r.stdout[-5000:],flush=True)
    if bounded:
        # This particular probe certifies region 1, then reaches a declared
        # limit. A compiler error, crash or earlier stop is not a pass.
        lines = r.stdout.splitlines()
        if not (r.returncode == 3 and any(s.startswith("region 1 nodes ") for s in lines)
                and any(s.startswith("limit 200000 ") for s in lines)):
            raise ArithmeticError("Expected the completed upper subregion and the recorded cutoff")
    else:
        r.check_returncode()
    return r.stdout


def one(n):
    label='paper-'+n
    print(label,flush=True)
    with TemporaryDirectory(prefix='check-'+n+'-',dir=ROOT,ignore_cleanup_errors=True) as temp:
        p=Path(temp)
        base='support/frontiers/physics/'
        for name in [base+'certify.py',base+'intervals.py',base+'review/rounding_proof.py']+[label+'/evidence/'+s for s in sources[n]]:
            dst=p/name.removeprefix(label+'/')
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(check(name),dst)
        for s in sources[n]:
            if s.endswith('.py'):
                run(p,['python3','-B','-S','evidence/'+s])
        for index,(src,opts,params) in enumerate(programs.get(n,[])):
            binfile=p/(src+str(index)+'.bin')
            run(p,['c++','-O3','-std=c++17','-fno-fast-math','-ffp-contract=off',*opts,'evidence/'+src+'.cpp','-o',binfile.name])
            log = run(p,['./'+binfile.name,*params],bounded=n=='08' and params==['200000'])
            if n == '08' and params == ['30000000']:
                for region in (1, 0):
                    if not any(s.startswith(f"region {region} nodes ") for s in log.splitlines()):
                        raise ArithmeticError(f"Missing completion of region {region}")
sources={'01':'affine.hpp cover.cpp reversal.py sharp.py'.split(),'02':'scalars.py witness.py'.split(),'03':'bounds.hpp prove.cpp witness.py'.split()}
programs={'01':[('cover',['-DPART=0'],[]),('cover',[],[])],'03':[('prove',[],[])]}
sources.update({'04':['cover.cpp','witness.py'],'05':['witness.py'],'06':['witness.py','refined.py'],'07':['witness.py'],'09':['affine.hpp','cover.cpp','reversal.py'],'11':['witness.py']})
programs.update({'04':[('cover',['-O1'],[])],'09':[('cover',[],[])]})
sources.update({'08':'box.hpp cover.cpp scalars.py witness.py'.split(),'10':'core.hpp plane.hpp scalars.py verify.cpp witness.py'.split()})
programs.update({'08':[('cover',[],['200000']),('cover',[],['30000000'])],'10':[('verify',['-O1'],[])]})
sources.update({'12':['lower.py','witness.py'],'14':['scalars.py','witness.py'],'16':['uniform.cpp','witness.py']})
programs.update({'16':[('uniform',[],[])]})
sources['13']=['cover.cpp','refined.py','witness.py']
programs['13']=[('cover',['-O2'],[])]
sources['15']=['witness.py','upper.cpp','lower.cpp']
programs['15']=[('upper',[],[]),('lower',[],[])]
