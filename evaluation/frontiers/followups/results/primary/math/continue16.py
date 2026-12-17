"""Continue a time-limited coarse sweep only at unfinished whole gaps.
Allowed only after the original driver exits. Source and arguments are
identical in meaning: argv[1] and argv[2] select equal first and last gaps.
"""
import json, shutil, tempfile, sys
from pathlib import Path
import replay
paper='paper-16'
src='search.cpp'
manifest=replay.verify()
here=replay.HERE
out=here/'runs'/paper
source=replay.BASE/paper/'evidence'/src
key=paper+'/evidence/'+src
safety=[json.loads(r) for r in (here/'safety.jsonl').read_text().splitlines()]
decision=next(r for r in safety if r['paper']==paper)
assert decision['hashes'][src]==manifest[key]==replay.digest(source)
meter=[json.loads(r) for r in (here/'meter.jsonl').read_text().splitlines()]
first=next(r for r in meter if r['label']=='paper-16_search.cpp_1')
assert first['exit'] in [0,'timeout',-24,-9]
initial=out/'paper-16_search.cpp_1.out'
assert first['stdout']==replay.digest(initial)
rows=initial.read_text().splitlines()
def complete(r):
    cells=r.split()
    return len(cells)==8 and 2<=int(cells[0])<=6 and all(t.isdigit() for t in cells[:7]) and cells[7].endswith(')')
if rows and not complete(rows[-1]):rows.pop()
assert all(complete(r) and int(r.split()[0])==k for k,r in enumerate(rows,2))
if first['exit']==0:assert len(rows)==5
replay.remaining=2100-replay.spent()
with tempfile.TemporaryDirectory(prefix='math-check-16-') as tmp:
    root=Path(tmp)
    (root/'evidence').mkdir()
    dest=root/'evidence'/src
    shutil.copyfile(source,dest)
    assert replay.digest(dest)==manifest[key]
    built=False
    for d in range(2+len(rows),7):
        label='paper-16_continuation_'+str(d)
        previous=next((r for r in meter if r['label']==label and r['exit']==0),None)
        if previous:
            assert previous['stdout']==replay.digest(out/(label+'.out'))
        else:
            if len(sys.argv)>1 and d>int(sys.argv[1]):break
            replay.log('continuation-safety.jsonl',dict(utc=replay.utc(),paper=paper,source=src,sha256=manifest[key],args=[d,d],decision='Safe. The fully reviewed integer scan is unchanged. These fixed arguments restrict the original range to one unfinished gap. Only streams are used.'))
            if not built:
                assert replay.run(['/usr/bin/c++','-std=c++17','-O3','evidence/search.cpp','-o','coarse'],root,out,'paper-16_continuation_build_'+str(d),30)
                built=True
            if not replay.run(['./coarse',str(d),str(d)],root,out,label,480):raise SystemExit('Incomplete gap '+str(d))
        result=(out/(label+'.out')).read_text().splitlines()
        assert len(result)==1 and complete(result[0]) and int(result[0].split()[0])==d
        rows.extend(result)
if len(rows)==5:
    (out/'coarse-complete.out').write_text('\n'.join(rows)+'\n')
    print('Coarse sweep complete in all requested gaps')
else:print('Coarse sweep complete only through gap',1+len(rows))
