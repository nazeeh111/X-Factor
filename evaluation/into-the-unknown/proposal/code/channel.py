"""Choose the contrast of a permutation-symmetric residual allocation."""
import numpy as np


def contrast(x, sigma, mode="matrix", epsilon=0.125):
    """Use one small Hermitian eigensolve after the row-space reduction."""
    n, m, rhs, g, filters = x.shape
    if rhs != 1 or g < 2 or not (0 < sigma < np.inf and 0 < epsilon < np.inf):
        raise ValueError("Expected at least two coefficient rows and positive finite parameters")
    if mode == "singleton":
        return np.ones((n,m))
    if mode == "pooled":
        return np.zeros((n,m))
    batch = x[:,:,0].astype(np.complex128,copy=False)
    if mode == "chord":
        s = np.linalg.svd(batch,compute_uv=False)[...,0]
        j = s**2/(g*sigma+s**2)
        b = epsilon * (g-2)
        a = (g-1) * (1+epsilon)
        bound = (b + np.sqrt(b*b+4*a*epsilon))/(2*a)
        return np.divide(bound,j,out=np.ones_like(j),where=j>bound)
    if mode != "matrix":
        raise ValueError("Unknown contrast rule")

    # R is the square root of the normalized residual-row Gram. Its rank
    # can be less than g. This SVD also covers fewer filters than rows.
    u, s, _ = np.linalg.svd(batch, full_matrices=False)
    r = (u*(s/np.sqrt(sigma+s**2/g))[...,None,:]) @ u.conj().swapaxes(-1,-2)
    eye = np.eye(g)
    centered = eye[:,:,None]*eye[:,None,:] - eye/g
    r = r[:,:,None]
    blocks = r @ centered @ r
    d = (blocks[:,:,:,:,None,:]*eye[:,None,:,None]).reshape(n,m,g*g,g*g)
    proj = np.kron(np.ones((g,g))/g,eye)
    a = np.eye(g*g) + (np.sqrt(1+1/epsilon)-1)*proj
    smallest = np.linalg.eigvalsh(a @ d @ a)[...,0]
    return 1/np.maximum(1.,-smallest)


def copies(x, s, t):
    """Yield the local factors. Share identical weights between design and target."""
    g = x.shape[3]
    if not np.all((0 <= t) & (t <= 1)):
        raise ValueError("Infeasible contrast")
    if t.ndim==2:
        t=t[...,None]
    if t.shape[:2]!=x.shape[:2] or t.shape[2] not in (1,g):
        raise ValueError("A contrast for each bin or one per channel per bin is required")
    for i in range(g):
        mass = (1-t)/g + t*np.eye(g)[i]
        weights = np.sqrt(mass)[:,:,None,:,None]
        yield weights*x, weights*s
