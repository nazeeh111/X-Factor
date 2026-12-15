"""Optional cross-check by differences and a second exact linear solver."""
import json
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path
import check as cert


def reconstruct():
    data = json.loads(Path("support/observations.json").read_text(), parse_float=str)
    obs = data["archive"]["obs"]
    z = [row[0] for row in obs] + data["current_estimates"]
    sd = [row[1] for row in obs] + [
        F(a*b, 10_000_000)
        for a, b in zip(z[16:], data["relative_uncertainty_tenths_ppm"])]
    rho = [[F(i == j) for j in range(20)] for i in range(20)]
    for i, j, v in data["archive"]["links"]:
        rho[i-1][j-1] = rho[j-1][i-1] = F(v)
    for i, row in enumerate(data["correlation_hundredths"], 16):
        for j, val in enumerate(row, 16):
            rho[i][j] = F(val, 100)
    V = [[sd[i]*sd[j]*rho[i][j] for j in range(20)] for i in range(20)]
    return z, sd, V


def quadratic(v, M):
    # Reverse-order Gauss-Jordan solve, then dot with v.
    n = len(v)
    a = [row + [F(x)] for row, x in zip(M, v)]
    for i in range(n-1, -1, -1):
        a[i] = [t/a[i][i] for t in a[i]]
        for j in range(n):
            if i != j:
                k = a[j][i]
                a[j] = [x-k*y for x, y in zip(a[j], a[i])]
    return sum(x*row[n] for x, row in zip(v, a))


def contrasted(z, V, ids):
    k, rest = ids[-1], ids[:-1]
    return quadratic([z[i]-z[k] for i in rest], [
        [V[i][j]-V[i][k]-V[k][j]+V[k][k] for j in rest] for i in rest])


def require(condition):
    if not condition:
        raise ArithmeticError("Cross-check failed")


def audit():
    z, sd, V = reconstruct()
    x, S, j, sigma, y, T, _ = cert.inputs()
    require(z == x+y and j == 1 and V == cert.joint(S, j, [F(0)]*4, T))
    qa = contrasted(z, V, range(16))
    require(qa == cert.fit(x, S)[2])
    old = [i for i in range(16) if i != 1]
    new = list(range(16, 20))

    def fixed(ids):
        return quadratic([z[i]-cert.MU for i in ids],
                         [[V[i][k] for k in ids] for i in ids])

    O, H = fixed(old), fixed(new)
    require(O == cert.loss(cert.fit(*cert.without(x, S, j)), cert.MU))
    require(H == cert.loss(cert.fit(y, T), cert.MU))
    require(cert.H_UP**2 > H)
    a = abs(z[1]-cert.MU)/sd[1]
    cap = O+H+(a+cert.L*cert.H_UP)**2/(1-cert.L**2)
    # Compare with 5% by clearing the squared-tail denominator.
    def sign(q):
        return 100*qa**15*(17*q-15*qa)**2 - q**17

    require(sign(cap) > 0)
    cases = [(cert.WITNESS, True), ([-t for t in cert.WITNESS], False),
             ([7432, 2920, 19397, 7503], True)]
    for b, expected in cases:
        for i, t in enumerate(b, 16):
            V[1][i] = V[i][1] = F(t)
        q = contrasted(z, V, range(20))
        require(q == cert.fit(x+y, cert.joint(S, j, b, T))[2])
        r2 = quadratic(b, [row[16:] for row in V[16:]])/sd[1]**2
        require(r2 == cert.moments(b, T)[0]/sigma**2)
        crosses = sign(q) < 0
        require(crosses == expected)
        print("Differences confirmed Q", cert.bounds(q), "crossing", crosses)

    # Perturb the proposed certificate in memory, leaving all files intact.
    smaller = [v*F("0.9999999999999983") for v in cert.WITNESS]
    for key, bad, reason in [
            ("H_UP", F("6.816571179840475"), "square-root bound"),
            ("WITNESS", smaller, "witness must cross 5%")]:
        original = getattr(cert, key)
        setattr(cert, key, bad)
        try:
            with redirect_stdout(StringIO()):
                cert.check()
        except ArithmeticError as exc:
            require(str(exc) == reason)
            print("Correctly rejected perturbed", key, "on", reason)
        else:
            raise ArithmeticError("Failed to reject a bad certificate")
        finally:
            setattr(cert, key, original)


if __name__ == "__main__":
    audit()
