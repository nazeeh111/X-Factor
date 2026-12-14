"""Run the original blind programs unchanged from isolated temporary trial roots."""
from pathlib import Path
import json, shutil, sys, tempfile, subprocess, resource, time
from hashlib import sha256
from assess import assert_hashes, HERE, CASES, compact, get, tasks


def cumulative():
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime+usage.ru_stime


def trial(case,variant,expected):
    source=HERE/f'independent_{case}.py'
    with tempfile.TemporaryDirectory(dir=HERE,prefix='temporary-replay-') as root:
        d=Path(root)
        (d/'evidence').mkdir()
        for src,dest in [(source,'evidence/solve.py'),
                         (CASES/case/'question.txt','question.txt'),
                         (CASES/case/(variant+'.json'),'input.json')]:
            shutil.copyfile(src,d/dest)
        start=time.perf_counter()
        cpu0=cumulative()
        proc=subprocess.run([sys.executable,'evidence/solve.py'],cwd=d,check=True,
                            stdin=subprocess.DEVNULL,capture_output=True,
                            env={'PYTHONDONTWRITEBYTECODE':'1','LC_ALL':'C'})
        cpu=cumulative()-cpu0
        wall=time.perf_counter()-start
        assert proc.stderr==b'' and json.loads(proc.stdout)==expected
        assert source.read_bytes()==(d/'evidence/solve.py').read_bytes()
        assert set(str(p.relative_to(d)) for p in d.rglob('*') if p.is_file())=={
            'evidence/solve.py','question.txt','input.json'}
        res=tasks.grade(case,variant,proc.stdout)
        assert res['points']==100 and all(res['checks'].values()) and res['valid']
        assert cpu<30 and len(proc.stdout)<=32768
        return dict(cpu=cpu,wall=wall,bytes=len(proc.stdout),points=res['points'],
                    stdout_sha256=sha256(proc.stdout).hexdigest(),
                    file_sha256=sha256(source.read_bytes()).hexdigest())


if __name__=='__main__':
    assert_hashes()
    pred=get(HERE/'predictions.json')
    results={}
    for c,instances in pred.items():
        for v,answer in instances.items():
            t=trial(c,v,answer)
            print(c,v,t['points'],t['cpu'],t['wall'],t['bytes'],flush=True)
            results[c+'/'+v]=t
    assert len(set(t['file_sha256'] for t in results.values()))==3
    (HERE/'isolated.json').write_text(json.dumps(results,indent=2)+'\n')
