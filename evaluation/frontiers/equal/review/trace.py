"""Recover the labelled inputs of the strong attachment test, preserving counters."""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
from stage import HERE,check,manifest,require,sha
from replay import command,plan,SOURCES

def count(job):
    p=HERE/'logs'/(job['name']+'.log')
    rows=p.read_text().splitlines()
    require(json.loads(rows[-1])['exit']==0,'failed job')
    token='evals' if job['solver']=='flow' else 'direct'
    v=re.search(r' '+token+r'=(\d+) ',rows[-2])
    require(v,'missing refined count')
    return int(v[1])

def prepare(work,root,solver):
    name=SOURCES[solver]
    path=work/name
    info=json.loads((HERE/'index.json').read_text())
    digests=dict(info['sources'])
    digests.update({c['after']:c['result'] for c in info['changes']})
    require(sha(path)==digests[name],'changed search program')
    text=path.read_text()
    if solver=='flow':
        place='                stats.evals++;'
        line='                cout<<"capture "<<Word(A)<<" "<<Word(A>>64)<<" "<<Word(B)<<" "<<Word(B>>64)<<" "<<top<<endl;'
    else:
        place='    auto full=projected::Fast(s).run();'
        line='    cout<<"capture "<<Word(a)<<" "<<Word(a>>64)<<" "<<Word(b)<<" "<<Word(b>>64)<<" "<<cap<<endl;'
    require(text.count(place)==1,'unexpected attachment code')
    (root/name).write_text(text.replace(place,line+'\n'+place))
    program=root/solver
    subprocess.run([os.environ.get('CXX','c++'),'-O3','-std=c++17','-I.','-Imore',str(root/name),'-o',str(program)],cwd=work,check=True)
    return program

def capture(work):
    output=work/'trace'
    output.mkdir()
    programs={}
    rows=[]
    for job in plan():
        n=count(job)
        if not n:continue
        solver=job['solver']
        if solver not in programs:programs[solver]=prepare(work,output,solver)
        cmd=command(job)
        cmd[0]=str(programs[solver])
        if solver=='flow':cmd[-1]='attachment-'+cmd[-1]
        name=job['name']
        log=output/(name+'.log')
        with log.open('x') as stream:
            subprocess.run(cmd,cwd=work,check=True,stdout=stream)
        lines=log.read_text().splitlines()
        original=(HERE/'logs'/(name+'.log')).read_text().splitlines()[:-1]
        def terminal(data):
            return [re.sub(r' cpu=\S+','',line) for line in data[-2:]]
        require(terminal(lines)==terminal(original),'changed completion '+name)
        found=0
        for line in lines:
            if not line.startswith('capture '):continue
            a,b,c,d,cap=map(int,line.split()[1:])
            require(all(0<=z<1<<64 for z in (a,b,c,d)),'invalid words')
            rows.append(f'{name} {a+(b<<64):032x} {c+(d<<64):032x} {cap}\n')
            found+=1
        require(found==n,'changed refined count '+name)
        print('Recovered',n,'from',name,flush=True)
    evidence=output/'placements.txt'
    evidence.write_text(''.join(rows))
    old=HERE/'placements.txt'
    if old.exists():require(old.read_bytes()==evidence.read_bytes(),'placement mismatch')
    print('Attachment records',len(rows),'SHA-256',sha(evidence),flush=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',required=True,type=Path)
    a=p.parse_args()
    check(HERE,manifest(HERE/'proof.sha256'))
    capture(a.work.resolve())
if __name__=='__main__':main()
