"""Exploratory bisection for a near-optimal trial mean and covariance."""
from decimal import Decimal as D, getcontext
from check import data, fit


def decimal(q):
    return D(q.numerator) / D(q.denominator)


def main():
    getcontext().prec = 65
    x, S, j, s, y, T, _ = data()
    A, m, Q = map(decimal, fit(x, S))
    E, n, K = map(decimal, fit(y, T))
    print("A,m,QA", A, m, Q)
    print("E,n,K", E, n, K)

    def envelope(R):
        lo, hi = n, D(x[j])
        for _ in range(210):
            u = (lo+hi)/2
            a = (K+E*(u-n)**2).sqrt()
            d = (x[j]-u)/s
            derivative = A*(u-m) + (a+R*d)*(E*(u-n)/a - R/s)/(1-R*R)
            if derivative < 0:
                lo = u
            else:
                hi = u
        return u, a, d, A*(u-m)**2 + (a+R*d)**2/(1-R*R)

    lo, hi = D(0), D("0.99")
    for _ in range(210):
        R = (lo+hi)/2
        u, a, d, value = envelope(R)
        q = Q/(Q+value)
        if 100*q**15*(17-15*q)**2 > 1:
            lo = R
        else:
            hi = R
    print("R, trial mean, a, d, D, F", R, u, a, d, value, 15*value/(4*Q))
    print("b", [str(s*R*(u-z)/a) for z in y])
    print("alpha", s*R/a)
    print("a'(xj),1/s", E*(x[j]-n)/(K+E*(x[j]-n)**2).sqrt(), D(1)/s)


if __name__ == "__main__":
    main()
