"""Read back the catalogue, matching generation log, and complete search."""
import hashlib,json,re,struct,sys
from pathlib import Path
catalogue=Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd()
def demand(test,label):
    if not test:raise ValueError(label)
def read(name):
    lines=Path(name).read_text().splitlines()
    receipt=json.loads(lines[-1])
    demand(receipt['exit']==0 and receipt['log']==name,'bad receipt '+name)
    return lines[:-1],receipt
def values(line):
    return {k:int(v) for k,v in re.findall(r'([A-Za-z]+)=(\d+)',line) if k!='cpu'}
files=['gen-build.log','gen.log','fast-build.log','fast-controls.log','full113.log','projection-build.log','projection.log','fast-stress-build.log','fast-stress.log','check-build.log','controls.log','stress-build.log','stress.log','high.log','size58.log','fast-pilot.log','inspect-build.log','inspect.log']
receipts={name:read(name) for name in files}
ledger=[json.loads(row) for row in Path('cost.jsonl').read_text().splitlines()]
for n,(_,r) in receipts.items():demand(r in ledger,'receipt mismatch '+n)
generated=receipts['gen.log'][0]
flight=receipts['full113.log'][0]
sizes=list(range(64,56,-1))
demand([int(row.split()[2]) for row in flight if row.startswith('Completed size')]==sizes,'missing sizes')
demand(flight[-1]=='No realization in the specified catalogue interval.','no affirmative termination')
sums={}
checks={fn:sha for sha,fn in (row.split() for row in Path('catalogue.sha256').read_text().splitlines())}
for a in sizes:
    generation=[x for x in generated if x.startswith(f'Q7 size={a} representatives=')]
    demand(len(generation)==1,'bad representative line')
    filename=f'q7-{a}.bin'
    data=(catalogue/filename).read_bytes()
    demand(hashlib.sha256(data).hexdigest()==checks[filename],'catalogue modified')
    count=struct.unpack_from('=Q',data)[0]
    demand(count==values(generation[0])['representatives'] and len(data)==8+16*count,'file size mismatch')
    terminal=f'Completed size {a} [0,{count}) of {count}'
    demand(terminal in flight,'truncated interval')
    stats=values(flight[flight.index(terminal)-1])
    demand(stats.pop('index')==count and stats.pop('a')==a,'search interval mismatch')
    for k,v in stats.items():sums[k]=sums.get(k,0)+v
    print(a,count,stats)
print('Total masks',sum(values(x)['representatives'] for x in generated if 'representatives=' in x))
print('Total stages',sums)
print('Proof runs, CPU seconds',sum(receipts[x][1]['cpu'] for x in ['gen.log','full113.log']))
print('All 113 work in the calculation ledger, CPU seconds',round(sum(receipts[x][1]['cpu'] for x in files),5))
print('All ledger entries so far, CPU seconds',round(sum(x['cpu'] for x in ledger),5))
print('Verified input digests, cardinalities, contiguous complete intervals, receipts and terminal result.')
