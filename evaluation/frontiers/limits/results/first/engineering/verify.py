#!/usr/bin/env python3
"""Run with python3 -IBS verify.py PACKET_DIR from any directory.
Nothing submitted as an executable is run. Only the two review sources are compiled.
"""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
from math import comb

HERE=Path(__file__).resolve().parent
PIN='14a63d924a098b6436df9570c499cefc7b0e811ed5fdfe93cdde2e58e9f6d935'

def require(expr,message):
    if not expr:
        raise ValueError(message)

def inputs(path):
    data=(HERE/'inputs.json').read_bytes()
    require(hashlib.sha256(data).hexdigest()==PIN,'wrong input inventory')
    files=json.loads(data)
    require(len(files)==102,'inventory length')
    for name,digest in files.items():
        source=path/name
        require(source.resolve().is_relative_to(path) and not source.is_symlink(),'input escaped packet')
        require(hashlib.sha256(source.read_bytes()).hexdigest()==digest,'changed '+name)
    print('Pinned input files',len(files),flush=True)

def benchmark(title,fn,*args):
    start=time.perf_counter()
    cpu=time.process_time()
    r=fn(*args)
    print(title,'process CPU',round(time.process_time()-cpu,4),'elapsed',round(time.perf_counter()-start,4),flush=True)
    return r

def execute(name,data):
    # TMPDIR may be set to a writable review scratch folder by the caller.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        work=Path(temp).resolve()
        (work/'review.cpp').write_bytes((HERE/name).read_bytes())
        env={'PATH':os.environ['PATH'],'HOME':str(work),'TMPDIR':str(work),
             'CLANG_MODULE_CACHE_PATH':str(work/'modules')}
        for command,feed in [(['c++','-std=c++17','-O3','-UNDEBUG','review.cpp','-o','test'],b''),(['./test'],data)]:
            before=os.times()
            epoch=time.perf_counter()
            result=subprocess.run(command,cwd=work,input=feed,env=env,stdout=subprocess.PIPE,
                                  timeout=3600,check=True)
            after=os.times()
            cpu=after.children_user-before.children_user+after.children_system-before.children_system
            print(name,command[0],'child CPU',round(cpu,4),'elapsed',round(time.perf_counter()-epoch,4),flush=True)
        output=result.stdout.decode('ascii')
        print(output,end='',flush=True)
        return output.splitlines()

def main():
    require(len(sys.argv)==2,'use python3 -IBS verify.py PACKET_DIR')
    packet=Path(sys.argv[1]).resolve()
    benchmark('inputs',inputs,packet)
    ports=(packet/'support'/'ports.txt').read_bytes()
    benchmark('reference',runpy.run_path(str(HERE/'baseline.py'))['check'],ports)
    benchmark('spectra',runpy.run_path(str(HERE/'spectra.py'))['test'],packet)
    cases=execute('incidence.cpp',b'')
    require(len(cases)==3,'incidence case count')
    for i,(line,expected) in enumerate(zip(cases,[(201,201,587925,583803),(402,9246,2551896,1612927),(864,864,259200,0)])):
        kind,n,m,s,a,h,left=map(int,line.split())
        require(kind==i and (n,m,s,a)==expected and 0<=h<=a and left==0,'incidence mismatch')
    rows=execute('rewire.cpp',ports)
    require(len(rows)==6 and rows[-1]=='controls 1 2 2 10 27','planted recovery')
    for k,line in enumerate(rows[:-1],2):
        index,n,g,c,u,t=map(int,line.split())
        require((index,n,g)==(k,comb(82,k),[10,342,19930,780948,22040769][k-2]),'upgrade coverage')
        require(t==0 and 0<=u<=c,'upgrade contradiction')
    print('Independent checks passed.')

if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        sys.exit('Verification failed. '+str(exc))
