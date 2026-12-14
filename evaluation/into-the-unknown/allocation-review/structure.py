"""Independent commuting construction tested against arbitrary-matrix dual bounds."""
from fractions import Fraction as F
import json
import math
import os
import time

for key in ("VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
            "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np

SEED = 20261214
K = 9/8


def require(ok, message):
    if not np.all(ok):
        raise ValueError(message)


def one_class(powers):
    """Recover a primal and a multiplier, using 1/lambda as the outer variable."""
    tau = 1/(1+powers.mean())
    s = tau*powers
    base = tau+s
    if (1/base).mean() <= K:
        return s, base, base, 0.
    positive = s > 0
    recip = np.divide(1., s, out=np.zeros_like(s), where=positive)

    def profile(alpha):
        left, right = tau, 1.
        for _ in range(55):
            u = (left+right)/2
            slope = 1/u**2 - alpha*recip
            # A nonpositive slope or a level exceeding h0 means no donation.
            lower = np.maximum(slope, 1/base**2)
            h = np.maximum(u, 1/np.sqrt(lower))
            if h.mean() < 1:
                left = u
            else:
                right = u
        return h

    lo, hi = 0., 1.
    while (1/profile(hi)).mean() <= K:
        hi *= 2
        require(hi < 2**50, "failed multiplier bracketing")
    for _ in range(55):
        mid = (lo+hi)/2
        if (1/profile(mid)).mean() <= K:
            lo = mid
        else:
            hi = mid
    require(lo > 0, "zero reciprocal multiplier")
    return s, base, profile(lo), 1/lo


def construction(powers):
    g, d = powers.shape
    require((powers > 0).sum(1) <= 1, "noncommuting input")
    W = np.eye(g)
    multipliers = np.zeros(d)
    for j in range(d):
        s, base, h, multipliers[j] = one_class(powers[:, j])
        outgoing = np.divide((base-h).clip(min=0), s, out=np.zeros_like(s), where=s>0)
        receiving = (h-base).clip(min=0)
        if receiving.sum() > 0:
            W += np.outer(receiving/receiving.sum(), outgoing)-np.diag(outgoing)
        require(abs((W-np.eye(g))@s - h + base).max() < 3e-12, "class flow")
    require(np.min(W) >= -1e-13 and abs(W.sum(0)-1).max() < 1e-13, "mass")
    return W, multipliers


def score(powers, W, multipliers, rng, complex_data):
    # Right orthogonal/unitary mixing, optional independent phases and a null dimension.
    g, d = powers.shape
    A = rng.normal(size=(d, d))
    phases = np.ones((g, 1))
    if complex_data:
        A = A + 1j*rng.normal(size=(d, d))
        phases = np.exp(1j*rng.uniform(0., 2*math.pi, size=(g, 1)))
    U, _ = np.linalg.qr(A)
    X = (np.sqrt(powers)*phases)@U
    I = np.eye(d)
    L = I + X.conj().T@X/g
    s, Q = np.linalg.eigh(L)
    R = X@(Q/np.sqrt(g*s))@Q.conj().T
    P = R.conj()[:, :, None]*R[:, None, :]
    H = I + np.einsum("bi,ijk->bjk", g*W-1, P)
    inv = np.linalg.inv(H)
    inverse_violation = np.linalg.eigvalsh(inv.mean(0))[-1]-K
    objective = 1-np.trace(W)/g

    # A PSD certificate valid even against noncommuting allocations.
    Z = (U.conj().T*(g*multipliers))@U
    S = inv.reshape(g*d, d)/np.sqrt(g)
    Y = S@Z@S.conj().T
    D0 = np.kron(np.eye(g), I-P.sum(0)) - np.tile(I, (g, g))/(g*K)
    scores = np.eye(g) + g*np.einsum("bjbk,ikj->bi", Y.reshape(g, d, g, d), P).real
    upper_trace = np.vdot(Y, D0).real + scores.max(0).sum()
    gap = (upper_trace-np.trace(W))/g
    require(max(abs(gap), inverse_violation) < 2e-10, "matrix certificate")

    # Separate test of the rank-one cap with an unscaled physical inverse.
    hp = (2+g/8+np.sqrt((g/8)**2+(g-1)/2))/(2*K)
    B = hp*L-I
    diag = np.diag(X@np.linalg.inv(B)@X.conj().T).real
    cap = 1-1/np.maximum(1, diag)
    require(cap.mean() <= objective + 2e-10, "column cap")
    if ((powers>0).sum(0)<=1).all():
        require(abs(cap.mean()-objective) < 2e-10, "orthogonal equality")
    return float(abs(gap)), float(max(0, inverse_violation)), float(objective)


def exact_family():
    # For rational a, choose epsilon accordingly to keep all arithmetic exact.
    checked = 0
    for g in (2, 3, 5, 8, 16):
        for a in (F(1, 32), F(1, 3), F(3, 5), F(17, 18)):
            eps = 2*a*a/(g*(1-a*a))
            c = (1+a)/2
            tau = (1-c)/2
            h0 = [1+c]+[F(1)]*(g-2)+[1-c]
            target = [1+a]+[F(1)]*(g-2)+[1-a]
            delta = (c-a)/(1+c-tau)
            require(0 < delta < 1 and h0[0]-delta*(h0[0]-tau)==target[0]
                    and h0[-1]+delta*(h0[0]-tau)==target[-1], "transfer")
            require(sum(1/h for h in target) == g*(1+eps), "reciprocal")
            B = [1/h**2 for h in target]
            coeff = {(i, b):(h0[i]-tau)*(B[b]-B[i])
                     for i in range(g) for b in range(g) if i != b}
            vmax = max(coeff.values())
            require([key for key, v in coeff.items() if v == vmax] == [(0, g-1)],
                    "strict coefficient")
            uniform = max(sum(coeff[i, b] for b in range(g) if b != i)/(g-1)
                          for i in range(g))
            r = (2+a)*(1-a)**2/4
            require(vmax/uniform == (g-1)/(1+(g-2)*r) and
                    (g-1)*(1-a/c)/delta > 2*(g-1), "uniform restriction")
            checked += 1
    c, tau, a2 = F(3, 4), F(1, 8), F(3, 19)
    require([(h/tau)-1 for h in (1+c, 1, 1-c)] == [13, 7, 1] and
            2*a2/(3*(1-a2)) == F(1, 8) and 2*(1+c-tau)/c == F(13, 3), "example")
    return checked


def limits():
    # Same right Gram (total power) after mixing labelled residuals.
    x = np.sqrt([13., 7., 1.])
    y = np.full(3, np.sqrt(7.))
    z = (x-y)/np.linalg.norm(x-y)
    U = np.eye(3)-2*np.outer(z, z)
    require(abs(U@x-y).max() < 1e-13, "label mixing")
    def inverse(power):
        L = 1+sum(power)/len(power)
        return sum(L/(1+p) for p in power)/len(power)
    responses = [inverse([13., 7., 1.]), inverse([7., 7., 7.])]
    require(responses[0] > K >= responses[1], "changed labels")
    local = [inverse([9., 9.]), inverse([1., 1.])]
    global_ = inverse([9., 9., 1., 1.])
    require(max(local) <= K < global_, "group normalization")
    # Two identical donors and two null rows. Two extreme optimal transports.
    s = np.array([1.6, 1.6, 0., 0.])
    W, _ = construction(np.array([[8.], [8.], [0.], [0.]]))
    choices = []
    for receivers in ([2, 3], [3, 2]):
        V = np.eye(4)
        V[0, 0] = V[1, 1] = 17/24
        V[receivers, [0, 1]] = 7/24
        require(abs(V@s-W@s).max() < 1e-12 and abs(np.trace(V)-np.trace(W)) < 1e-12,
                "multiple minimizers")
        choices.append(V)
    require(np.linalg.norm(choices[0]-choices[1]) > .5, "distinct optimizers")
    return dict(identity_before_after_mixing=responses, separate_group_means=local,
                pooled_inverse=global_, nonunique_cost=1-np.trace(W)/4)


def main():
    rng = np.random.default_rng(SEED)
    cases = [np.array([[13.], [7.], [1.]]), np.array([[8.], [8.], [0.], [0.]]),
             np.zeros((3, 2)), np.full((5, 1), 3.), np.diag([24., .001, 12., 0.]),
             np.array([[8., 0., 0.], [2., 0., 0.], [0., 3., 0.],
                       [0., 7., 0.], [0., 0., 0.]])]
    for g in (2, 3, 4, 6, 8):
        for _ in range(3):
            cases.append(np.exp(rng.uniform(-4., 4., size=(g, 1))))
        cases.append(np.diag(np.exp(rng.uniform(-4., 4., size=g))))
        if g > 3:
            mixed = np.zeros((g, 3))
            mixed[np.arange(g-1), np.arange(g-1)%2] = np.exp(rng.uniform(-2., 5., size=g-1))
            cases.append(mixed)
    rows = []
    for idx, powers in enumerate(cases):
        W, lmb = construction(powers)
        if idx == 0:
            d = (3/4-math.sqrt(3/19))/(13/8)
            V = np.eye(3)
            V[0, 0], V[2, 0] = 1-d, d
            require(abs(W-V).max() < 3e-13, "example weights")
        for complex_ in (False, True):
            rows.append(score(powers, W, lmb, rng, complex_))
    gaps, violations, losses = np.array(rows).T
    curves = {}
    for g in (3, 10, 100, 1000, 100000):
        a = math.sqrt(g/(16+g))
        r = (2+a)*(1-a)**2/4
        curves[g] = (g-1)/(1+(g-2)*r)
    output = dict(seed=SEED, cases=len(rows), active=int((losses > 1e-12).sum()),
                  max_abs_gap=gaps.max(), max_inverse_violation=violations.max(),
                  rational_cases=exact_family(), uniform_restriction_lower_bounds=curves,
                  scope_counterexamples=limits(), cpu_s=time.process_time())
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
