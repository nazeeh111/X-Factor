"""Materialize the independently checked sources using the earlier review."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
def require(condition,label):
    if not condition:raise ValueError(label)
def sha(file):
    h=hashlib.sha256()
    with file.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def manifest(path):
    entries={}
    for row in path.read_text().splitlines():
        digest,name=row.split()
        require(name not in entries and re.fullmatch('[a-f0-9]{64}',digest),'bad manifest')
        require(not Path(name).is_absolute() and '..' not in Path(name).parts,'invalid path')
        entries[name]=digest
    require(entries,'empty manifest')
    return entries
def check(base,records):
    for name,digest in records.items():
        require(sha(base/name)==digest,'digest mismatch '+str(base/name))
def verify_prior(frontiers,previous):
    info=json.loads((HERE/'index.json').read_text())
    proof=previous/'proof.sha256'
    require(sha(proof)==info['prior221'],'prior review manifest changed')
    check(previous,manifest(proof))
    check(frontiers,manifest(previous/'previous.sha256'))
    print('Earlier review and its dependencies verified.',flush=True)
    return info
def transform(work,entry):
    prior=work/entry['before']
    target=work/entry['after']
    require(not target.exists() and sha(prior)==entry['source'],'invalid patch source')
    data=prior.read_text().splitlines(True)
    patch=(HERE/'patches'/entry['patch']).read_text().splitlines(True)
    require(patch[:2]==['--- '+entry['before']+'\n','+++ '+entry['after']+'\n'],'invalid patch targets')
    i=0
    new=[]
    for line in patch[2:]:
        if line.startswith('@@'):
            found=re.match(r'@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@',line)
            require(found,'invalid patch header')
            at=int(found[1])-1
            require(i<=at<=len(data),'nonmonotone patch')
            new.extend(data[i:at])
            require(len(new)==int(found[2])-1,'invalid insertion offset')
            i=at
        elif line.startswith('+'):new.append(line[1:])
        else:
            require(line.startswith((' ','-')) and i<len(data) and data[i]==line[1:],'patch discrepancy')
            if line.startswith(' '):new.append(data[i])
            i+=1
    target.write_text(''.join(new+data[i:]))
    require(sha(target)==entry['result'],'derived source discrepancy '+entry['after'])
def assemble(frontiers,previous,work):
    info=verify_prior(frontiers,previous)
    require(not work.exists(),'use a fresh work directory')
    subprocess.run([sys.executable,'-B','-S',str(previous/'replay.py'),'--mode','stage',
                    '--frontiers',str(frontiers),'--work',str(work)],check=True)
    check(HERE/'code',info['sources'])
    for name in info['sources']:
        target=work/name
        require(not target.exists(),'collision '+name)
        shutil.copyfile(HERE/'code'/name,target)
    for entry in info['changes']:transform(work,entry)
    print(f"Added {len(info['sources'])} files and reconstructed {len(info['changes'])} sources.",flush=True)
