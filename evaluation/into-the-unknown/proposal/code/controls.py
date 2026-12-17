"""Independent numerical and exact-algebra controls for the proposed dictionary step."""
import argparse
from fractions import Fraction as F
import json
from math import sqrt
from pathlib import Path
from time import perf_counter, process_time

import numpy as np

from experiment import checked, LOSS
from operators import Scheme, Update, freq, step, capped_share, discrepancy, lift, spectrum

TOL = 3e-10
GEN = np.random.default_rng(1307)
rand = GEN.standard_normal


def error(a, b):
    checked(a.shape == b.shape, "Shape mismatch")
    return float(np.linalg.norm(a-b)/max(1, np.linalg.norm(b)))


def nr(x):
    return x/np.sqrt(np.sum(x*x, axis=tuple(range(x.ndim-1)), keepdims=True))


def spatial(uf, n):
    return np.fft.irfftn(uf, s=n, axes=(0, 1))


def matrix(x, s, z):
    """Stacks of R by M, R by C and M by C for conventional linear algebra."""
    return (x[:, :, 0], s[..., 0].swapaxes(-1, -2), z[:, :, :, 0].swapaxes(-1, -2))


def herm(a):
    return a.conj().swapaxes(-2, -1)


def gain(u, a):
    return 1 + (a*u/(1+a*u) + (1-a)*u/(1+(1-a)*u))/2


def separating_input():
    """Exact shares, unit filters and dense measurements from separation.md."""
    powers = [F(0), F(1,4), F(9,16), F(1), F(4)]
    j = [u/(2+u) for u in powers]
    shares = [F(0) if 3*t <= 1 else (1-1/(3*t))/2 for t in j]
    gains = [gain(u,a) for u,a in zip(powers, shares)]
    line = [u/(g-1) for u,g in zip(powers[1:], gains[1:])]
    checked(line[:3] == [2 + 2*u for u in powers[1:4]], "Unexpected trace")
    checked(gains[-1] == F(13,8) and gain(powers[-1], F(0)) == F(7,5), "Endpoint")
    n = (1, 8)
    d0 = np.zeros(n+(2, 2))
    d0[0,0] = np.eye(2)
    xf = np.sqrt([float(u) for u in powers])[None, :, None, None]*np.eye(2)
    x = spatial(xf, n)
    s = 2*x
    coeff = x[:, :, None, :, :]
    template = Update(d0, s, LOSS["capped"], 1.)
    for b in template.dual:
        b.fill(0.)
    got = template(coeff).reshape(d0.shape)
    expected = nr(spatial(freq(d0)*np.array(gains, dtype=float)[None, :, None, None], n))
    a, _ = capped_share(freq(coeff), 1.)
    share_err = error(a[0, :], np.array(shares, dtype=float))
    split_err = error(got, expected)
    ordinary = Update(d0, s, LOSS["zero"], 1.)
    for b in ordinary.dual:
        b.fill(0.)
    delta = error(ordinary(coeff).reshape(d0.shape), expected)
    checked(max(share_err, split_err) < TOL and delta > 1e-3, "Spectral separation")
    return dict(powers=list(map(str, powers)), shares=list(map(str, shares)), gains=list(map(str, gains)),
                reciprocal_trace=list(map(str,line)), projected_error=split_err, share_error=share_err,
                projected_difference=delta, solver_output=got[0].tolist())


def two_bins():
    # The separate prior review's projection example uses a different schedule.
    d0 = np.array([[[2,1],[1,-2]],[[1,2],[2,-1]]], float)[:,None]/sqrt(10)
    s = 2*d0
    coeff = np.zeros((2,1,1,2,2))
    coeff[0,0,0] = np.eye(2)
    energies = np.sum(abs(freq(s))**2, axis=(-2,-1))
    scheduled = (1+(energies-energies.min())/np.ptp(energies))/4
    results = {}
    for mode, profile in [("review",scheduled), ("registered",spectrum(freq(s)[:,:,:,:,None]))]:
        update = Update(d0, s, LOSS["spectrum"], 1.)
        update.texture = profile
        for u in update.dual:
            u.fill(0)
        df = freq(d0)
        gains = gain(1.,profile)
        expected = nr(spatial(df*gains[:,:,None,None], d0.shape[:2]))
        got = update(coeff).reshape(d0.shape)
        check = error(got, expected)
        difference = error(got,d0)
        checked(check < TOL and difference > 1e-5, "Two-bin projection did not separate")
        results[mode] = dict(shares=profile.ravel().tolist(), gains=gains.ravel().tolist(),
                             projected_error=check, difference_from_hard=difference)
    return results


def dense():
    """Full complex normal equations, inverse response and sharpness at each real FFT bin."""
    worst = {}
    def compare(case, a, b):
        key = error(a,b)
        worst[case] = max(key,worst.get(case,0))
        checked(key < TOL, f"{case} residual {key}")
    active = tests = 0
    high = 0
    small = 1
    for n, m, c, sigma in [((5,6),3,1,1.3), ((4,7),4,3,0.7), ((5,5),1,2,1.9), ((6,4),6,2,10)]:
        x = freq(rand(n+(1,2,m))/sqrt(n[0]*n[1]))
        s = freq(rand(n+(c,2,1)))
        g = freq(rand(n+(c,1,m)))
        z1, z2 = g + freq(rand(n+(c,1,m))), g + freq(rand(n+(c,1,m)))
        a, j = capped_share(x, sigma)
        X, S, _ = matrix(x, s, g)
        h = herm(X) @ X / 2
        delta = (herm(X) @ np.diag([1,-1]) @ X)/2
        base = sigma*np.eye(m) + h
        eig, vec = np.linalg.eigh(base)
        root = (vec*np.sqrt(eig)[...,None,:]) @ herm(vec)
        inv = np.linalg.inv(root)
        J = inv @ delta @ inv
        exact = np.max(np.abs(np.linalg.eigvalsh(J)),axis=-1)
        compare("eigenvalue", j, exact)
        t = (1-2*a)[...,None,None]
        shifted = (np.linalg.inv(base+t*delta) + np.linalg.inv(base-t*delta))/2
        invschur = np.linalg.inv(base - t*t * (delta @ np.linalg.inv(base) @ delta))
        compare("schur", shifted, invschur)
        r = root @ shifted @ root - np.eye(m)
        gap = np.max(abs(np.linalg.eigvalsh(r)),axis=-1)
        theory = ((1-2*a)*exact)**2
        compare("relative_inverse",gap,theory/(1-theory))
        checked((gap < .125 + TOL).all(),"Prescribed discrepancy exceeded")
        is_active = a > 1e-12
        if np.any(is_active):
            checked((abs(gap[is_active]-.125) < TOL).all(),"Not minimal")
            # A 10% reduction in every positive share must leave the feasible set.
            less = (1-1.8*a)*exact
            violation = (less**2/(1-less**2))[is_active]
            checked(np.all(violation > .125),"Smaller shares still feasible")
            small = min(small, float(violation.min()))
        active += int(is_active.sum())
        high = max(high, float(gap.max()))
        tests += a.size
        for profile in (0., .5, a, spectrum(s)):
            xx = np.zeros_like(h)
            xs = np.zeros_like(herm(X)@S)
            for (u,v), z in zip(lift(x,s,profile), (z1,z2)):
                U,V,Z = matrix(u,v,z)
                xx += herm(U) @ U
                xs += herm(U) @ V
                for family in ("ism","pgm"):
                    Y = step(u,v,z,sigma,LOSS[family])
                    actual = matrix(u,v,Y)[2]
                    pred = (np.linalg.solve(herm(U)@U + sigma*np.eye(m), sigma*Z + herm(U)@V)
                            if family == "ism" else Z - herm(U)@(U@Z-V)/sigma)
                    compare(family,actual,pred)
                    compare("hermitian",freq(spatial(Y,n)),Y)
            compare("row_gram",xx,herm(X)@X)
            compare("cross_term",xs,herm(X)@S)
    checked(0 < active < tests, "Need active and inactive bounds")
    return dict(worst=worst, bins=tests, active=active, maximum=high, minimum_under_smaller_share=small)


def masked():
    """Direct circular sum, adjoint and central difference against a masked Fourier gradient."""
    n, q, k, m = (5,6), 2, 3, 4
    d = rand(n+(q,1,m))
    x = rand(n+(1,k,m))
    s = rand(n+(q,k))
    mask = np.linspace(0, 1, s.size).reshape(s.shape)
    mask[::2,1::2]=0

    def predict(dictionary):
        result = np.zeros_like(s)
        for i,j in np.ndindex(n):
            result += np.einsum("cm,xykm->xyck",dictionary[i,j,:,0,:],
                                np.roll(x[:,:,0], (i,j), axis=(0,1)))
        return result

    def loss(dictionary):
        residual = (predict(dictionary)-s)*mask
        return float(np.sum(residual**2)/2)

    actual = spatial(np.sum(freq(d)*freq(x),axis=-1),n)
    residual = predict(d)-s
    adj = np.empty_like(d)
    for i,j in np.ndindex(n):
        adj[i,j,:,0,:] = np.einsum("xyck,xykm->cm",residual*mask**2,
                                    np.roll(x[:,:,0], (i,j), axis=(0,1)))
    fourier = spatial((freq(x).conj()*freq(residual*mask**2)[...,None]).sum(axis=3,keepdims=True),n)
    bad = spatial((freq(x).conj()*freq(residual*mask)[...,None]).sum(axis=3,keepdims=True),n)
    h = rand(d.shape)
    t = 1e-4
    directional = (loss(d+t*h)-loss(d-t*h))/(2*t)
    mismatch = abs(directional - float(np.sum(h*fourier)))/max(1,abs(directional))
    checked(max(error(actual,predict(d)), error(fourier,adj), mismatch) < TOL, "Masked gradient")
    checked(error(bad,adj) > 1e-3, "Mask weight omitted")
    return dict(convolution=error(actual,predict(d)), gradient=error(fourier,adj),
                central_difference=mismatch, one_factor_only=error(bad,adj))


def permutations():
    """Exchange copies per bin. Match the carried dual, then deliberately break alignment."""
    n = (7,6)
    d0 = rand((4,4,2,3))
    s = rand(n+(2,2))
    a = Update(d0,s,LOSS["spectrum"],1.2)
    b = Update(d0,s,LOSS["spectrum"],1.2)
    wrong = Update(d0,s,LOSS["spectrum"],1.2)
    # Depend only on the final rFFT axis so conjugacy on the boundary is preserved.
    swap = (np.arange(a.texture.shape[1]) % 2 == 1)[None,:]
    for other in (b,wrong):
        other.texture = np.where(swap, 1-a.texture, a.texture)
    a.dual = [rand(a.g.shape) for _ in a.dual]
    wrong.dual = [v.copy() for v in a.dual]
    b.dual = [spatial(np.where(swap[...,None,None,None],freq(a.dual[1-i]),freq(a.dual[i])),n)
              for i in range(2)]
    good, negative = [], []
    for _ in range(5):
        x = rand(n+(1,2,3))
        y = a(x)
        good.append(error(b(x), y))
        negative.append(error(wrong(x), y))
    checked(max(good) < TOL and min(negative) > 1e-6, "Dual transport")
    return dict(transported=good, untransported=negative)


def collapse():
    worst = {}
    for q, c, k in [(1,1,1),(3,3,2),(1,3,3),(1,2,3),(2,2,5)]:
        n = (6,5)
        d0 = rand((4,3) + ((q,) if q>1 else ()) + (4,))
        s = rand(n+(c,k))
        trials = [Update(d0,s,Scheme(partition,False,"gradient",share=share),31.)
                  for partition, share in [("all","none"), ("pairs","none"), ("singleton","none"),
                                           ("doubled","spectrum"), ("doubled","capped")]]
        for _ in range(4):
            coeff = rand(n+(c//q,k,4))
            first = trials[0](coeff)
            for trial in trials[1:]:
                method = trial.scheme.groups + "-" + trial.scheme.share
                worst[method]=max(worst.get(method,0),error(trial(coeff),first))
    checked(max(worst.values()) < TOL,"Parameter scaling")
    return worst


def precision():
    """Stress the row-Gram reduction with nearly equal rows over a wide dynamic range."""
    cases = []
    for dtype in ("complex64", "complex128"):
        for scale in [1.,10.,1e2,1e3,1e4,1e5,1e6]:
            row = ((rand(8) + 1j*rand(8))*scale).astype(dtype)
            x = np.stack((row,row)).reshape(1,1,1,2,8)
            a, j = capped_share(x,1)
            cases.append(dict(dtype=dtype,scale=scale,expected_j=0.,error=float(j[0,0]),
                              unexpected_share=float(a[0,0])))
    return cases


def main(target):
    if target.exists():
        raise FileExistsError(target)
    start = perf_counter(), process_time()
    results = {"seed":1307}
    for test in (separating_input, two_bins, dense, masked, permutations, collapse, precision):
        results[test.__name__] = test()
    results.update(wall_s=perf_counter()-start[0], cpu_s=process_time()-start[1])
    with target.open("x") as f:
        json.dump(results, f, allow_nan=False, indent=2)
        f.write("\n")
    print("Tests passed. Identical-row stress probes",
          sum(row["unexpected_share"]>0 for row in results["precision"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path",type=Path)
    main(cli.parse_args().path)
