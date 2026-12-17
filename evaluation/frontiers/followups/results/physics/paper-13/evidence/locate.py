"""Optional numerical search. Only solve.py is needed for the exact certificate."""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from solve import fit, read_data


def to_dec(q):
    return Decimal(q.numerator)/q.denominator


def locate():
    x, S, y, T, j, s, _ = read_data()
    A, m, QA = map(to_dec, fit(S, x))
    B, n, U = map(to_dec, fit(T, y))
    X = Decimal(x[j])

    def norm(a):
        return (U+B*(a-n)**2).sqrt()

    def mean(R):
        lo, hi = n, X
        for _ in range(105):
            a = (lo+hi)/2
            D = norm(a)
            c = (X-a)/s
            slope = A*(a-m)*(1-R**2) + (D+R*c)*(B*(a-n)/D-R/s)
            if slope < 0:
                lo = a
            else:
                hi = a
        return (lo+hi)/2

    lo, hi = Decimal(0), Decimal(1)
    for _ in range(95):
        R = (lo+hi)/2
        a = mean(R)
        q = A*(a-m)**2 + (norm(a)+R*(X-a)/s)**2/(1-R*R)
        t = QA/(QA+q)
        if t**15*(17-15*t)**2 > Decimal("0.01"):
            lo = R
        else:
            hi = R
    R = (lo+hi)/2
    a = mean(R)
    b = [s*R*(a-u)/norm(a) for u in y]
    print("Approximate radius", R)
    print("Approximate mean", a)
    print("Approximate covariance vector", *b, sep="\n")

    # Round to get short, rational candidates for independent verification.
    unit = Decimal("1e-9")
    step = Decimal("1e-12")
    print("Proposed endpoints", R.quantize(step, rounding=ROUND_FLOOR),
          R.quantize(step, rounding=ROUND_CEILING))
    trial = a.quantize(unit)
    print("Proposed mean and norm bound", trial,
          norm(trial).quantize(step, rounding=ROUND_CEILING))
    rounded = [u.quantize(unit) for u in b]
    rounded[2] += 5*unit  # Small outward displacement for a strict crossing.
    print("Proposed witness", *rounded)


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 50
        locate()
