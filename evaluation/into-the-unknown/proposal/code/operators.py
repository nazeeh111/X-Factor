"""One dictionary iteration over a partition of a quadratic residual.

Arrays have spatial axes first, then RHS, residual row, filter. The
preconditioned two-row eigenvalues are real. No reference dictionary solver
is called here. Low-rank primitives and projections come from SPORCO.
"""
from dataclasses import dataclass
from math import sqrt

import numpy as np
from sporco import cnvrep as cr, linalg as la
from sporco.fft import rfftn, irfftn

SPACE = (0, 1)
M = 4
ROW = 3


def freq(a):
    return rfftn(a, None, SPACE)


def initial(d0, size):
    axes = d0.ndim - 3
    channels = d0.shape[2] if axes else 1
    normal = cr.Pcn(d0.copy(), d0.shape, size, 2, axes, crp=True, zm=False)
    return cr.stdformD(normal, channels, d0.shape[-1])


def norm_per_filter(d):
    return np.sqrt(np.sum(np.square(d.astype(np.float64)), axis=tuple(range(d.ndim-1))))


@dataclass(frozen=True)
class Scheme:
    groups: str                 # all, singleton, pairs, doubled, channel
    implicit: bool
    kernel: str = "exact"       # exact, cg, gradient
    share: str = "none"         # zero, half, spectrum, constant, permuted, capped, stable, minimal
    measure: str = "joint"      # joint, separate
    tolerance: float = 1e-3
    max_cg: int = 1000


def pair_rows(k, independent_channels):
    """Pair channels in an image first, then the remaining unpaired rows."""
    pairs = []
    for c in range(0, independent_channels-1, 2):
        pairs.extend((c*k+i, (c+1)*k+i) for i in range(k))
    if independent_channels % 2:
        tail = list(range((independent_channels-1)*k, independent_channels*k))
        pairs.extend(tuple(tail[i:i+2]) for i in range(0, len(tail), 2))
    return pairs


def discrepancy(x, sigma, *, stable=False):
    """Return ||L^{-1/2} Delta L^{-1/2}|| from the 2x2 row Gram.

    Write A=X/sqrt(2 sigma), U=A A*. The two possibly nonzero eigenvalues
    equal those of diag(1,-1) U (I+U)^-1. Its determinant is nonpositive.
    """
    a, b = x[:, :, 0, 0], x[:, :, 0, 1]
    if stable:
        a = a.astype(np.complex128, copy=False)
        b = b.astype(np.complex128, copy=False)
    u = np.sum(np.abs(a)**2, axis=-1) / (2*sigma)
    v = np.sum(np.abs(b)**2, axis=-1) / (2*sigma)
    w = np.sum(a * b.conj(), axis=-1) / (2*sigma)
    determinant = np.maximum(u*v - np.abs(w)**2, 0)
    if stable:
        # Near collinearity, subtracting two large squared inner products
        # loses significant digits. Factor the area instead.
        small = (determinant <= 1e-6*u*v) & (u > 0) & (v > 0)
        if small.any():
            first = (u[small] >= v[small])[:,None]
            p = np.where(first, a[small], b[small])
            q = np.where(first, b[small], a[small])
            product = np.sum(p.conj()*q, axis=-1)
            length = np.sum((p.conj()*p).real, axis=-1)
            normal = q - (product/length)[:,None]*p
            determinant[small] = length*np.sum(np.abs(normal)**2,axis=-1)/(2*sigma)**2
    den = 1 + u + v + determinant
    trace = np.abs(u - v) / den
    return (trace + np.sqrt(trace**2 + 4*determinant/den)) / 2


def capped_share(x, sigma, epsilon=0.125, *, stable=False):
    if not (np.isfinite(epsilon) and epsilon >= 0):
        raise ValueError("A discrepancy budget must be nonnegative")
    j = discrepancy(x, sigma, stable=stable)
    bound = sqrt(epsilon/(1+epsilon))
    scale = np.ones_like(j)
    np.divide(bound, j, out=scale, where=j > bound)
    return (1-scale)/2, j


def spectrum(s):
    energy = np.sum(np.abs(s)**2, axis=(2, 3, 4))
    total = energy + energy.mean()
    return (1 + np.divide(energy, total, out=np.zeros_like(energy), where=total > 0))/4


def allocation(scheme, rows, k, s):
    pair = pair_rows(k, rows // k)
    if scheme.groups == "all":
        return [tuple(range(rows))]
    if scheme.groups == "singleton":
        return [(i,) for i in range(rows)]
    if scheme.groups in {"pairs", "doubled"}:
        return pair
    if scheme.groups == "channel":
        if rows // k < 2:
            raise ValueError("Channel grouping needs channel-specific codes")
        return [tuple(range(i, rows, k)) for i in range(k)]
    raise ValueError("Unknown partition")


def lift(x, s, share):
    """Two complementary weighted copies. Do not short-circuit either endpoint."""
    a = np.broadcast_to(np.asarray(share, dtype=x.real.dtype), x.shape[:2])
    if not np.all((0 <= a) & (a <= 1)):
        raise ValueError("A residual share must lie in the unit interval")
    weights = np.sqrt(np.stack((1-a, a), axis=-1))[:, :, None, :, None]
    for scale in (weights, weights[:, :, :, ::-1]):
        yield x*scale, s*scale


def adjoint(x, residual):
    return la.inner(x.conj(), residual, axis=ROW)


def step(x, s, z, sigma, scheme, warm=None):
    """Solve one local curvature model. z and the output live in frequency space."""
    if not scheme.implicit:
        # Curvature zero in the model. The stabilizing quadratic is scalar.
        residual = la.inner(x, z, axis=M) - s
        return z - (1.0/sigma) * adjoint(x, residual)
    rhs = adjoint(x, s) + sigma*z
    if scheme.kernel == "cg":
        d, info = la.solvemdbi_cg(x, sigma, rhs, M, ROW, scheme.tolerance,
                                  scheme.max_cg, warm)
        if info:
            raise ArithmeticError(f"CG status {info}")
        return d
    if scheme.kernel != "exact":
        raise ValueError("Unsupported linear solver")
    if x.shape[ROW] == 1:
        return la.solvedbi_sm(x, sigma, rhs, axis=M)
    return la.solvemdbi_ism(x, sigma, rhs, M, ROW)


class Update:
    """Dictionary state. The same loop handles every row layout and curvature choice."""
    def __init__(self, d0, signals, scheme, parameter, *, inverse_tolerance=None):
        self.scheme = scheme
        if inverse_tolerance is not None and (scheme.share not in {"directed","minimal"} or
                not 0 < inverse_tolerance < np.inf):
            raise ValueError("A positive inverse tolerance requires an adaptive allocation")
        self.inverse_tolerance = .125 if inverse_tolerance is None else inverse_tolerance
        if parameter <= 0 or not np.isfinite(parameter):
            raise ValueError("Invalid quadratic coefficient")
        self.shape = d0.shape
        self.size = signals.shape[:2]
        self.nchan = d0.shape[2] if d0.ndim == 4 else 1
        ninput = signals.shape[2] if signals.ndim == 4 else 1
        if self.nchan not in (1, ninput):
            raise ValueError("Input and dictionary channels disagree")
        self.k = signals.shape[-1]
        self.rows = self.k * ninput // self.nchan
        self.s = freq(signals.reshape(self.size+(self.nchan, self.rows, 1)))
        self.group = allocation(scheme, self.rows, self.k, self.s)
        copies = scheme.groups in {"doubled","channel"}
        self.count = self.rows if copies else len(self.group)
        if copies != (scheme.share != "none"):
            raise ValueError("Complementary shares require the doubled layout")
        self.sigma = parameter if scheme.implicit else parameter / self.count
        self.g = cr.zpad(initial(d0, self.size), self.size)
        self.project = cr.getPcn(d0.shape, self.size, 2,
                                 d0.ndim-3 if scheme.measure == "joint" else 0, zm=False)
        if scheme.measure not in ("joint", "separate"):
            raise ValueError("Unknown normalization")
        self.texture = spectrum(self.s) if scheme.share in {"spectrum", "constant", "permuted"} else None
        if scheme.share == "permuted":
            last = self.texture.shape[1] - int(self.size[1] % 2 == 0)
            self.texture[:, 1:last] = self.texture[:, 1:last][:, ::-1].copy()
        self.v = freq(self.g)
        self.t = 1.0
        # SPORCO starts an equality solve with G and copy consensus with G / sigma.
        self.dual = None
        if scheme.implicit:
            base = self.g if self.count == 1 and scheme.groups == "all" else self.g/self.sigma
            self.dual = [base.copy() for _ in range(self.count)]
        self.warm = [None] * self.count
        self.stats = {}

    def partition(self, x):
        for block in self.group:
            if len(block) == self.rows:
                a, b = x, self.s
            else:
                a = np.take(x, block, axis=ROW)
                b = np.take(self.s, block, axis=ROW)
            if self.scheme.groups == "channel":
                from channel import contrast, copies
                if self.scheme.share == "directed":
                    from directed import allocate
                    w,width,steps = allocate(a[:,:,0],self.sigma,self.size[1]%2==0,self.inverse_tolerance)
                    t = contrast(a,self.sigma,"matrix",self.inverse_tolerance)
                    g = len(block)
                    shared = 1-np.trace(w,axis1=-2,axis2=-1)/g
                    common = (1-t)*(1-1/g)
                    if np.max(shared-common)>1e-5:
                        raise ArithmeticError("Feasible common contrast below lower bound")
                    self.stats["share"] += float(np.mean(shared))
                    self.stats["active"] += float(np.mean(shared>0))
                    self.stats["pairs"] += 1
                    key = "same_codes_common"
                    self.stats[key] = self.stats.get(key,0.) + float(np.mean(common))
                    self.stats["max_width"] = max(self.stats.get("max_width",0.),float(width.max()))
                    self.stats["iterations"] = self.stats.get("iterations",0)+int(steps.sum())
                    for i in range(g):
                        factor = np.sqrt(w[:,:,i])[:,:,None,:,None]
                        yield factor*a,factor*b
                    continue
                if self.scheme.share == "envelope":
                    from envelope import bounded
                    t, chord = bounded(a, self.sigma)
                    base = self.stats.get("same_codes_chord", 0.)
                    self.stats["same_codes_chord"] = base + float(np.mean(1-chord))*(1-1/len(block))
                else:
                    t = contrast(a, self.sigma, self.scheme.share)
                self.stats["share"] += float(np.mean(1-t))*(1-1/len(block))
                self.stats["active"] += float(np.mean(t < 1))
                self.stats["pairs"] += 1
                yield from copies(a, b, t)
                continue
            if self.scheme.groups != "doubled" or len(block) == 1:
                yield a, b
                continue
            mode = self.scheme.share
            if mode == "minimal":
                from channel import copies
                from two_rows import greatest
                t = greatest(a[:,:,0], self.sigma, self.inverse_tolerance)
                same, _ = capped_share(a, self.sigma, self.inverse_tolerance, stable=True)
                if np.min(t - (1-2*same)[...,None]) < -1e-9:
                    raise ArithmeticError("A feasible symmetric contrast dominates a coordinate")
                self.stats["share"] += float(np.mean(1-t))/2
                self.stats["active"] += float(np.mean(t < 1))
                key = "same_codes_symmetric"
                self.stats[key] = self.stats.get(key,0.) + float(np.mean(same))
                self.stats["pairs"] += 1
                yield from copies(a,b,t)
                continue
            if mode in {"capped", "stable"}:
                share, j = capped_share(a, self.sigma, stable=mode == "stable")
                u = ((1-2*share)*j)**2
                self.stats["peak_gap"] = max(self.stats["peak_gap"], float(np.max(u/(1-u))))
            elif mode in {"spectrum", "permuted"}:
                share = self.texture
            elif mode == "constant":
                share = self.texture.mean()
            else:
                share = {"zero": 0.0, "half": 0.5}[mode]
            self.stats["share"] += float(np.mean(share))
            self.stats["active"] += float(np.mean(np.asarray(share) > 0))
            self.stats["pairs"] += 1
            yield from lift(a, b, share)

    def __call__(self, coeff):
        x = freq(coeff.reshape(self.size+(1, self.rows, self.shape[-1])))
        self.stats = dict(peak_gap=0.0, share=0.0, active=0.0, pairs=0)
        # Accumulate in real space for ADMM, in frequency space for the
        # explicit model. Inverse FFT commutes with taking this mean.
        total = None
        for i, (a, b) in enumerate(self.partition(x)):
            z = self.v if self.dual is None else freq(self.g - self.dual[i])
            if self.scheme.kernel == "cg" and self.warm[i] is None:
                self.warm[i] = np.zeros_like(z)
            d = step(a, b, z, self.sigma, self.scheme, self.warm[i])
            if self.scheme.kernel == "cg":
                self.warm[i] = d
            if self.dual is not None:
                self.dual[i] += irfftn(d, self.size, SPACE)
                d = self.dual[i]
            if total is None:
                total = d.copy()
            else:
                total += d
        if i + 1 != self.count:
            raise ArithmeticError("Wrong number of blocks")
        total /= self.count
        if self.dual is None:
            total = irfftn(total, self.size, SPACE)
        new = self.project(total)
        if self.dual is not None:
            for u in self.dual:
                u -= new
        else:
            t = (1 + sqrt(1 + 4*self.t*self.t))/2
            newf = freq(new)
            self.v = newf + ((self.t-1)/t)*(newf - freq(self.g))
            self.t = t
        self.g = new
        if self.stats["pairs"]:
            self.stats["share"] /= self.stats["pairs"]
            self.stats["active"] /= self.stats["pairs"]
            if "same_codes_symmetric" in self.stats:
                self.stats["same_codes_symmetric"] /= self.stats["pairs"]
                del self.stats["peak_gap"]
            if self.scheme.groups == "channel":
                self.stats["images"] = self.stats.pop("pairs")
                if "same_codes_common" in self.stats:
                    self.stats["same_codes_common"] /= self.stats["images"]
                if "same_codes_chord" in self.stats:
                    self.stats["same_codes_chord"] /= self.stats["images"]
                del self.stats["peak_gap"]
        return self.getdict()

    def getdict(self):
        return cr.bcrop(self.g, self.shape, 2)
