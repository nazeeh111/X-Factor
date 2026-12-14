"""Scalar transportation solver and a directional lower bound. See commuting.md."""
import math
import numpy as np


def require(ok, text):
    if not ok:
        raise ValueError(text)


def ceiling(g, eps):
    """Largest scalar response compatible with the inverse budget."""
    lo,hi=1.,float(g)
    for _ in range(58):
        x=(lo+hi)/2
        if x<g and (1/x+(g-1)**2/(g-x))/g<=1+eps:
            lo=x
        else:
            hi=x
    return hi


def lower_bound(gram, sigma, eps=.125):
    """Return the average mass forced by the owner-column inequalities.

    If G = XX*/(g sigma), then RR*=G(I+G)^-1. The diagonal needed in
    the bound is that of G[(h-1)I + hG]^-1. No normalized rows needed.
    """
    g=gram.shape[-1]
    h=ceiling(g,eps)
    inverse=g*np.linalg.solve((h-1)*g*sigma*np.eye(g)+h*gram,gram)
    q=np.diagonal(inverse,axis1=-2,axis2=-1).real
    cap=1/np.maximum(q,1)
    return np.mean(1-cap,axis=-1)


def scalar(power,sigma=1.,eps=.125):
    """Solve one class in which all nonzero rows are parallel.

    Return an allocation of each positive column. Leave other columns
    untouched so solutions for pairwise orthogonal classes can be combined.
    """
    power=np.asarray(power,dtype=float)
    require(power.ndim==1 and len(power)>=2 and np.all(np.isfinite(power)) and
            min(power)>=0 and 0<sigma<math.inf and 0<eps<math.inf,"Invalid scalar input")
    g=len(power)
    mean=sigma+power.mean()
    tau=sigma/mean
    s=power/mean
    h=tau+s
    target=g*(1+eps)
    if np.sum(1/h)<=target:
        return np.eye(g)
    # A receiver rises to r, a donor is clipped at a larger level.
    # For each price, increasing r increases total fitted energy.
    penalty=np.divide(1.,s,out=np.full_like(s,np.inf),where=s>0)
    def fit(price):
        a,b=tau,1.
        for _ in range(55):
            r=(a+b)/2
            q=1/r**2-penalty/price
            cap=1/np.sqrt(np.maximum(q,1./(g*g)))
            z=np.clip(h,r,cap)
            if z.sum()>g:
                b=r
            else:
                a=r
        return z
    lo,hi=0.,1.
    for _ in range(80):
        if np.sum(1/fit(hi))<=target:
            break
        hi*=2
    else:
        raise ArithmeticError("No strictly feasible price")
    for _ in range(55):
        mid=(lo+hi)/2
        if np.sum(1/fit(mid))<=target:
            hi=mid
        else:
            lo=mid
    z=fit(hi)
    outgoing=np.divide(np.maximum(h-z,0),s,out=np.zeros_like(s),where=s>0)
    deficit=np.maximum(z-h,0.)
    require(deficit.sum()>0,"Expected an active constraint")
    w=np.diag(1-outgoing)+np.outer(deficit/deficit.sum(),outgoing)
    require(w.min()>=-1e-12 and np.max(abs(w.sum(axis=0)-1))<1e-12 and
            np.max(abs(tau+w@s-z))<1e-10 and np.sum(1/(tau+w@s))<=target+1e-10,
            "Inconsistent scalar transport")
    return w


def classes(power,sigma=1.,eps=.125):
    """Rows of the input are residuals, columns are orthogonal directions."""
    require(np.all((power>0).sum(axis=1)<=1) and power.min()>=0,"Disjoint classes required")
    w=np.eye(len(power))
    for col in power.T:
        live=col>0
        if live.any():
            w[:,live]=scalar(col,sigma,eps)[:,live]
    return w
