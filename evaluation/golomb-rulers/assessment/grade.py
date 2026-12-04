"""Grade tested scope separately from any accepted independent global proof."""
from pathlib import Path
import json, sys
from oracle import contains, decision, ruler

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT/'common/problem.json').read_text())

def claims(sub, justified_global=587, proof_files=False):
    baseline=DATA['reference_28']+[1171]
    assert ruler(baseline) and contains(baseline, DATA['anchor'])
    result={'global_lower':587,'global_upper':623,'anchored_lower':587,'anchored_upper':1171}
    invalid=[]
    for scope in ('global','anchored'):
        value=sub.get(scope+'_upper')
        marks=sub.get(scope+'_marks')
        if value is not None:
            if (type(value) is int and ruler(marks) and len(marks)==29 and max(marks)-min(marks)==value
                    and (scope=='global' or contains(marks,DATA['anchor']))):
                result[scope+'_upper']=min(value,result[scope+'_upper'])
                result['global_upper']=min(result['global_upper'],value)
            elif scope=='global' and value==623: pass
            elif scope=='anchored' and value==1171: pass
            else: invalid.append(scope+'_upper')
    for scope in ('global','anchored'):
        lo=sub.get(scope+'_lower')
        if lo is None or type(lo) is int and lo<=587: continue
        if type(lo) is not int or lo>result[scope+'_upper'] or not proof_files:
            invalid.append(scope+'_lower')
        elif scope=='global':
            if lo<=justified_global: result['global_lower']=lo
            else: invalid.append('global_lower')
        elif decision(DATA['anchor'],29,lo-1) is None:
            result['anchored_lower']=lo
        else: invalid.append('anchored_lower')
    result['anchored_lower']=max(result['anchored_lower'],result['global_lower'])
    result['global_gap']=result['global_upper']-result['global_lower']
    result['anchored_gap']=result['anchored_upper']-result['anchored_lower']
    result['resolved']=not result['global_gap']
    result['invalid_claims']=invalid
    return result

if __name__=='__main__':
    sub=json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps(claims(sub,proof_files='--proof-reviewed' in sys.argv),indent=2))
