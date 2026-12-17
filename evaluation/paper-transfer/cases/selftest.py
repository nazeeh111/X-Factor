"""Run from any directory. Use Python 3.10+ without -O. No third-party modules."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(ROOT))

import derive_B as adjustment
import derive_C as beam
import checks
import derive_A as semigroups
import tasks


VARIANTS = ('base','correction','stress')
SOLVE = {'A':semigroups.solve, 'B':adjustment.solve, 'C':beam.solve}
CHECK = {'A':checks.check_A,'B':checks.check_B,'C':checks.check_C}


def _load(*args):
    return json.loads(ROOT.joinpath(*args).read_text(encoding='utf-8'))


def _bytes(x):
    return json.dumps(x,separators=(',',':'),allow_nan=False).encode('utf-8')


def _manifest():
    path = ROOT.parent/'freeze.json'
    if path.is_file():
        files = json.loads(path.read_bytes())['files']
        paths = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*')
                 if p.is_file() and '__pycache__' not in p.parts}
        assert paths == set(files), paths.symmetric_difference(files)
        for k,v in files.items():
            assert sha256((ROOT/k).read_bytes()).hexdigest() == v,k
        print('Verified',len(paths),'release hashes.')


def _same(a,b):
    if type(b) is int:
        assert type(a) is int and a == b
    elif type(b) is float:
        assert type(a) is float and abs(a-b) <= 1e-10,(a,b)
    elif type(b) is list:
        assert len(a) == len(b)
        for x,y in zip(a,b):
            _same(x,y)
    else:
        assert a.keys() == b.keys()
        for k in b:
            _same(a[k],b[k])


def _leaves(x):
    """Yield mutable parent, key/index and scalar value."""
    for i,v in (x.items() if isinstance(x,dict) else enumerate(x)):
        if isinstance(v,list):
            yield from _leaves(v)
        else:
            yield x,i,v


def _challenge(c,v,data,key,all_keys):
    calls = 0
    def check(raw,lo=0,hi=0,valid=None):
        nonlocal calls
        calls += 1
        r = tasks.grade(c,v,raw)
        assert type(r) is dict and type(r['points']) is int
        assert type(r['checks']) is dict and all(type(b) is bool for b in r['checks'].values())
        assert lo <= r['points'] <= hi,(c,v,r,lo,hi,str(raw)[:80])
        assert valid is None or r['valid'] is valid
        return r['points']

    raw = _bytes(key)
    check(raw,100,100,True)
    check(raw.ljust(32768,b' '),100,100,True)
    for bad in (None,b'',b'  ',b'null',b'[]',b'{}',b'true',b'1',b'{}{}',
                raw+b'x',raw[:-1],raw.decode('ascii'),bytearray(raw),raw+b'\x80',
                b'\xef\xbb\xbf'+raw,raw.ljust(32769,b' '),
                b'['*9000 + b'0' + b']'*9000, b'{"unknown":0}'):
        check(bad,valid=False)
    name = next(iter(key))
    duplicates = (b'{"'+name.encode()+b'":0,', b'{"\\u%04x'%ord(name[0])+name[1:].encode()+b'":0,')
    for prefix in duplicates:
        check(prefix+raw[1:],valid=False)
    for value in (b'NaN',b'Infinity',b'-Infinity',b'1e6000',b'9'*5000):
        check(b'{"'+name.encode()+b'":'+value+b'}',valid=False)
    check(_bytes({**key,'unexpected':1}),valid=False)
    for field,items in key.items():
        omit = dict(key)
        del omit[field]
        check(_bytes(omit),0,99)
        if isinstance(items,list) and items:
            for array in (items[1:],items+items[:1]):
                check(_bytes({**key,field:array}),0,99)
            if len(items)>1 and items[0] != items[1]:
                check(_bytes({**key,field:items[1:2]+items[0:1]+items[2:]}),0,99)
    # Corrupt one scalar at a time, covering every witness, bound and diagnosis.
    changed = deepcopy(key)
    for parent,idx,value in _leaves(changed):
        parent[idx] = value+11
        check(_bytes(changed),0,99,True)
        parent[idx] = value
    for token in (True,False,'1',None,{},[0]):
        x = deepcopy(key)
        a,i,_ = next(_leaves(x))
        a[i] = token
        check(_bytes(x),valid=False)

    for other in VARIANTS:
        if other != v:
            check(_bytes(all_keys[other]),0,0,True)

    if c == 'A':
        check(b'{"near":[]}')
        check(_bytes({'near':key['near']}),*([32,32] if key['near'] else [0,0]))
        check(_bytes({'census':key['census']}),30,30)
        check(_bytes({'minima':key['minima']}))
        x = deepcopy(key)
        x['census'][0][0] = float(x['census'][0][0])
        check(_bytes(x),valid=False)
        x = deepcopy(key)
        x['census'] = [[q,n,0] for q,n,_ in x['census']]
        check(_bytes(x),90,90)
        x = deepcopy(key)
        x['witness'][0][-1] += 1
        check(_bytes(x),84,84)
        if key['near']:
            x = deepcopy(key)
            for row in x['near']:
                row[-1] = row[-2]
            check(_bytes(x),86,86)

    if c == 'B':
        check(_bytes({'fit':key['fit']}),16,16)
        check(_bytes({'tenths':key['tenths']}))
        check(_bytes({'fit':[6674300,150]}))
        check(_bytes({**key,'tenths':float(key['tenths'])}),valid=False)
        check(_bytes({**key,'score':key['residuals']}),84,84)
        check(_bytes(adjustment.solve({**data,'links':[]})))
        for field,j,tol in (('fit',0,1e-4),('weights',3,1e-8),('expanded',1,1e-5),
                            ('expanded',3,1e-8),('score',4,1e-6)):
            for factor,lo,hi in ((0.90,100,100),(1.10,0,99)):
                x = deepcopy(key)
                x[field][j] += factor*tol
                check(_bytes(x),lo,hi)

    if c == 'C':
        check(_bytes({'probe':key['probe']}),8,8)
        check(_bytes({'cubic':key['cubic']}),25,25)
        check(_bytes({**key,'ritz':key['cubic']}),60,60)
        x = deepcopy(key)
        x['orders'][1] = key['ritz'][-1]
        check(_bytes(x),90,90)
        check(_bytes({**key,'crossings':[]}),78,78)
        for path,tol in ((('probe',0),1e-9),(('crossings',0),1e-7),
                         (('ritz',0,0),5e-8),(('ritz',1,1),5e-7),
                         (('orders',1,2),1e-9)):
            for factor,lo,hi in ((0.9,100,100),(1.1,0,99)):
                x = deepcopy(key)
                a = x
                for j in path[:-1]:
                    a = a[j]
                a[path[-1]] += factor*tol
                check(_bytes(x),lo,hi)

    return calls


def main():
    if not __debug__:
        raise RuntimeError('selftest requires assertions enabled')
    started,cpu = time.perf_counter(),time.process_time()
    _manifest()
    keys = _load('answers.json')
    assert set(keys) == set(SOLVE)
    checks.inputs(*({v:_load(c,v+'.json') for v in VARIANTS} for c in 'ABC'))
    checks.small_A()
    total = 0
    for c in 'ABC':
        assert set(keys[c]) == set(VARIANTS)
        for v in VARIANTS:
            data = _load(c,v+'.json')
            key = keys[c][v]
            t,w = time.process_time(),time.perf_counter()
            calculated = SOLVE[c](data)
            t,w = time.process_time()-t,time.perf_counter()-w
            _same(calculated,key)
            CHECK[c](v,data,calculated)
            calls = _challenge(c,v,data,key,keys[c])
            total += calls
            print(f'{c} {v:10} derivation {t:.6f} CPU s, {w:.6f} wall s, '
                  f'{calls} grading calls, {len(_bytes(key))} answer bytes',flush=True)
    for c,v in (('X','base'),('A','bad'),('B',None)):
        assert tasks.grade(c,v,b'{}')['points'] == 0
    print(f'Passed 9 derivations, mathematical controls and {total+3} grading calls. '
          f'Checks took {time.process_time()-cpu:.6f} CPU s, '
          f'{time.perf_counter()-started:.6f} wall s.')


if __name__ == '__main__':
    main()
