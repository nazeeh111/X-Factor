"""Optional numerical search. It supplies candidates, never a certificate."""
from decimal import Decimal as D, getcontext
from verify import observations, coefficients, without, minimum, ORIGIN

getcontext().prec = 56

def dec(v):
    return D(v.numerator)/D(v.denominator)

def bisect(f, a, b):
    assert f(a)<0<f(b)
    for i in range(150):
        m = (a+b)/2
        if f(m)<0:
            a = m
        else:
            b = m
    return (a+b)/2

def search():
    x,S,j,s,y,T,sig = observations()
    qa = dec(minimum(coefficients(x,S))[1])
    A,B,C = map(dec, coefficients(*without(x,S,j)))
    P,L,M = map(dec, coefficients(y,T))

    def tail_relation(q):
        t = qa/q
        return 1-100*t**15*(17-15*t)**2
    critical = bisect(tail_relation, qa, 2*qa)

    def fit(r):
        def evaluate(h):
            # Both endpoints are at or below the older apparatus value.
            u = (x[j]-ORIGIN-h)/s
            v = (P*h*h-2*L*h+M).sqrt()
            d = A*h*h-2*B*h+C+v*v+(u+r*v)**2/(1-r*r)
            half_deriv = A*h-B + P*h-L + (u+r*v)*(-D(1)/s+r*(P*h-L)/v)/(1-r*r)
            return d, half_deriv
        h = bisect(lambda h: evaluate(h)[1], L/P, D(x[j]-ORIGIN))
        return h+ORIGIN, evaluate(h)[0]

    rho = bisect(lambda r: fit(r)[1]-critical, D(0), D('0.8'))
    mu = fit(rho)[0]
    h = mu-ORIGIN
    k = rho/(P*h*h-2*L*h+M).sqrt()
    b = [s*k*(mu-yi) for yi in y]
    print('Q critical', critical)
    print('F critical', 15*(critical-qa)/(4*qa))
    print('radius', rho)
    print('mu', mu)
    print('k', k)
    print('b', *b)
    print('correlations', *(bi/(s*dec(t)) for bi,t in zip(b,sig)))
    # Stay just inside the top of the enclosing 1e-12 bin while allowing
    # a small positive test margin. Only the separate exact checks decide.
    unit = D("1e-12")
    lower = (rho // unit) * unit
    target = lower + D("0.85")*unit
    print("trial mean", mu.quantize(D("1e-7")))
    print("proposed bracket", lower, lower+unit)
    print("proposed witness", *((bi*target/rho).quantize(D("1e-9")) for bi in b))
    print("integer witness", *(bi.quantize(D(1)) for bi in b))

if __name__ == '__main__':
    search()
