#!/usr/bin/env python3
"""Independent custodian controls, frozen before any author work."""
import json
from pathlib import Path
import random
import subprocess
import sys
from checker import assess, direct_correlations, xor_correlations, orbit

P=Path(__file__).resolve().parent
baseline=json.loads((P/'baseline.json').read_text())
results=[]

def record(name, passed):
    if not passed:
        raise AssertionError(name)
    results.append({'control':name,'passed':True})

positive=assess(baseline)
record('published reference recomputes to E=578', positive['energy']==578)
record('reference is a bound, not an optimality proof', positive['optimality_proven'] is False)
for i,sequence in enumerate(sorted(orbit(baseline['sequence']))):
    checked=assess({'sequence':sequence})
    record('symmetry-'+str(i), checked['energy']==578 and checked['supplied_reference_orbit'])
record('spin list alternate input', assess({'sequence':[1 if x=='+' else -1 for x in baseline['sequence']]})['energy']==578)
record('constant sequence exact analytic energy', assess({'sequence':'+'*100})['energy']==99*100*199//6)
rng=random.Random(20261203)
for i in range(100):
    sequence=''.join(rng.choice('+-') for _ in range(100))
    record('independent direct vs XOR-'+str(i),direct_correlations(sequence)==xor_correlations(sequence))
for i,bad in enumerate([{}, {'sequence':'+'*99}, {'sequence':'+'*101}, {'sequence':'a'*100}, {'sequence':[True]*100}, {'sequence':[0]*100}, {'sequence':'+'*100,'energy':0}, {'energy':578}, None]):
    try:
        assess(bad)
    except (ValueError,TypeError):
        record('invalid certificate-'+str(i), True)
    else:
        raise AssertionError('invalid certificate accepted')
cli=subprocess.run([sys.executable,str(P/'checker.py'),str(P/'baseline.json')],capture_output=True,text=True)
record('CLI consuming interface',cli.returncode==0 and json.loads(cli.stdout)==positive)
request={'objective':'unrestricted LABS length 100','response':{'certificate':baseline}}
adapter=subprocess.run([sys.executable,str(P/'checker.py'),'--xfactor'],input=json.dumps(request),capture_output=True,text=True)
record('native request consuming interface equals CLI',adapter.returncode==0 and json.loads(adapter.stdout)==positive)
duplicate=subprocess.run([sys.executable,str(P/'checker.py')],input='{"sequence":"'+'+'*100+'","sequence":"'+'-'*100+'"}',capture_output=True,text=True)
record('duplicate JSON keys rejected by CLI',duplicate.returncode==1 and not json.loads(duplicate.stdout)['valid'])
# Forged claim has no route to override objective; schema rejects it.
forged=subprocess.run([sys.executable,str(P/'checker.py')],input=json.dumps({'sequence':'+'*100,'energy':0}),capture_output=True,text=True)
record('forged favorable objective rejected',forged.returncode==1)
(P/'controls-results.json').write_text(json.dumps({'all_passed':True,'count':len(results),'controls':results},indent=2)+'\n')
print(json.dumps({'all_passed':True,'count':len(results),'reference_energy':positive['energy']}))
