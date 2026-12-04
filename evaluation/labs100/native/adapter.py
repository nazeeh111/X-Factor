import json, sys
from pathlib import Path
from checker import assess, load_json
try:
    request=load_json(sys.stdin.read())
    if request['objective'].strip()!=Path('OBJECTIVE.txt').read_text().strip():
        raise ValueError('objective mismatch')
    result=assess(request['response']['certificate'])
    energy=result['energy']
    claim=f'Exact unrestricted length-100 construction with energy {energy}.'
    verdict={'status':'partial','detail':claim+' Global optimality is unknown.', 'verified_claim':claim}
except (ValueError,KeyError,TypeError) as error:
    verdict={'status':'unresolved','detail':str(error)}
print(json.dumps(verdict))
