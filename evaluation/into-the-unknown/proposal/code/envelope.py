"""Column-wise residual allocations for an inverse discrepancy budget."""
from math import sqrt

import numpy as np


def root(g, epsilon):
    if g<2 or not 0<epsilon<np.inf:
        raise ValueError("Invalid group size or inverse budget")
    a=(g-1)*(1+epsilon)
    b=(g-2)*epsilon
    return (b+sqrt(b*b+4*a*epsilon))/(2*a)


def rule(u, beta):
    """Minimax contrasts for individual upper bounds on the row Gram."""
    if not np.all((0<=u)&np.isfinite(u)) or not 0<beta<1:
        raise ValueError("Invalid envelope")
    j=u/(1+u)
    return np.divide(beta,j,out=np.ones_like(j),where=j>beta)


def bounded(x, sigma, epsilon=0.125):
    """Compare spectral and absolute-row-sum bounds on the identical code tensor."""
    n,m,rhs,g,filters = x.shape
    if rhs!=1 or not 0<sigma<np.inf:
        raise ValueError("Expected channel-specific codes")
    beta=root(g,epsilon)
    r=x[:,:,0].astype(np.complex128,copy=False)/sqrt(g*sigma)
    gram=r @ r.conj().swapaxes(-1,-2)
    scalar=np.maximum(np.linalg.eigvalsh(gram)[...,-1:],0.)
    chord=rule(scalar,beta)
    row=rule(np.sum(abs(gram),axis=-1),beta)
    # A numerical tie can flip after a channel permutation. Prefer the
    # symmetric certificate within a small roundoff band (both are safe).
    score=np.mean(row,axis=-1,keepdims=True)
    tol=32*g*np.finfo(float).eps*np.maximum(score,chord)
    chosen=np.where(score-chord>tol,row,chord)
    return chosen,chord
