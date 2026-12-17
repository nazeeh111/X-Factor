"""Reproduce a paused native investigation, then apply the later correction."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

def prepare(source, root, engine):
    common, desk=root/'common',root/'packet'
    common.mkdir(parents=True,exist_ok=False)
    desk.mkdir()
    for name in ('BRIEF.md','GOAL.txt','config.json','check.py','current.json','previous.json','previous_search.py','survey.json'):
        shutil.copyfile(source/name,desk/name)
        if name in ('config.json','check.py','current.json'):
            shutil.copyfile(source/name,common/name)
    preliminary=(source/'previous.json').read_bytes()
    (common/'current.json').write_bytes(preliminary)
    native=desk/'native'
    def call(*args,response=None):
        result=subprocess.run([sys.executable,'-B',str(engine),*map(str,args)],check=True,text=True,
            capture_output=True,cwd=common,input=json.dumps(response) if response is not None else None,
            env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
        return json.loads(result.stdout)
    call('start','--goal-file',desk/'GOAL.txt','--config',common/'config.json','--run',native,'--steps',12,'--learning','off')
    sample=json.loads((source/'survey.json').read_text())
    for j,hist in enumerate(sample['witnesses']):
        packet=call('next',native)
        checked=call('submit',native,'-',response=dict(request_id=packet['request_id'],
            strategy='Enumerate a bounded central survey and recheck its attained endpoints.',
            claim=f"The preliminary survey attained response {sample['attained'][j]}.",
            certificate={'witnesses':[hist]},sources=[],next_action='Determine the full identified response set and multiplicities.'))
        if checked['status']!='partial':raise ValueError(checked)
    (common/'current.json').write_bytes((source/'current.json').read_bytes())
    for file in common.iterdir():file.chmod(0o444)
    common.chmod(0o555)
    digests=''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(desk).as_posix()}\n'
                    for p in sorted(desk.rglob('*')) if p.is_file())
    (desk/'SHA256SUMS').write_text(digests)
    return hashlib.sha256(digests.encode()).hexdigest()

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path);ap.add_argument('destination',type=Path);ap.add_argument('xfactor',type=Path)
    args=ap.parse_args()
    print(prepare(args.source.resolve(),args.destination.resolve(),args.xfactor.resolve()))
