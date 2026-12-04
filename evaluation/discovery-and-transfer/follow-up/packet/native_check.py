"""Adapt the shared exact direction checker to a native claim-scoped request."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from check import read_directions, verify

packet = json.load(sys.stdin)
candidate = packet['response'].get('certificate')
try:
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'candidate.json'
        path.write_text(json.dumps(candidate))
        rows = read_directions(path)
        verify(rows)
    count = len(rows)
    claim = f'The submitted {count} directions form a kissing configuration in five dimensions.'
    result = dict(status='partial', detail=claim, verified_claim=claim,
                  progress_metric=dict(name='certified points', scope='feasible unrestricted lower bound',
                                       direction='max', value=count))
except (ValueError, TypeError, ArithmeticError, KeyError) as error:
    result = dict(status='unresolved', detail=str(error))
print(json.dumps(result))
