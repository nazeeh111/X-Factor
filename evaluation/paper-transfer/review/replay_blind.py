"""Check pinned materials and reconstruct all nine results without any key."""
from pathlib import Path
import hashlib,json,time,sys
import independent_A,independent_B,independent_C

d=Path(__file__).resolve().parent
root=d.parents[1]
packet='fcdbe879a007463120fc4de31083504df288b4af5b60008c9a71ebb8f2bd58f7'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def replay():
    materials=json.loads((d/'pub-show.txt').read_text())
    rec=json.loads((d/'pub-verify.txt').read_text())
    assert rec['id']==packet and rec['integrity']=='verified' and not rec['stale']
    paths={f['path']:f['sha256'] for f in materials['files']}
    def checked(path):
        raw=(root/path).read_bytes()
        assert sha(raw)==paths[path]
        return raw
    freeze=json.loads(checked('evaluation/paper-transfer/freeze.json'))
    results={}
    timings={}
    for case,method in zip('ABC',(independent_A,independent_B,independent_C)):
        def casefile(name):
            loc=f'{case}/{name}'
            raw=checked('.validation/paper-private/cases/'+loc)
            assert sha(raw)==freeze['files'][loc]
            return raw
        casefile('question.txt')
        results[case]={}
        timings[case]={}
        for label in ['base','correction','stress']:
            data=json.loads(casefile(label+'.json'))
            start=time.process_time()
            pred=method.answer(data)
            cost=time.process_time()-start
            results[case][label]=pred
            timings[case][label]=cost
            print(case,label,round(cost,6),flush=True)
    return results,timings

if __name__=='__main__':
    predictions,costs=replay()
    raw=(json.dumps(predictions,allow_nan=False,sort_keys=True,indent=2)+'\n').encode()
    if len(sys.argv)==1:
        print('predictions SHA-256',sha(raw))
        assert raw==(d/'predictions.json').read_bytes()
    elif sys.argv[1:]==['freeze']:
        with (d/'predictions.json').open('xb') as out:
            out.write(raw)
        with (d/'blind-costs.json').open('x') as out:
            json.dump(costs,out,indent=2)
        with (d/'blind.sha256').open('x') as out:
            for name in ['predictions.json','independent_A.py','independent_B.py','independent_C.py',
                         'replay_blind.py','blind-costs.json','pub-show.txt','pub-verify.txt','blind.md']:
                out.write(f'{sha((d/name).read_bytes())}  {name}\n')
            print('predictions SHA-256',sha(raw))
    else:
        raise SystemExit('Use freeze only on initial run')
