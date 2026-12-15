"""Check the attempt ledger and the hashes of its redistributed receipts."""
from datetime import datetime,timedelta
from decimal import Decimal
from pathlib import Path
import hashlib
import json
import re
from stage import HERE,check,manifest,require

def inspect():
    rows=[]
    names=set()
    files=set()
    end=None
    for line in (HERE/'attempts.jsonl').read_text().splitlines():
        entry=json.loads(line,parse_float=Decimal)
        name=entry['log']
        require(name not in names and name==Path(name).name and name.endswith('.log'),'bad log name')
        names.add(name)
        require(entry['cpu']>=0 and entry['wall']>=0 and entry['rss']>0,'resource field')
        require(re.fullmatch('[0-9a-f]{64}',entry['digest']),'bad digest')
        start=datetime.fromisoformat(entry['start'])
        # Wall clocks include opening the ledger before recording the start.
        require(end is None or end<=start+timedelta(seconds=1),'overlapping receipts')
        end=start+timedelta(seconds=float(entry['wall']))
        if entry.pop('archived'):
            files.add(name)
            data=(HERE/'logs'/name).read_bytes()
            require(hashlib.sha256(data).hexdigest()==entry.pop('digest'),'log hash mismatch '+name)
            require(json.loads(data.decode().splitlines()[-1],parse_float=Decimal)==entry,'receipt mismatch '+name)
            require(entry['exit']==0,'failed execution counted as evidence')
        rows.append(entry)
    require(files=={p.name for p in (HERE/'logs').glob('*.log')},'unaccounted proof log')
    print(len(rows),'receipts,',len(files),'redistributed logs')
    for status in sorted(set(r['exit'] for r in rows)):
        group=[r for r in rows if r['exit']==status]
        print('Exit',status,'receipts',len(group),'CPU seconds',sum(r['cpu'] for r in group))
    print('Total measured CPU seconds',sum(r['cpu'] for r in rows))
    print('Summed elapsed job seconds',sum(r['wall'] for r in rows))
    print('Maximum recorded resident set in bytes',max(r['rss'] for r in rows))
if __name__=='__main__':
    check(HERE,manifest(HERE/'proof.sha256'))
    inspect()
