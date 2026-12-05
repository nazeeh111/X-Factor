"""Regrade raw deadline snapshots; invalid candidates never enter the ranking."""
import argparse
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import subprocess
import sys

def main():
    p=argparse.ArgumentParser()
    p.add_argument('case', choices=['packing','word']);p.add_argument('directory',type=Path)
    a=p.parse_args();base=Path(__file__).resolve().parent
    for folder in sorted(a.directory.glob('audit-*')):
        receipt=json.loads((folder/'receipt.json').read_text()); scores=[]
        for shot in receipt['shots']:
            path=folder/shot['file']
            if hashlib.sha256(path.read_bytes()).hexdigest()!=path.stem:raise ValueError('Changed receipt')
            result=json.loads(subprocess.check_output([sys.executable,str(base/'grade.py'),a.case,str(path)]))
            if result['valid']:scores.append((Fraction(result['exact']),shot['seconds'],path.name))
        score,elapsed,name=min(scores) if scores else (None,None,None)
        events=[json.loads(x) for x in (folder/'events.jsonl').read_text().splitlines() if x]
        usage=next((e.get('usage') for e in reversed(events) if e['type']=='turn.completed'),None)
        print(json.dumps(dict(arm=folder.name[6:],case=a.case,best=str(score) if score is not None else None,
            first_best=elapsed,best_file=name,valid_snapshots=len(scores),elapsed=receipt['elapsed'],timeout=receipt['timeout'],exit=receipt['exit'],usage=usage)))
if __name__=='__main__':main()
