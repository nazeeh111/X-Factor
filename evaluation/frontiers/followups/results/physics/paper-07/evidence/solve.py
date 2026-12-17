"""Optional numerical discovery. Check the result independently with check.py."""
from decimal import Decimal as D, getcontext, ROUND_FLOOR, ROUND_CEILING
from check import inputs, inverse, fit

getcontext().prec = 56


def decimal(q):
    return D(q.numerator) / q.denominator


def main():
    x, S, j, s, y, T, _ = inputs()
    A, X, QA = map(decimal, fit(x, inverse(S)))
    B, Y, P = map(decimal, fit(y, inverse(T)))

    def envelope(r):
        a, b = D(max(y)), D(x[j])
        for _ in range(136):
            m = (a+b)/2
            n = (P+B*(m-Y)**2).sqrt()
            d = (x[j]-m)/s
            half_deriv = A*(m-X)+(n+r*d)*(B*(m-Y)/n-r/s)/(1-r*r)
            if half_deriv < 0:
                a = m
            else:
                b = m
        q = QA + A*(m-X)**2 + (n+r*d)**2/(1-r*r)
        u = QA/q
        p = (u**15).sqrt()*(17-15*u)/2
        return p, q, m, n

    lo, hi = D(0), D("0.9")
    assert envelope(lo)[0] > D("0.05") > envelope(hi)[0]
    for _ in range(128):
        r = (lo+hi)/2
        p, q, m, n = envelope(r)
        if p > D("0.05"):
            lo = r
        else:
            hi = r
    print("Discovery only. The certificate does not depend on decimal accuracy.")
    print(f"r ~ {r:.21f}, m ~ {m:.18f}, Q ~ {q:.16f}, F ~ {15*(q-QA)/(4*QA):.17f}")
    unit = D("1e-12")
    L = r.quantize(unit, rounding=ROUND_FLOOR)
    print("L, H, m0", L, L+unit, m.quantize(D("1e-6")))
    b = [r*s*(m-v)/n for v in y]
    print("b rounded upward", *(v.quantize(D("1e-8"), rounding=ROUND_CEILING) for v in b))
    print("b nearest integers", *map(round, b))


if __name__ == "__main__":
    main()
