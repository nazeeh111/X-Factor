"""Optional, non-certifying bisections for finding a trial mean and covariance."""
from decimal import Decimal as D, localcontext
from check import inputs, fit, without


def dec(v):
    return D(v.numerator)/D(v.denominator)


def propose():
    x, S, j, s, y, T, sy = inputs()
    qa = dec(fit(x, S)[2])
    A, m, q0 = map(dec, fit(*without(x, S, j)))
    B, n, h0 = map(dec, fit(y, T))
    X, s = dec(x[j]), dec(s)
    low_mean = min(n, m)

    def best(r):
        # a > 0 on this branch. Bisect the derivative after scaling
        # by (1-r^2)/2. The analytic argument brackets the root.
        lo, hi = low_mean, X
        for _ in range(160):
            u = (lo+hi)/2
            d = B*(u-n)
            a = (X-u)/s
            h = (h0 + B*(u-n)**2).sqrt()
            derivative = (1-r*r)*(A*(u-m)+d) + (a+r*h)*(-1/s+r*d/h)
            if derivative < 0:
                lo = u
            else:
                hi = u
        q = q0 + A*(u-m)**2 + h*h + (a+r*h)**2/(1-r*r)
        return q, u, h

    lo, hi = D(0), D(1)
    for _ in range(150):
        r = (lo+hi)/2
        q, u, h = best(r)
        z = qa/q
        if z**15 * (17-15*z)**2 > D('0.01'):
            lo = r
        else:
            hi = r
    print("r* ~", r)
    print("Q* ~", q)
    print("F* ~", 15*(q-qa)/(4*qa))
    print("mu* ~", u)
    print("sqrt(H) ~", h)
    print("trial mu", format(u, '.12f'))
    b = [-s*r*(dec(v)-u)/h for v in y]
    print("b* ~", [str(v) for v in b])
    print("individual correlations ~", [str(v/(s*dec(t))) for v,t in zip(b,sy)])
    # Slightly exceed the estimated crossing before rounding b.
    radius = (r*10**15).to_integral_value(rounding='ROUND_FLOOR')/10**15
    goal = radius + D('0.9e-15')
    print("try L =", radius)
    print("try U =", radius + D('1e-15'))
    print("candidate b", [format(v*goal/r, '.15f') for v in b])


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 65
        propose()
