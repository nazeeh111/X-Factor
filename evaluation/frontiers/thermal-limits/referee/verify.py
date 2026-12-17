"""Independent rational checks. Run with Python 3. No external packages."""
from fractions import Fraction as Q
from itertools import combinations


def require(test, label):
    if not test:
        raise ArithmeticError(label)


def generator(q, params, x, y):
    """Original column rates, with x=d12 and y=d13."""
    _, _, E, F = params
    d = {(0, 1): x, (0, 2): y, (1, 2): 3}
    M = [[Q(0) for _ in q] for _ in q]
    for i, j in combinations(range(len(q)), 2):
        if j < 3:
            edge = d[i, j]
        elif i < 3:
            edge = (1, E, F)[i]
        else:
            edge = 2**(i+1) / q[i]
        M[i][j] = q[i]*edge
        M[j][i] = q[j]*edge
        M[j][j] -= M[i][j]
        M[i][i] -= M[j][i]
    return M


def residual(M, f, rate):
    return [rate*v + sum(w*m for w, m in zip(f, col)) for v, col in zip(f, zip(*M))]


def fit(r, s, u, params):
    """Collapse indices >=4. Solve columns 4, 3, 1 by exact elimination."""
    a, b, _, _ = params
    q = [Q(1), r, s, u]
    v = (a*s+b*u-1)/r
    f = [Q(1), v, -a, -b]

    def evaluate(rate, y, x):
        return residual(generator(q, params, x, y), f, rate)

    base = evaluate(0, 0, 0)
    columns = [[e-z for e, z in zip(evaluate(*unit), base)]
               for unit in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]]
    solution = []
    for i, row in enumerate((3, 2, 0)):
        require(all(c[row] == 0 for c in columns[i+1:]), "triangular equations")
        known = base[row] + sum(c[row]*val for c, val in zip(columns, solution))
        solution.append(-known/columns[i][row])
    require(evaluate(*solution) == [0]*4, "collapsed eigenvector")
    rate, y, x = solution
    return v, rate, x, y


def both(qi, qj, qk, a, b, d):
    """Two raw residuals, before normalization."""
    low = d-b*qj/qi
    high = a*(1-qj/qi)-b*(1+qk/(2*qi))+d*(1+qk/(2*qj))
    return low, high


def instance(roots, order, hot, cold, params):
    q = [w**order for w in roots]
    a, b, _, _ = params
    v, rate, x, y = fit(q[1], q[2], sum(q[3:]), params)
    f = [Q(1), v, -a] + [-b]*(len(q)-3)
    M = generator(q, params, x, y)
    idx = range(len(q))
    require(q[0] == 1 and sum(t*w for t, w in zip(q, f)) == 0, "centering")
    require(all(sum(col) == 0 for col in zip(*M)), "column sums")
    for i, j in combinations(idx, 2):
        require(q[i] > q[j] > 0 and M[i][j]*q[j] == M[j][i]*q[i] > 0, "balance")
        if i:
            require(M[i][j] >= q[i], "excited conductance")
    require(residual(M, f, rate) == [0]*len(q), "full left eigenvector")
    require(0 < rate < sum(q[1:])+min(M[0][1:]), "variational separation")
    margins = []
    for i, j, k in combinations(idx, 3):
        rates = M[i][j], M[i][k], M[j][k]
        margins.append(min(both(q[i], q[j], q[k], *rates))/max(rates))

    def value(power):
        weights = [w**power for w in roots]
        return sum(t*w for t, w in zip(f, weights))/sum(weights)

    require(value(hot) < 0 and value(cold) < 0, "sign of overlaps")
    gain = 1 - value(hot)/value(cold)
    margin = min(margins)
    require(margin > 0, "both triplet signs")
    print(f"n={len(q)}, triples={len(margins)}, min over both = {float(margin):.12g} "
          f"(rounded), G={float(gain):.12g} (rounded)")
    return margin, gain


def fixed_temperatures():
    R, S, L, H = map(Q, (".999995", ".988", ".649", ".650"))
    params = tuple(map(Q, (".3767", ".00161", "1.0013", "1.006")))
    a, b, E, F = params
    r, s, cap = R**20, S**20, 2*H**20
    v0, rate0, x0, y0 = fit(r, s, 0, params)
    v1, rate1, x1, y1 = fit(r, s, cap, params)
    require(v0 < v1 < 0 and 0 < x0 < x1 < 1 < y1 < y0, "endpoint order")
    require(0 < rate0 < rate1 < r+s+x0-Q(".674"), "uniform spectral separation")
    m0 = (x0*(1-r)-1+r*E)/(r*E)
    require(Q(".00119943914314") < m0 < Q(".00119943914315"), "limiting margin")
    require(1+r*E > (1+r)*x1 and r*E > 1, "12k switch and denominator")
    # Use the smallest a for the high numerator, the largest for the denominator.
    # Raising qk helps the high sign in each row since d/qj > b/qi.
    for qi, qj, qk, left, right, mid, last in [
        (Q(1), r, s, x0, x1, y0, 3*r),
        (Q(1), r, Q(0), x0, x1, Q(1), r*E),
        (Q(1), s, Q(0), y1, y0, Q(1), s*F),
        (r, s, Q(0), 3*r, 3*r, r*E, s*F),
    ]:
        low, high = both(qi, qj, qk, left, mid, last)
        scale = max(right, mid, last)
        require(last/qj > mid/qi and low > m0*scale, "low bound")
        require(high >= m0*scale and (high > m0*scale or last == r*E), "high bound")
    require(2*max(1, E, F) < 16 and m0 < Q(1, 2), "remaining triples")

    def magnitude(i, v, T):
        return (a*S**i-1-v*R**i+b*T)/(1+R**i+S**i+T)

    require(all(magnitude(i, v1, 0) > b for i in (2, 3)), "monotonicity")
    scale = Q("1.14")
    require(scale**3 < Q(3, 2), "tail scale for n >= 6")
    lower = 1 - magnitude(2, v0, 2*L**2*scale)/magnitude(3, v1, 2*H**3)
    require(lower > Q(".04108"), "gain for n >= 6")
    print(f"Uniform infimum of both margins = {float(m0):.14f} (rounded)")
    for k, factor in [(2, Q(1)), (16, Q(1, 2))]:
        require(k*factor**3 == 2, "exact cube root")
        roots = [Q(1), R, S] + [factor*(H-(H-L)*j/(k-1)) for j in range(k)]
        margin, gain = instance(roots, 20, 2, 3, params)
        require(margin > m0, "strict finite-size bound")
        if k == 2:
            require(Q(".01466864154") < gain < Q(".01466864155"), "minimum gain")
        else:
            require(gain > lower, "larger instance")

    # Separate bounded-span example. e^(9/40) exceeds its degree-three Taylor sum.
    bounded = [Q(1), R, S, Q(".801"), Q(".800"), Q(".799")]
    t = Q(9, 40)
    require(bounded[-1]*(1+t+t**2/2+t**3/6) > 1, "span below 9/2")
    margin, gain = instance(bounded, 20, 2, 3, params)
    require(margin > Q(".0012067") and gain > Q(".0146072"), "six-level example")


def count_control():
    # Rational variation of the small-energy limit. h=1/4, c=1/2, g=0 gives 3K=12.
    t = Q(1, 100000)
    params = (Q(1, 3), 16*t*t/3, 1+4*t*t, 1+8*t*t)
    for n in (12, 13):
        roots = [Q(1), 1-t*t, 1-t] + [(1-j*t)/3 for j in range(n-3)]
        _, gain = instance(roots, 4, 1, 2, params)
        require(gain < 0 if n == 12 else gain > 0, "strict count control")


if __name__ == "__main__":
    fixed_temperatures()
    count_control()
