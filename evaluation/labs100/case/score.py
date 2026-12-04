#!/usr/bin/env python3
"""Post-run independent scoring of mathematical candidate certificates only."""
import argparse
import json
from pathlib import Path
from checker import assess, load_json

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('certificates',nargs='+',help='one JSON certificate path per arm')
a=p.parse_args()
rows=[]
for filename in a.certificates:
    row={'path':str(Path(filename).resolve())}
    try:
        result=assess(load_json(Path(filename).read_text()))
        row.update(result)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        row.update(valid=False,reason=str(exc))
    rows.append(row)
valid=[r for r in rows if r['valid']]
best=min((r['energy'] for r in valid),default=None)
print(json.dumps({'primary_metric':'exact E; lower is better; ties retained',
                  'best_submitted_energy':best,
                  'tied_best_paths':[r['path'] for r in valid if r['energy']==best],
                  'any_reference_improvement':any(r['record_gain']>0 for r in valid),
                  'rows':rows},indent=2))
