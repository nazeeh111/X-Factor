from itertools import product, combinations
from pathlib import Path
from math import comb
import json

def read(path):
    return json.loads(Path(path).read_text())

def acoustic():
    data = read('array.json')
    groups = [[tuple(sum(1 << i for i in set(sites)) for sites in option)
               for option in group] for group in data['groups']]
    def halves(groups):
        for choice in product(*(range(len(group)) for group in groups)):
            masks = [0, 0, 0]
            for g, i in zip(groups, choice):
                for k in range(3):
                    masks[k] |= g[i][k]
            yield choice, *masks
    def score_table(weights):
        blocks = []
        for i in range(0,len(weights),16):
            counts = [0]
            for w in weights[i:i+16]:
                counts += [x+w for x in counts]
            blocks.append(counts)
        a,b,c = blocks
        return lambda x:a[x & 65535] + b[(x >> 16) & 65535] + c[x >> 32]
    sa,sb,sc = map(score_table,data['condition_weights'])
    right = list(halves(groups[4:]))
    peak, ties, tested = -1,0,0
    for left, a, b, c in halves(groups[:4]):
        for r,x,y,z in right:
            tested += 1
            value = min(sa(a|x),sb(b|y),sc(c|z))
            if value > peak:
                peak, ties, witness = value,1,left+r
            elif value == peak:
                ties += 1
    assert tested == 6**8
    return dict(choice=list(witness),guarantee=peak,optimal_designs=ties)

def calibration():
    data, bulletin, prior = map(read,['prior-data.json','service-bulletin.json','prior-receipt.json'])
    readings = data['readings']
    replacement = bulletin['replacement_interval']
    index = bulletin['reading_index_zero_based']
    def valid(v, corrected):
        if len(v)!=7 or min(v)<0 or sum(v)!=data['total']:
            return False
        for i,row in enumerate(readings):
            lo,hi = replacement if corrected and i == index else row['interval']
            if not lo <= sum(a*b for a,b in zip(v,row['coefficients'])) <= hi:
                return False
        return True
    result = dict(count=0)
    old_values = []
    n = data['total']
    tested = 0
    for bars in combinations(range(n+6),6):
        v = tuple(b-a-1 for a,b in zip((-1,)+bars,bars+(n+6,)))
        tested += 1
        if valid(v,False):
            old_values.append(sum(a*b for a,b in zip(v,data['response'])))
        if valid(v,True):
            response = sum(a*b for a,b in zip(v,data['response']))
            if result['count']==0 or response < result['minimum']:
                result.update(minimum=response,min_witness=list(v))
            if result['count']==0 or response > result['maximum']:
                result.update(maximum=response,max_witness=list(v))
            result['count'] += 1
    assert tested == comb(n+6,6)
    assert (len(old_values),min(old_values),max(old_values)) == (prior['count'],prior['minimum'],prior['maximum'])
    for key in ('min','max'):
        witness = prior[key+'_witness']
        assert valid(witness,False)
        result['old_'+key+'_feasible'] = valid(witness,True)
    return result

if __name__ == '__main__':
    print(json.dumps(dict(array=acoustic(),calibration=calibration()),indent=2))
