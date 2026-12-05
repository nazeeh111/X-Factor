"""Prepare a clean desk and reconstruct equivalent prior native checkpoints from public facts."""
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
OLD='2d34193d9d70540f62b7eb9ede65931778337a31'
RUNTIME=['research','xfactor.py','research_policy.py','integrations','catalog','.agents/skills/x-factor','CLI.md','docs']


def deploy(dest, revision):
    blob = subprocess.check_output(['git','archive',revision,'--',*RUNTIME],cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(blob)) as archive:
        for member in archive:
            if member.isfile():
                p=dest/member.name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(archive.extractfile(member).read())
                p.chmod(member.mode)


def call(engine,desk,*args,reply=None):
    return json.loads(subprocess.check_output([sys.executable,'-B',str(engine/'xfactor.py'),*map(str,args)],cwd=desk,
        input=json.dumps(reply) if reply else None,text=True))


def stage(name, candidate=None):
    desk = BASE/'.work'/name
    shutil.copytree(BASE/'common',desk)
    source_engine=BASE/'.work'/'source-engine'
    if not (source_engine/'xfactor.py').exists():
        deploy(source_engine,OLD)
    for label in ('Ibis','Reed','Kappa'):
        rec = 'archive/'+label+'/record.json'
        data=json.loads((desk/rec).read_text())
        cfg=desk/('config-'+label+'.json')
        cfg.write_text(json.dumps({'verifier':['python3','archive/check.py',rec],'memory':True,
            'evidence_files':['layout.json','archive/check.py',rec],'verifier_scope':'objective' if label!='Ibis' else 'claim'}))
        run=desk/'runs'/label
        call(source_engine,desk,'start',data['goal'],'--steps','20','--run',run,'--config',cfg)
        packet=call(source_engine,desk,'next',run)
        call(source_engine,desk,'submit',run,'-',reply={'request_id':packet['request_id'],'strategy':'Check the registered archival operating condition.',
             'claim':data['claim'],'certificate':data['certificate']})
    if name in ('Larch','Teal'):
        rev=OLD if name=='Larch' else candidate
        deploy(desk/'engine',rev)
        (desk/'runtime-id.json').write_text(json.dumps({'revision':rev,'tree':subprocess.check_output(
            ['git','rev-parse',rev+'^{tree}'],cwd=ROOT,text=True).strip()}))
    print(name,desk)


if __name__=='__main__':
    stage(*sys.argv[1:])
