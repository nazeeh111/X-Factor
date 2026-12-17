"""Offline numeric scoring. No participant code is imported or run here."""
import json
import math
from pathlib import Path


_KEYS = json.loads(Path(__file__).with_name("answers.json").read_text(encoding="utf-8"))
_WEIGHTS = {
    'A': {'depth_counts': 20, 'nonunit_counts': 10, 'min_E': 12, 'min_W': 10,
          'minimizers': 16, 'exception_ids': 18, 'exception_table': 14},
    'B': {'fit': 16, 'weights': 10, 'residuals': 8, 'scale': 10, 'scatter': 8,
          'tail': 6, 'shift': 8, 'prediction': 16, 'floor': 18},
    'C': {'probe': 8, 'cubic_first': 10, 'cubic_all': 15, 'ritz_first': 10,
          'ritz_all': 20, 'degree_9': 5, 'refinement': 10, 'crossings': 22},
}


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _bad_constant(token):
    raise ValueError("non-finite token")


def _real(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("non-finite value")
    return value


def _integer(token):
    if len(token) > 64:
        raise ValueError("integer too large for any target")
    return int(token)


def _decode(raw):
    if type(raw) is not bytes or not 0 < len(raw) <= 32768:
        raise ValueError("missing or oversized answer")
    s = raw.decode("utf-8", "strict")
    # Valid keys contain no literal brackets. Bound nesting before JSON parsing.
    depth = 0
    for char in s:
        if char in "[{":
            depth += 1
            if depth > 3:
                raise ValueError("too deep")
        elif char in "]}":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced")
    return json.loads(s, object_pairs_hook=_unique, parse_constant=_bad_constant,
                      parse_int=_integer, parse_float=_real)


def _vector(obj, n=None, integers=False):
    types = (int,) if integers else (int,float)
    return (type(obj) is list and (n is None or len(obj) == n)
            and all(type(v) in types for v in obj))


def _valid(case, obj, key):
    # Omitted fields are allowed for partial work. No coercion or placeholders.
    if type(obj) is not dict or not obj or obj.keys()-key.keys():
        return False
    for name, x in obj.items():
        if case == 'A':
            n = {'census':3, 'minima':5, 'witness':5, 'near':9}[name]
            if type(x) is not list or not all(_vector(row,n,True) for row in x):
                return False
        elif name == 'tenths':
            if type(x) is not int:
                return False
        elif name in ('cubic','ritz','orders'):
            if (type(x) is not list or len(x) != len(key[name])
                    or not all(_vector(row,3) for row in x)):
                return False
        elif not _vector(x, None if name == 'crossings' else len(key[name])):
            return False
    return True


def _columns(answer, key, name, indices):
    if name not in answer or len(answer[name]) != len(key[name]):
        return False
    return all(r[j] == t[j] for r,t in zip(answer[name],key[name]) for j in indices)


def _A(x,y):
    counts = _columns(x,y,'census',(0,1))
    emin = counts and _columns(x,y,'minima',(0,1,2))
    # A vacuous list alone cannot earn credit. Require the exhaustive depth
    # certificate for the empty case. A nonempty list must identify every row.
    ids = (bool(y['near']) or emin) and _columns(x,y,'near',range(5))
    return {'depth_counts': counts, 'nonunit_counts': x.get('census') == y['census'],
            'min_E': emin, 'min_W': counts and _columns(x,y,'minima',(0,3,4)),
            'minimizers': emin and x.get('witness') == y['witness'],
            'exception_ids': ids, 'exception_table': ids and x['near'] == y['near']}


def _close(x,y,tolerance):
    return abs(x-y) <= tolerance


def _all(x,y,tolerance):
    return (x is not None and len(x) == len(y) and
            all(_close(a,b,tolerance) for a,b in zip(x,y)))


def _B(x,y):
    fit = _all(x.get('fit'),y['fit'],1e-4)
    resid = fit and _all(x.get('residuals'),y['residuals'],1e-6)
    adjusted = x.get('expanded')
    target = y['expanded']
    scale = (resid and x.get('tenths') == y['tenths'] and adjusted is not None
             and _close(adjusted[0],target[0],1e-4))
    scatter = (scale and _close(adjusted[1],target[1],1e-5)
               and _close(adjusted[2],target[2],1e-6))
    return {'fit': fit, 'weights': _all(x.get('weights'),y['weights'],1e-8),
            'residuals': resid, 'scale': scale, 'scatter': scatter,
            'tail': scatter and _close(adjusted[3],target[3],1e-8),
            'shift': fit and _all(x.get('shift'),y['shift'],1e-4),
            'prediction': _all(x.get('score'),y['score'],1e-6),
            'floor': _all(x.get('floor'),y['floor'],1e-4)}


def _C(x,y):
    def freq(a,b):
        return _close(a,b,5e-8 if b < 10 else 5e-7)

    def spectrum(name, modes):
        return name in x and all(freq(r[i],t[i]) for r,t in zip(x[name],y[name])
                                 for i in range(modes))

    def order(k):
        return 'orders' in x and all(freq(a,b) for a,b in zip(x['orders'][k],
                                                             y['orders'][k]))

    def drift(d):
        return d['orders'][1][2]-d['ritz'][-1][2]

    ritz = spectrum('ritz',3)
    refined = (ritz and order(0) and order(1) and _close(drift(x),drift(y),1e-9))
    return {'probe': _all(x.get('probe'),y['probe'],1e-9),
            'cubic_first': spectrum('cubic',1), 'cubic_all': spectrum('cubic',3),
            'ritz_first': spectrum('ritz',1), 'ritz_all': ritz, 'degree_9': order(0),
            'refinement': refined, 'crossings': _all(x.get('crossings'),y['crossings'],1e-7)}


def grade(case, variant, raw):
    """Score strict answer bytes. Unknown instances and malformed answers fail closed."""
    if (type(case) is not str or type(variant) is not str or
            case not in _KEYS or variant not in _KEYS[case]):
        return {'points':0, 'checks':{}, 'valid':False}
    key = _KEYS[case][variant]
    weights = _WEIGHTS[case]
    try:
        x = _decode(raw)
        valid = _valid(case,x,key)
    except (ValueError,OverflowError,RecursionError):
        valid = False
    if not valid:
        return {'points':0, 'checks':dict.fromkeys(weights,False), 'valid':False}
    checks = {'A':_A, 'B':_B, 'C':_C}[case](x,key)
    return {'points':sum(w for name,w in weights.items() if checks[name]),
            'checks':checks, 'valid':True}
