"""Independent exhaustive verifier. Input is an X Factor verification packet."""
import json
import sys
from pathlib import Path


def load(filename):
    return json.loads(Path(filename).read_text())


def require(test, message):
    if not test:
        raise ValueError(message)


def dot(left, right):
    return sum(i*j for i,j in zip(left,right))


def check_array(certificate):
    data = load('array.json')
    weights, groups = data['condition_weights'], data['groups']
    choice = certificate['choice']
    require(len(choice)==len(groups) and all(type(i) is int and 0<=i<len(g) for i,g in zip(choice,groups)), 'invalid design')
    scores = [sum(w[s] for s in set().union(*(g[i][k] for i,g in zip(choice,groups)))) for k,w in enumerate(weights)]
    target = min(scores)
    require(type(certificate['guarantee']) is int and certificate['guarantee']==target, 'witness guarantee mismatch')
    # Bit plane j stores every site with the jth bit set in its weight.
    planes = [[sum(1 << s for s,w in enumerate(row) if w & (1 << j))
               for j in range(max(row).bit_length())] for row in weights]
    options = [[[sum(1<<s for s in set(sites)) for sites in op] for op in group] for group in groups]
    suffix = [[0]*3 for _ in range(len(groups)+1)]
    for i in reversed(range(len(groups))):
        for k in range(3):
            mask = suffix[i+1][k]
            for op in options[i]:
                mask |= op[k]
            suffix[i][k] = mask

    winners = []
    def visit(i, accumulated, prefix):
        last = i == len(groups)
        upper = []
        for k in range(3):
            possible = accumulated[k] | suffix[i][k]
            bound = sum((possible & plane).bit_count() << j for j,plane in enumerate(planes[k]))
            if bound < target:
                return
            upper.append(bound)
        if last:
            require(min(upper) == target, 'found strictly better design')
            winners.append(prefix)
            return
        for index,op in enumerate(options[i]):
            visit(i+1, [x|y for x,y in zip(accumulated,op)], prefix+[index])
    visit(0,[0,0,0],[])
    require(type(certificate['optimal_designs']) is int and len(winners)==certificate['optimal_designs'], 'wrong number of maximizing designs')
    return scores,winners


def check_calibration(cert):
    data, update, prior = map(load,['prior-data.json','service-bulletin.json','prior-receipt.json'])
    readings = data['readings']
    readings[update['reading_index_zero_based']]['interval'] = update['replacement_interval']
    total = data['total']
    rows = [r['coefficients'] for r in readings]
    intervals = [r['interval'] for r in readings]
    def feasible(v):
        return (len(v)==len(data['quantities']) and all(type(e) is int and e>=0 for e in v)
                and sum(v)==total and all(lo<=dot(row,v)<=hi for row,(lo,hi) in zip(rows,intervals)))
    for tag,field in [('min','minimum'),('max','maximum')]:
        v = cert[tag+'_witness']
        require(feasible(v) and dot(v,data['response'])==cert[field], 'invalid calibration witness')
        require(cert['old_'+tag+'_feasible'] is feasible(prior[tag+'_witness']), 'incorrect old witness classification')
    n = len(data['quantities'])
    tails = [[(min(row[i:]),max(row[i:])) for row in rows] for i in range(n)]
    values = []
    def visit(i, remaining, partial, score):
        for subtotal,(small,big),(lo,hi) in zip(partial,tails[i],intervals):
            if subtotal+small*remaining>hi or subtotal+big*remaining<lo:
                return
        if i==n-1:
            values.append(score+remaining*data['response'][i])
            return
        for x in range(remaining+1):
            visit(i+1, remaining-x, [s+x*row[i] for s,row in zip(partial,rows)], score+x*data['response'][i])
    visit(0,total,[0]*len(rows),0)
    for field,value in zip(('count','minimum','maximum'),(len(values),min(values),max(values))):
        require(type(cert[field]) is int and cert[field]==value,'wrong census '+field)
    return len(values),min(values),max(values)


if __name__=='__main__':
    try:
        cert = json.load(sys.stdin)['response']['certificate']
        calibration = check_calibration(cert['calibration'])
        scores,winners = check_array(cert['array'])
        msg = f'Condition sums {scores}. All maximizing designs {winners}. Corrected count and extrema {calibration}. All endpoint witnesses and old flags validated.'
        print(json.dumps(dict(status='verified',detail=msg,verified_claim=msg)))
    except (ValueError,TypeError,KeyError,IndexError) as error:
        print(json.dumps(dict(status='unresolved',detail=str(error))))
