"""Read-only local review replay after the private packet has been disclosed."""
from pathlib import Path
import sys
import json
import math
import time
from hashlib import sha256

if not __debug__:
    raise SystemExit('Use Python without -O. Checks rely on assertions.')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
sys.dont_write_bytecode=True
import assess, certify_A, certify_B, certify_C, sensitivity, replay_blind, independent_A


def equal(x,y):
    if type(x) is dict:
        return x.keys()==y.keys() and all(equal(x[k],y[k]) for k in x)
    if type(x) is list:
        return len(x)==len(y) and all(equal(a,b) for a,b in zip(x,y))
    if type(x) is float:
        return math.isclose(x,y,abs_tol=1e-13,rel_tol=1e-15)
    return x==y


def main():
    start=time.process_time()
    if (HERE/'review.sha256').exists():
        for line in (HERE/'review.sha256').read_text().splitlines():
            hexdigest,name=line.split('  ',1)
            assert sha256((HERE/name).read_bytes()).hexdigest()==hexdigest,name
    assess.assert_hashes()
    pred=assess.get(HERE/'predictions.json')
    assess.assert_sources(pred)
    print('All pinned digests and reduced source comparisons reproduced.',flush=True)
    fresh,times=replay_blind.replay()
    assert equal(fresh,pred)
    for c,instances in fresh.items():
        for variant,answer in instances.items():
            result=assess.tasks.grade(c,variant,assess.compact(answer))
            assert result['points']==100
            assert times[c][variant]<30
    def inputs(case):
        return {v:assess.get(assess.CASES/case/(v+'.json')) for v in pred[case]}
    exact,wrong=certify_A.scan(inputs('A'))
    assert exact==pred['A']
    assert wrong==assess.get(HERE/'control-coprime.json')
    assert certify_A.via_deleted_generators(16)[1]==independent_A.census(16,0)
    print('A confirmed by residue thresholds and small deletion tree.',flush=True)
    held=assess.get(HERE/'control-deleted.json')
    for variant,data in inputs('B').items():
        check=certify_B.check(data,pred['B'][variant])
        assert equal(check,held[variant])
    print('B confirmed by direct held-out and rational contrast checks.',flush=True)
    for variant,data in inputs('C').items():
        result=certify_C.bracket(data,pred['C'][variant])
        assert result=={'base':(24,2,2),'correction':(24,1,1),'stress':(24,3,4)}[variant]
    print('C confirmed by exact inertia brackets.',flush=True)
    controls=assess.run()
    assert equal(controls,assess.get(HERE/'controls.json'))
    print('Grader calls reproduced',controls['calls'],flush=True)
    extra={c:getattr(sensitivity,c)(pred[c]) for c in pred}
    normalized=json.loads(json.dumps(extra))
    assert equal(normalized,assess.get(HERE/'sensitivity.json'))
    print('Sensitivity controls passed.',flush=True)
    print('Independent offline replay completed, CPU seconds',time.process_time()-start)


if __name__=='__main__':
    main()
